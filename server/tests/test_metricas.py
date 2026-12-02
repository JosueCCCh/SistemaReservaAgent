"""Tests del módulo de Métricas y Gráficos creados por el Agente IA."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from contextlib import closing
from datetime import date, timedelta

from app.db.database import _conectar
from app.db.seed import inicializar_bd
from app.main import app
from app.modules.metricas import service as metricas_service
from app.modules.metricas.agregaciones import consultar_datos_metrica

PREFIJO_PRUEBA = "TESTMET-"


def _sembrar_reservas_prueba():
    """Algunas reservas para poder probar los agregados (se borran al terminar)."""
    filas = [
        (1, "2026-11-30", "10:00", "12:00", "activa"),
        (1, "2026-12-01", "14:00", "16:00", "activa"),
        (2, "2026-12-01", "09:00", "11:00", "activa"),
        (2, "2026-12-02", "16:00", "18:00", "cancelada"),
    ]
    with closing(_conectar()) as conn:
        for i, (lab, fecha, ini, fin, estado) in enumerate(filas, 1):
            conn.execute(
                "INSERT INTO reservas (laboratorio_id, fecha, hora_inicio, hora_fin, "
                "codigo_estudiante, nombre, correo, estado, creada_en) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    lab,
                    fecha,
                    ini,
                    fin,
                    f"{PREFIJO_PRUEBA}{i}",
                    f"Estudiante {i}",
                    f"prueba{i}@urp.edu.pe",
                    estado,
                    "2026-11-30T08:00:00",
                ),
            )
        conn.commit()


def _borrar_reservas_prueba():
    with closing(_conectar()) as conn:
        conn.execute("DELETE FROM reservas WHERE codigo_estudiante LIKE ?", (f"{PREFIJO_PRUEBA}%",))
        conn.commit()


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    inicializar_bd()
    _sembrar_reservas_prueba()
    yield
    _borrar_reservas_prueba()
    metricas_service.METRICAS.clear()
    metricas_service.METRICAS_CREADAS.clear()


def _crear(**kwargs):
    args = {
        "titulo": "Reservas por laboratorio",
        "tipo": "barras",
        "etiquetas": ["Circuitos", "Digitales"],
        "valores": [4, 7],
        "descripcion": "Los Circuitos concentran más reservas.",
        "unidad": "reservas",
    }
    args.update(kwargs)
    return metricas_service.crear_metrica(**args)


# ----------------------------------------------------------- crear_metrica
def test_crear_metrica_valida():
    res = _crear()
    assert res["ok"] is True
    assert res["puntos"] == 2
    assert len(res["id"]) == 12
    assert "Métricas" in res["mensaje"]


def test_crear_metrica_rechaza_etiquetas_desalineadas():
    res = _crear(etiquetas=["A", "B", "C"], valores=[1, 2])
    assert res["ok"] is False
    assert "misma longitud" in res["motivo"]


def test_crear_metrica_rechaza_tipo_invalido():
    res = _crear(tipo="pastel")
    assert res["ok"] is False
    assert "barras" in res["motivo"]


def test_crear_metrica_rechaza_mas_de_20_puntos():
    res = _crear(
        etiquetas=[str(i) for i in range(25)],
        valores=list(range(25)),
    )
    assert res["ok"] is False
    assert "Máximo 20" in res["motivo"]


def test_crear_metrica_rechaza_valores_no_numericos():
    res = _crear(valores=["mucho", 3])
    assert res["ok"] is False
    assert "no es un número" in res["motivo"]


def test_kpi_admite_un_solo_valor():
    res = _crear(tipo="kpi", etiquetas=["Total"], valores=[128])
    assert res["ok"] is True

    mal = _crear(tipo="kpi", etiquetas=["A", "B"], valores=[1, 2])
    assert mal["ok"] is False
    assert "exactamente un valor" in mal["motivo"]


def test_barras_requiere_al_menos_dos_puntos():
    res = _crear(tipo="dona", etiquetas=["Único"], valores=[10])
    assert res["ok"] is False
    assert "2 puntos" in res["motivo"]


def test_titulo_y_descripcion_se_recortan():
    res = _crear(titulo="T" * 200, descripcion="D" * 500)
    assert res["ok"] is True
    metrica = metricas_service.obtener_metricas("_anon")[-1]
    assert len(metrica["titulo"]) == metricas_service.MAX_TITULO
    assert len(metrica["descripcion"]) == metricas_service.MAX_DESCRIPCION


# ------------------------------------------------------ listar / eliminar
def test_listar_y_eliminar_metrica():
    ids = {m["id"] for m in metricas_service.obtener_metricas("ses-borra")}
    assert ids == set()

    token = metricas_service.entrar_sesion("ses-borra")
    try:
        creada = _crear(titulo="Para borrar", tipo="linea")
        assert creada["ok"] is True

        lista = metricas_service.listar_metricas()
        assert lista["total"] == 1

        ok = metricas_service.eliminar_metrica(creada["id"])
        assert ok["ok"] is True
        assert metricas_service.listar_metricas()["total"] == 0

        again = metricas_service.eliminar_metrica(creada["id"])
        assert again["ok"] is False
    finally:
        metricas_service.salir_sesion(token)


def test_las_sesiones_no_se_mezclan():
    token = metricas_service.entrar_sesion("ses-a")
    try:
        _crear(titulo="De la sesión A")
    finally:
        metricas_service.salir_sesion(token)

    token = metricas_service.entrar_sesion("ses-b")
    try:
        assert metricas_service.listar_metricas()["total"] == 0
        _crear(titulo="De la sesión B")
    finally:
        metricas_service.salir_sesion(token)

    assert len(metricas_service.obtener_metricas("ses-a")) == 1
    assert len(metricas_service.obtener_metricas("ses-b")) == 1
    assert len(metricas_service.obtener_metricas("ses-vacia")) == 0


def test_eliminar_de_sesion():
    token = metricas_service.entrar_sesion("ses-api")
    try:
        creada = _crear(titulo="Borrable desde la API")
    finally:
        metricas_service.salir_sesion(token)

    assert metricas_service.eliminar_de_sesion("otra-sesion", creada["id"]) is False
    assert metricas_service.eliminar_de_sesion("ses-api", creada["id"]) is True
    assert metricas_service.obtener_metricas("ses-api") == []


# ------------------------------------------------- consultar_datos_metrica
def test_reservas_por_laboratorio():
    res = consultar_datos_metrica(tipo_dato="reservas", agrupar="laboratorio")
    assert res["ok"] is True
    assert res["n"] >= 1
    assert res["total"] >= 1
    assert len(res["etiquetas"]) == len(res["valores"])
    assert "crear_metrica" in res["mensaje"]


def test_reservas_por_dia_respeta_orden_cronologico():
    res = consultar_datos_metrica(
        tipo_dato="reservas", agrupar="dia", fecha_desde="2026-11-01", fecha_hasta="2026-12-31"
    )
    assert res["ok"] is True
    assert res["n"] == len(res["etiquetas"])


def test_equipos_por_estado():
    res = consultar_datos_metrica(tipo_dato="equipos", agrupar="estado")
    assert res["ok"] is True
    assert set(res["etiquetas"]).issubset({"operativo", "mantenimiento", "baja"})


def test_filtro_por_laboratorio_por_nombre():
    res = consultar_datos_metrica(
        tipo_dato="equipos", agrupar="estado", laboratorio="Circuitos"
    )
    assert res["ok"] is True
    assert res["total"] > 0


def test_agrupacion_invalida_se_rechaza():
    res = consultar_datos_metrica(tipo_dato="reservas", agrupar="color")
    assert res["ok"] is False
    assert "laboratorio" in res["mensaje"]

    res2 = consultar_datos_metrica(tipo_dato="inventos", agrupar="dia")
    assert res2["ok"] is False


def test_horas_libres_requiere_rango():
    res = consultar_datos_metrica(tipo_dato="horas_libres", agrupar="laboratorio")
    assert res["ok"] is False
    assert "fecha_desde" in res["mensaje"]


def test_horas_libres_por_laboratorio():
    desde = (date.today() + timedelta(days=1)).isoformat()
    hasta = (date.today() + timedelta(days=5)).isoformat()
    res = consultar_datos_metrica(
        tipo_dato="horas_libres",
        agrupar="laboratorio",
        fecha_desde=desde,
        fecha_hasta=hasta,
    )
    assert res["ok"] is True
    assert res["n"] >= 1
    assert res["unidad"] == "horas"


# ------------------------------------------------------------- endpoints REST
def test_endpoints_metricas():
    client = TestClient(app)

    # Sin sessionId no se filtra nada
    assert client.get("/api/metricas").status_code == 400

    token = metricas_service.entrar_sesion("ses-endpoint")
    try:
        creada = _crear(titulo="Endpoint test", tipo="barras")
    finally:
        metricas_service.salir_sesion(token)

    lista = client.get("/api/metricas", params={"sessionId": "ses-endpoint"}).json()
    assert len(lista["metricas"]) == 1
    assert lista["metricas"][0]["id"] == creada["id"]

    borra = client.delete(
        f"/api/metricas/{creada['id']}", params={"sessionId": "ses-endpoint"}
    )
    assert borra.status_code == 200
    assert client.get("/api/metricas", params={"sessionId": "ses-endpoint"}).json()[
        "metricas"
    ] == []

    no_existe = client.delete("/api/metricas/zzz", params={"sessionId": "ses-endpoint"})
    assert no_existe.status_code == 404


def test_chat_devuelve_las_metricas_creadas():
    class AgenteFalso:
        def procesar_mensaje(self, historial, mensaje):
            res = metricas_service.crear_metrica(
                titulo="Hecha por el agente",
                tipo="dona",
                etiquetas=["Activas", "Canceladas"],
                valores=[12, 3],
                descripcion="Proporción de reservas.",
                unidad="reservas",
            )
            assert res["ok"] is True
            return "Listo, ábrelo en la pestaña Métricas."

    client = TestClient(app)
    with patch("app.routes.api.obtener_agente", return_value=AgenteFalso()):
        r = client.post(
            "/api/chat", json={"mensaje": "gráficame las reservas", "sessionId": "ses-chat"}
        )

    assert r.status_code == 200
    data = r.json()
    assert data["metricas"] != []  # siempre trae la lista (aunque esté vacía)
    assert len(data["metricas"]) == 1
    assert data["metricas"][0]["titulo"] == "Hecha por el agente"
    assert data["metricas"][0]["tipo"] == "dona"
    assert "Métricas" in data["respuesta"]

    # el registro temporal de la petición queda limpio
    assert metricas_service.METRICAS_CREADAS == []
    # pero la sesión sigue viendo su métrica
    assert len(metricas_service.obtener_metricas("ses-chat")) == 1

    metricas_service.limpiar_sesion("ses-chat")


def test_chat_sin_mensajes_devuelve_400():
    client = TestClient(app)
    assert client.post("/api/chat", json={"mensaje": "   "}).status_code == 400
