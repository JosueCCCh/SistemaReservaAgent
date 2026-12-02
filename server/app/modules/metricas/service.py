"""Módulo de Métricas y Gráficos generados por el Agente IA.

Las métricas NO se guardan en SQLite: viven solo en memoria, agrupadas por
`session_id` (una por carga de página). Al salir del sistema desaparecen.

Flujo: datos -> IA -> mostrar
  1. consultar_datos_metrica (agregaciones.py) entrega los datos crudos.
  2. crear_metrica es la herramienta con la que el AGENTE compone la gráfica.
  3. El módulo del frontend solo pinta la especificación que creó el agente.
"""

import json
import uuid
from contextvars import ContextVar
from datetime import datetime

from app.utils.tool_kwargs import tool_tolerante
from app.utils.tool_logger import registrar_tool

# ---------------------------------------------------------------- Limites
MAX_PUNTOS = 20
MAX_TITULO = 80
MAX_SUBTITULO = 140
MAX_DESCRIPCION = 280
MAX_UNIDAD = 30

TIPOS_GRAFICA = ("barras", "linea", "dona", "kpi")

# ------------------------------------------------------- Sesión y storage
#: session_id de la petición actual (lo inyecta routes/api.py antes de llamar al agente)
_SESSION: ContextVar[str] = ContextVar("metricas_session", default="")

#: {session_id: [metrica, ...]} — memoria volátil del servidor
METRICAS: dict[str, list[dict]] = {}

#: métricas creadas durante la petición en curso (para devolverlas en /api/chat)
METRICAS_CREADAS: list[dict] = []


def entrar_sesion(session_id: str):
    """Fija la sesión de la petición y devuelve el token para restaurarla después."""
    return _SESSION.set((session_id or "").strip())


def salir_sesion(token) -> None:
    _SESSION.reset(token)


def sesion_actual() -> str:
    return _SESSION.get()


def _store(session_id: str | None = None) -> list[dict]:
    key = (session_id or sesion_actual()) or "_anon"
    return METRICAS.setdefault(key, [])


# ----------------------------------------------------------- Validación
def _un_valor(valor):
    """Desenvuelve contenedores tipo Value de protobuf (DoubleValue, StringValue...)."""
    if valor is None or isinstance(valor, (int, float, str, bool)):
        return valor
    if hasattr(valor, "value"):
        try:
            return valor.value
        except Exception:  # noqa: BLE001
            return valor
    return valor


def _a_lista(valor) -> list:
    """Acepta lista real, JSON en texto, lista separada por comas o un escalar.

    El SDK de Gemini entrega los arrays como contenedor repetido de protobuf
    (no es list/tuple), por eso se resuelve por iteración y no por isinstance.
    """
    valor = _un_valor(valor)
    if valor is None:
        return []
    if isinstance(valor, (list, tuple)):
        return [_un_valor(v) for v in valor]
    if isinstance(valor, str):
        texto = valor.strip()
        if not texto:
            return []
        if texto.startswith("[") and texto.endswith("]"):
            try:
                datos = json.loads(texto)
                if isinstance(datos, (list, tuple)):
                    return list(datos)
            except json.JSONDecodeError:
                pass
        if "," in texto:
            return [p.strip() for p in texto.split(",") if p.strip()]
        return [texto]
    if isinstance(valor, (int, float)):
        return [valor]
    if isinstance(valor, dict):
        return [_un_valor(v) for v in valor.values()]
    if hasattr(valor, "__iter__"):
        return [_un_valor(v) for v in valor]
    return []


def _validar_puntos(etiquetas, valores) -> tuple[list | None, list | None, str | None]:
    """Normaliza y valida los ejes de la gráfica. Devuelve (etiquetas, valores, error)."""
    valores = _a_lista(valores)
    if not valores:
        return None, None, "Debes enviar 'valores' como una lista con al menos un número."
    etiquetas = _a_lista(etiquetas)
    if not etiquetas:
        etiquetas = [str(i + 1) for i in range(len(valores))]
    if len(etiquetas) != len(valores):
        return None, None, (
            f"'etiquetas' ({len(etiquetas)}) y 'valores' ({len(valores)}) "
            "deben tener la misma longitud."
        )
    if len(valores) > MAX_PUNTOS:
        return None, None, f"Máximo {MAX_PUNTOS} puntos por gráfica; recibiste {len(valores)}."

    limpios: list[float] = []
    for v in valores:
        try:
            n = float(v)
        except (TypeError, ValueError):
            return None, None, f"El valor '{v}' no es un número."
        if n != n or n in (float("inf"), float("-inf")):
            return None, None, "Los valores deben ser números finitos."
        limpios.append(int(n) if n.is_integer() else n)

    return [str(e)[:60] for e in etiquetas], limpios, None


def _cortar(texto, limite: int) -> str:
    return str(_un_valor(texto) or "").strip()[:limite]


