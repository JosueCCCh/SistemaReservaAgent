"""Capa de DATOS de las métricas.

`consultar_datos_metrica` es la herramienta que el agente usa para conseguir
insumos crudos (conteos agregados) ANTES de componer una gráfica con
`crear_metrica`. Devuelve números, nunca gráficas: quien decide qué graficar
y cómo presentarlo es el agente.
"""

from contextlib import closing
from datetime import date, timedelta

from app.db.database import _conectar
from app.modules.disponibilidad.service import calcular_disponibilidad
from app.utils.tool_kwargs import tool_tolerante
from app.utils.intervalos import _resolver_lab, _validar_fecha, _norm
from app.utils.tool_logger import registrar_tool

from app.modules.metricas.service import MAX_PUNTOS, _un_valor

MAX_PUNTOS_SALIDA = MAX_PUNTOS
DIAS_MAX_HORA_LIBRE = 14

TIPOS_DATO = ("reservas", "equipos", "horas_libres", "correos")

AGRUPACIONES = {
    "reservas": ("laboratorio", "dia", "hora", "estado", "estudiante"),
    "equipos": ("laboratorio", "estado", "nombre"),
    "correos": ("estado", "tipo"),
    "horas_libres": ("laboratorio", "fecha"),
}

_ESTADOS_RESERVA = ("activa", "cancelada")


def _resolver_lab_id(conn, laboratorio):
    """Accepta id numérico o nombre libre ('circuitos', 'sistemas digitales'...)."""
    laboratorio = _un_valor(laboratorio)
    if laboratorio is None or str(laboratorio).strip() == "":
        return None
    texto = str(laboratorio).strip()
    if texto.isdigit():
        fila = conn.execute("SELECT * FROM laboratorios WHERE id = ?", (int(texto),)).fetchone()
        return fila
    return _resolver_lab(conn, texto)


def _meseta(rows: list[tuple[str, float]], agrupar: str) -> tuple[list[str], list[float], str | None]:
    """Recorta la serie a MAX_PUNTOS_SALIDA sin perder el sentido del gráfico."""
    etiquetas = [str(r[0]) for r in rows]
    valores = [r[1] for r in rows]
    if len(rows) <= MAX_PUNTOS_SALIDA:
        return etiquetas, valores, None

    # Series temporales: se agrupan por semana y, si sigue largo, por mes.
    if agrupar == "dia":
        semana = _agrupar_por(rows, lambda e: _clave_semana(e))
        if len(semana) <= MAX_PUNTOS_SALIDA:
            return [r[0] for r in semana], [r[1] for r in semana], (
                f"La serie tenía {len(rows)} días; se agrupó por semana para que quepa en la gráfica."
            )
        mes = _agrupar_por(rows, lambda e: e[:7])
        return (
            [r[0] for r in mes],
            [r[1] for r in mes],
            f"La serie tenía {len(rows)} días; se agrupó por mes para que quepa en la gráfica.",
        )

    # Series ordenadas (hora del día, fechas): se recortan sin alterar el orden.
    if agrupar in ("hora", "fecha"):
        return (
            etiquetas[:MAX_PUNTOS_SALIDA],
            valores[:MAX_PUNTOS_SALIDA],
            f"Se muestran los primeros {MAX_PUNTOS_SALIDA} de {len(rows)} puntos.",
        )

    top = sorted(rows, key=lambda r: r[1], reverse=True)[:MAX_PUNTOS_SALIDA]
    return (
        [r[0] for r in top],
        [r[1] for r in top],
        f"Se muestran los {MAX_PUNTOS_SALIDA} con mayor valor (de {len(rows)} en total).",
    )


def _agrupar_por(rows: list[tuple[str, float]], clave) -> list[tuple[str, float]]:
    orden: list[str] = []
    acumulado: dict[str, float] = {}
    for etiqueta, valor in rows:
        k = clave(etiqueta)
        if k not in acumulado:
            acumulado[k] = 0.0
            orden.append(k)
        acumulado[k] += valor
    return [(k, _num(acumulado[k])) for k in orden]


def _clave_semana(fecha_corta: str) -> str:
    """'2026-11-30' -> 'sem 30/11' (lunes de esa semana)"""
    try:
        d = date.fromisoformat(fecha_corta[:10])
        lunes = d - timedelta(days=d.weekday())
        return f"sem {lunes.strftime('%d/%m')}"
    except ValueError:
        return fecha_corta


def _num(v) -> int | float:
    v = float(v)
    return int(v) if v.is_integer() else v


def _filas(rows) -> list[tuple[str, float]]:
    return [(str(r[0]), _num(r[1])) for r in rows]


