"""Robustez de las tools del agente.

Gemini arma el nombre de los parámetros a partir de la firma, pero en la práctica
a veces se inventa uno (`subtotal` en vez de `subtitulo`) o lo omite. Sin esta capa
un simple `TypeError` mata toda la conversación.

`tool_tolerante`:
  1. descarta argumentos que no existen en la firma,
  2. repara los que quedan cerca de un parámetro real (alias + difflib),
  3. si aún así falta algo, devuelve `{"ok": False, "motivo": ...}` para que el
     agente se corrija solo en vez de devolver un error genérico al usuario.
"""

import difflib
import functools
import inspect
import traceback

ALIAS = {
    "title": "titulo",
    "chart_title": "titulo",
    "label": "etiquetas",
    "labels": "etiquetas",
    "categories": "etiquetas",
    "values": "valores",
    "data": "valores",
    "subtitle": "subtitulo",
    "sub_titulo": "subtitulo",
    "description": "descripcion",
    "chart_type": "tipo",
    "kind": "tipo",
    "unit": "unidad",
    "metric_id": "id",
    "id_metrica": "id",
    "metrica_id": "id",
    "chart_id": "id",
    "tipo": "tipo_dato",
    "grupo": "agrupar",
    "agrupacion": "agrupar",
    "agrupar_por": "agrupar",
    "rango_inicio": "fecha_desde",
    "rango_fin": "fecha_hasta",
    "fecha_inicio": "fecha_desde",
    "fecha_fin": "fecha_hasta",
    "desde": "fecha_desde",
    "hasta": "fecha_hasta",
    "lab": "laboratorio",
    "id_laboratorio": "laboratorio",
}


def tool_tolerante(func):
    """Adapta las llamadas del modelo a la firma real de la herramienta."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            params = [
                p
                for p in inspect.signature(func).parameters
                if p not in ("self", "kwargs", "var_kw")
            ]
        except (TypeError, ValueError):
            params = []

        limpias = {}
        inventados = []
        for clave, valor in kwargs.items():
            if not params or clave in params:
                limpias[clave] = valor
                continue
            destino = ALIAS.get(clave)
            if not destino or destino not in params:
                cercano = difflib.get_close_matches(clave, params, n=1, cutoff=0.7)
                destino = cercano[0] if cercano else None
            if destino and destino in params and destino not in limpias:
                limpias[destino] = valor
            else:
                inventados.append(clave)

        if inventados:
            print(f"[tools] {func.__name__}: argumentos ignorados -> {inventados}")

        try:
            return func(*args, **limpias)
        except TypeError as e:
            print(f"[tools] {func.__name__}: firma inválida ({e})")
            return {
                "ok": False,
                "motivo": (
                    f"Parámetros incorrectos en {func.__name__}: {e}. "
                    f"Parámetros aceptados: {', '.join(params) or 'ninguno'}. "
                    "Vuelve a llamar la herramienta con los nombres exactos."
                ),
            }
        except Exception as e:  # noqa: BLE001 - el agente prefiere un motivo a una excepción
            print(f"[tools] {func.__name__} falló: {type(e).__name__}: {e}")
            traceback.print_exc()
            return {
                "ok": False,
                "motivo": f"La herramienta {func.__name__} falló internamente ({type(e).__name__}). "
                "Explicale al usuario que ese dato no pudo calcularse e intenta otra consulta.",
            }

    return wrapper