# ------------------------------------------------------------- Creación
@tool_tolerante
def crear_metrica(
    titulo: str,
    tipo: str,
    valores: list,
    etiquetas: list = None,
    subtitulo: str = "",
    descripcion: str = "",
    unidad: str = "",
) -> dict:
    """Crea una métrica o gráfica que aparecerá en la pestaña 'Métricas' del dashboard.

    El agente decide el título, el tipo y los datos que quiere visualizar.
    Usa consultar_datos_metrica antes de crear una gráfica con datos reales.

    Args:
      titulo: título corto de la gráfica (máx 80 caracteres).
      tipo: uno de 'barras', 'linea', 'dona' o 'kpi'.
      valores: lista de números (máximo 20). En 'kpi' va una sola cifra.
      etiquetas: lista de textos del mismo largo que valores (ejes, categorías, fechas).
      subtitulo: texto pequeño bajo el título.
      descripcion: conclusión o nota del agente sobre lo que muestra la gráfica.
      unidad: unidad de medida (ej: 'reservas', 'horas', '%').
    """
    if isinstance(valores, dict):
        # El modelo a veces manda un objeto {etiqueta: valor} en vez de dos listas
        if not etiquetas:
            etiquetas = [str(k) for k in valores.keys()]
        valores = list(valores.values())
    valores = _a_lista(valores)
    registrar_tool("crear_metrica", titulo=str(titulo or ""), tipo=str(tipo or ""), puntos=len(valores))

    tipo = _cortar(tipo, 12).lower()
    if tipo not in TIPOS_GRAFICA:
        return {
            "ok": False,
            "motivo": f"Tipo '{tipo}' no soportado. Usa uno de: {', '.join(TIPOS_GRAFICA)}.",
        }

    etiquetas_limpias, valores_limpios, error = _validar_puntos(etiquetas, valores)
    if error:
        return {"ok": False, "motivo": error}

    if tipo == "kpi" and len(valores_limpios) != 1:
        return {"ok": False, "motivo": "El tipo 'kpi' admite exactamente un valor."}
    if tipo != "kpi" and len(valores_limpios) < 2:
        return {"ok": False, "motivo": "La gráfica necesita al menos 2 puntos para comparar."}

    titulo_limpio = _cortar(titulo, MAX_TITULO)
    if not titulo_limpio:
        return {"ok": False, "motivo": "El título es obligatorio."}

    metrica = {
        "id": uuid.uuid4().hex[:12],
        "titulo": titulo_limpio,
        "subtitulo": _cortar(subtitulo, MAX_SUBTITULO),
        "tipo": tipo,
        "etiquetas": etiquetas_limpias,
        "valores": valores_limpios,
        "descripcion": _cortar(descripcion, MAX_DESCRIPCION),
        "unidad": _cortar(unidad, MAX_UNIDAD),
        "creada_en": datetime.now().isoformat(timespec="seconds"),
        "creada_por": "agente",
    }

    _store().append(metrica)
    METRICAS_CREADAS.append(metrica)
    return {
        "ok": True,
        "id": metrica["id"],
        "titulo": metrica["titulo"],
        "tipo": metrica["tipo"],
        "puntos": len(metrica["valores"]),
        "mensaje": (
            f"Métrica '{metrica['titulo']}' creada. Aparecerá en la pestaña "
            "'Métricas' del dashboard; invita al usuario a abrirla."
        ),
    }


# -------------------------------------------------------- Consulta / borrado
@tool_tolerante
def listar_metricas() -> dict:
    """Lista las métricas creadas por el agente en esta sesión."""
    registrar_tool("listar_metricas")
    items = _store()
    return {"total": len(items), "metricas": list(reversed(items))}


@tool_tolerante
def eliminar_metrica(id: str) -> dict:
    """Elimina una métrica de la pestaña 'Métricas' por su id (se usa con listar_metricas).

    Args:
      id: identificador devuelto por crear_metrica o listar_metricas.
    """
    registrar_tool("eliminar_metrica", id=id)
    items = _store()
    clave = str(id or "").strip()
    for i, m in enumerate(items):
        if m["id"] == clave:
            eliminada = items.pop(i)
            return {"ok": True, "id": clave, "titulo": eliminada["titulo"]}
    return {"ok": False, "motivo": f"No existe ninguna métrica con id '{clave}' en esta sesión."}


def obtener_metricas(session_id: str | None = None) -> list[dict]:
    """Lectura directa (API REST) sin registrar la tool."""
    return list(_store(session_id))


def eliminar_de_sesion(session_id: str, metrica_id: str) -> bool:
    """Borrado desde el módulo del frontend (mantiene al agente sincronizado)."""
    items = METRICAS.get(session_id or "_anon", [])
    for i, m in enumerate(items):
        if m["id"] == metrica_id:
            items.pop(i)
            return True
    return False


def limpiar_sesion(session_id: str) -> None:
    METRICAS.pop(session_id, None)