def _fecha_corta(etiqueta: str) -> str:
    """'2026-11-30' -> '30/11' y '2026-11' -> '11/2026'; el resto se queda igual."""
    if len(etiqueta) == 10 and etiqueta[4] == "-":
        try:
            return date.fromisoformat(etiqueta).strftime("%d/%m")
        except ValueError:
            return etiqueta
    if len(etiqueta) == 7 and etiqueta[4] == "-":
        return f"{etiqueta[5:]}/{etiqueta[:4]}"
    return etiqueta


def _donde(condiciones: list[str], params: list) -> str:
    return "WHERE " + " AND ".join(condiciones) if condiciones else ""


def _sin_datos(mensaje: str) -> dict:
    return {"ok": False, "mensaje": mensaje, "etiquetas": [], "valores": []}


# ------------------------------------------------------------------ Consulta
@tool_tolerante
def consultar_datos_metrica(
    tipo_dato: str,
    agrupar: str,
    fecha_desde: str = "",
    fecha_hasta: str = "",
    laboratorio: str = "",
    estado: str = "",
) -> dict:
    """Entrega datos crudos agregados del sistema para que el agente construya una métrica.

    Úsala ANTES de crear_metrica cuando la gráfica deba reflejar datos reales
    (reservas, equipos, horas libres o correos). Devuelve listas de etiquetas
    y valores listas para graficar.

    Args:
      tipo_dato: 'reservas', 'equipos', 'horas_libres' o 'correos'.
      agrupar: cómo se resume el dato.
        reservas -> 'laboratorio' | 'dia' | 'hora' | 'estado' | 'estudiante'
        equipos -> 'laboratorio' | 'estado' | 'nombre'
        correos -> 'estado' | 'tipo'
        horas_libres -> 'laboratorio' | 'fecha'
      fecha_desde: inicio del rango AAAA-MM-DD (opcional; en reservas sin rango usa todo).
      fecha_hasta: fin del rango AAAA-MM-DD (opcional).
      laboratorio: nombre o id del laboratorio para filtrar (opcional salvo
        horas_libres agrupado por 'fecha').
      estado: en reservas, 'activa' | 'cancelada' (opcional). En equipos, 'operativo' |
        'mantenimiento' | 'baja' (opcional).
    """
    # El SDK puede entregar los argumentos como wrappers de protobuf
    tipo_dato = str(_un_valor(tipo_dato) or "")
    agrupar = str(_un_valor(agrupar) or "")
    fecha_desde = str(_un_valor(fecha_desde) or "").strip()
    fecha_hasta = str(_un_valor(fecha_hasta) or "").strip()
    laboratorio = str(_un_valor(laboratorio) or "").strip()
    estado = str(_un_valor(estado) or "").strip()

    registrar_tool(
        "consultar_datos_metrica",
        tipo_dato=tipo_dato,
        agrupar=agrupar,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
    )

    tipo = _norm(tipo_dato)
    grupo = _norm(agrupar)

    if tipo not in TIPOS_DATO:
        return _sin_datos(
            f"No conozco el tipo de dato '{tipo_dato}'. Opciones: {', '.join(TIPOS_DATO)}."
        )
    if grupo not in AGRUPACIONES[tipo]:
        return _sin_datos(
            f"'{agrupar}' no sirve para {tipo}. Usa uno de: {', '.join(AGRUPACIONES[tipo])}."
        )

    if fecha_desde and _validar_fecha(fecha_desde) is None:
        return _sin_datos("fecha_desde debe tener formato AAAA-MM-DD.")
    if fecha_hasta and _validar_fecha(fecha_hasta) is None:
        return _sin_datos("fecha_hasta debe tener formato AAAA-MM-DD.")
    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
        return _sin_datos("fecha_desde no puede ser posterior a fecha_hasta.")

    if tipo == "horas_libres":
        return _horas_libres(grupo, fecha_desde, fecha_hasta, laboratorio)

    with closing(_conectar()) as conn:
        lab = _resolver_lab_id(conn, laboratorio)
        if laboratorio and lab is None:
            nombres = [l["nombre"] for l in conn.execute("SELECT nombre FROM laboratorios")]
            return _sin_datos(
                f"No reconozco el laboratorio '{laboratorio}'. Opciones: {', '.join(nombres)}."
            )

        if tipo == "reservas":
            salida = _reservas(conn, grupo, lab, fecha_desde, fecha_hasta, estado)
        elif tipo == "equipos":
            salida = _equipos(conn, grupo, lab, estado)
        else:
            salida = _correos(conn, grupo)

        if salida.get("ok") and not salida.get("valores"):
            return _sin_datos(
                f"No hay datos de {tipo} que coincidan con esa agrupación y esos filtros. "
                "Prueba con otro rango de fechas, otro laboratorio o quita filtros."
            )
        return salida


# ------------------------------------------------------------------ Reservas
def _condiciones_reservas(lab, fecha_desde, fecha_hasta, estado) -> tuple[list[str], list]:
    cond = ["1=1"]
    params: list = []
    if fecha_desde:
        cond.append("fecha >= ?")
        params.append(fecha_desde)
    if fecha_hasta:
        cond.append("fecha <= ?")
        params.append(fecha_hasta)
    if lab is not None:
        cond.append("laboratorio_id = ?")
        params.append(lab["id"])
    estado_limpio = _norm(estado or "")
    if estado_limpio:
        cond.append("estado = ?")
        params.append(estado_limpio)
    return cond, params


def _reservas(conn, grupo, lab, fecha_desde, fecha_hasta, estado) -> dict:
    estado_limpio = _norm(estado or "")
    if estado_limpio and estado_limpio not in _ESTADOS_RESERVA:
        return _sin_datos(f"estado debe ser 'activa' o 'cancelada' (recibí '{estado}').")

    cond, params = _condiciones_reservas(lab, fecha_desde, fecha_hasta, estado)
    where = _donde(cond, params)

    if grupo == "laboratorio":
        filas = conn.execute(
            "SELECT l.nombre AS etiqueta, COUNT(*) AS valor "
            "FROM reservas r JOIN laboratorios l ON l.id = r.laboratorio_id "
            f"{where} "
            "GROUP BY l.nombre ORDER BY valor DESC",
            params,
        ).fetchall()
        et, va, nota = _meseta(_filas(filas), grupo)
        return _ok("reservas", "laboratorio", "por laboratorio", et, va, nota)

    if grupo == "estado":
        filas = conn.execute(
            f"SELECT estado AS etiqueta, COUNT(*) AS valor FROM reservas {where} "
            "GROUP BY estado ORDER BY valor DESC",
            params,
        ).fetchall()
        et, va, nota = _meseta(_filas(filas), grupo)
        return _ok("reservas", "estado", "por estado", et, va, nota)

    if grupo == "estudiante":
        filas = conn.execute(
            f"SELECT nombre AS etiqueta, COUNT(*) AS valor FROM reservas {where} "
            "GROUP BY codigo_estudiante, nombre ORDER BY valor DESC",
            params,
        ).fetchall()
        et, va, nota = _meseta(_filas(filas), grupo)
        return _ok("reservas", "estudiante", "por estudiante", et, va, nota)

    if grupo == "dia":
        filas = conn.execute(
            f"SELECT fecha AS etiqueta, COUNT(*) AS valor FROM reservas {where} "
            "GROUP BY fecha ORDER BY fecha ASC",
            params,
        ).fetchall()
        # se agrupa (semana/mes) con la fecha ISO y recién al final se acorta a dd/mm
        et, va, nota = _meseta(_filas(filas), "dia")
        et = [_fecha_corta(e) for e in et]
        return _ok("reservas", "dia", "por día", et, va, nota)

    # grupo == 'hora'
    filas = conn.execute(
        f"SELECT hora_inicio AS etiqueta, COUNT(*) AS valor FROM reservas {where} "
        "GROUP BY hora_inicio ORDER BY hora_inicio ASC",
        params,
    ).fetchall()
    et, va, nota = _meseta(_filas(filas), grupo)
    return _ok("reservas", "hora", "por hora de inicio", et, va, nota)


# -------------------------------------------------------------------- Equipos
def _equipos(conn, grupo, lab, estado) -> dict:
    cond = ["1=1"]
    params: list = []
    if lab is not None:
        cond.append("e.laboratorio_id = ?")
        params.append(lab["id"])
    estado_limpio = _norm(estado or "")
    if estado_limpio:
        cond.append("e.estado = ?")
        params.append(estado_limpio)
    where = _donde(cond, params)

    if grupo == "laboratorio":
        filas = conn.execute(
            "SELECT l.nombre AS etiqueta, COUNT(*) AS valor "
            "FROM equipos e JOIN laboratorios l ON l.id = e.laboratorio_id "
            f"{where} GROUP BY l.nombre ORDER BY valor DESC",
            params,
        ).fetchall()
    elif grupo == "nombre":
        filas = conn.execute(
            f"SELECT e.nombre AS etiqueta, COUNT(*) AS valor FROM equipos e {where} "
            "GROUP BY e.nombre ORDER BY valor DESC",
            params,
        ).fetchall()
    else:
        filas = conn.execute(
            f"SELECT e.estado AS etiqueta, COUNT(*) AS valor FROM equipos e {where} "
            "GROUP BY e.estado ORDER BY valor DESC",
            params,
        ).fetchall()

    et, va, nota = _meseta(_filas(filas), grupo)
    if not va:
        return _sin_datos("No hay equipos que coincidan con ese filtro.")
    return _ok("equipos", grupo, f"por {grupo}", et, va, nota)


# -------------------------------------------------------------------- Correos
def _correos(conn, grupo) -> dict:
    rows = conn.execute(
        f"SELECT {grupo} AS etiqueta, COUNT(*) AS valor FROM correos "
        f"GROUP BY {grupo} ORDER BY valor DESC"
    ).fetchall()
    et, va, nota = _meseta(_filas(rows), grupo)
    if not va:
        return _sin_datos("Todavía no hay correos registrados.")
    return _ok("correos", grupo, f"por {grupo}", et, va, nota)


# --------------------------------------------------------------- Horas libres
def _horas_libres(grupo, fecha_desde, fecha_hasta, laboratorio) -> dict:
    if not fecha_desde or not fecha_hasta:
        return _sin_datos(
            "Para horas_libres necesitas fecha_desde y fecha_hasta "
            f"(máximo {DIAS_MAX_HORA_LIBRE} días)."
        )
    d1, d2 = _validar_fecha(fecha_desde), _validar_fecha(fecha_hasta)
    dias = (d2 - d1).days + 1
    if dias <= 0:
        return _sin_datos("El rango de fechas no contiene ningún día.")
    if dias > DIAS_MAX_HORA_LIBRE:
        return _sin_datos(
            f"El rango tiene {dias} días; el máximo para horas_libres es {DIAS_MAX_HORA_LIBRE}."
        )

    with closing(_conectar()) as conn:
        labs = conn.execute("SELECT * FROM laboratorios WHERE permite_reserva = 1").fetchall()

        if grupo == "fecha":
            lab = _resolver_lab_id(conn, laboratorio)
            if lab is None:
                return _sin_datos(
                    "Agrupar por 'fecha' requiere indicar el laboratorio en el parámetro laboratorio."
                )
            if not lab["permite_reserva"]:
                return _sin_datos(f"{lab['nombre']} no maneja reservas de horas libres.")

            rows = []
            actual = d1
            while actual <= d2:
                f = actual.strftime("%Y-%m-%d")
                horas = _horas_disponibles(lab["id"], f)
                rows.append((actual.strftime("%d/%m"), horas))
                actual += timedelta(days=1)
            et, va, nota = _meseta(rows, "fecha")
            return _ok(
                "horas_libres", "fecha", f"de {lab['nombre']} por fecha", et, va, nota,
                unidad="horas",
            )

        rows = []
        for lab in labs:
            total = 0.0
            actual = d1
            while actual <= d2:
                total += _horas_disponibles(lab["id"], actual.strftime("%Y-%m-%d"))
                actual += timedelta(days=1)
            rows.append((lab["nombre"], _num(total)))
        rows = [r for r in rows if r[1] > 0]
        if not rows:
            return _sin_datos("Ningún laboratorio tiene horas libres en ese rango de fechas.")
        et, va, nota = _meseta(rows, "laboratorio")
        return _ok(
            "horas_libres", "laboratorio", "por laboratorio", et, va, nota, unidad="horas"
        )


def _horas_disponibles(lab_id: int, fecha: str) -> float:
    """Horas libres de un laboratorio en un día (intervalos 'HH:MM a HH:MM')."""
    try:
        disp = calcular_disponibilidad(lab_id, fecha)
    except Exception:
        return 0.0
    if disp.get("error"):
        return 0.0
    minutos = 0
    for texto in disp.get("horas_libres", []):
        try:
            ini, fin = texto.split(" a ")
            h1, m1 = (int(x) for x in ini.split(":"))
            h2, m2 = (int(x) for x in fin.split(":"))
            minutos += (h2 * 60 + m2) - (h1 * 60 + m1)
        except (ValueError, AttributeError):
            continue
    return round(minutos / 60, 1)


# ------------------------------------------------------------------ Armado
def _ok(tipo, agrupar, descripcion, etiquetas, valores, nota=None, unidad="", total=None) -> dict:
    return {
        "ok": True,
        "tipo_dato": tipo,
        "agrupar": agrupar,
        "descripcion": descripcion,
        "etiquetas": etiquetas,
        "valores": valores,
        "n": len(valores),
        "total": sum(valores) if total is None else total,
        "unidad": unidad,
        "nota": nota or "",
        "mensaje": (
            "Datos listos. Ahora usa crear_metrica con estas etiquetas y valores "
            "(máximo 20 puntos)."
        ),
    }
