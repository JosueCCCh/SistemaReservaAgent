"""RAG semántico (ChromaDB): la única fuente de reglamentos.

Estos tests comprueban lo que promete el README: búsqueda semántica sobre la colección
`reglamentos_labs` con citas normativas, y que si Chroma no está disponible la herramienta
responde con un mensaje claro en vez de fallar en silencio.
"""
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.db.seed import inicializar_bd
from app.main import app
from app.modules.reglamentos import service as reglamentos
from app.modules.reglamentos.service import (
    buscar_reglamento,
    inicializar_rag,
    listar_documentos,
)


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    inicializar_bd()
    with patch(
        "app.modules.reservas.service._enviar_correo",
        return_value={"destinatario": "prueba@urp.edu.pe", "estado": "simulado"},
    ):
        yield


def test_rag_chroma_activo_con_toda_la_coleccion():
    store = inicializar_rag()
    assert store is not None, "ChromaDB debería estar activo (carpeta data/chroma_db)"
    assert store.count() == 365
    assert store.collection_name == "reglamentos_labs"


def test_busqueda_semantica_sin_palabras_literales():
    """El usuario no repite el texto del artículo: aun así debe encontrarlo."""
    res = buscar_reglamento("debo dejar el carnet para usar horas libres", "")
    assert res["motor"] == "chroma"
    assert res["resultados"], "debería haber resultados semánticos"
    top = res["resultados"][0]
    # El corpus nuevo trae el manual de horas libres (Sección 9) que cita el Art. 28,
    # o el reglamento directamente: ambos son aciertos válidos.
    assert "horas libres" in top["texto"].lower()
    assert "Art. 28" in top["cita"] or "Art. 28" in top["texto"] or "Sección 9" in top["cita"]
    assert top["relevancia"] > 0
    # El chunk trae la cita embebida "[Reglamento ... (Art. 28)]": no debe duplicarse.
    assert not top["texto"].startswith("[")


def test_filtro_por_laboratorio_con_cita_exacta():
    res = buscar_reglamento("minutos de tolerancia", "Circuitos y Dispositivos")
    assert res["motor"] == "chroma"
    assert "Art. 17" in res["resultados"][0]["cita"]
    assert "15 minutos" in res["resultados"][0]["texto"]
    assert res["resultados"][0]["laboratorio"] == "Circuitos y Dispositivos"


def test_listar_documentos_desde_chroma():
    docs = listar_documentos()
    assert docs["motor"] == "chroma"
    assert len(docs["laboratorios"]) == 5
    assert len(docs["documentos"]) == 8  # 5 reglamentos + 3 manuales
    assert {"documento", "laboratorio", "escuela", "tipo"} <= set(docs["documentos"][0])


def test_mensaje_claro_cuando_chroma_no_disponible():
    """Sin Chroma la tool responde con un mensaje claro (no resultados vacíos sin explicar)."""
    original = (reglamentos.RAG_ACTIVO, reglamentos._rag_inicializado)
    reglamentos.RAG_ACTIVO = None
    reglamentos._rag_inicializado = True  # evita que la tool vuelva a inicializar
    try:
        res = buscar_reglamento("minutos de tolerancia", "Circuitos y Dispositivos")
        assert res["resultados"] == []
        assert res["error"] == "rag_no_disponible"
        assert "No se ha podido conectar con los reglamentos" in res["nota"]

        docs = listar_documentos()
        assert docs["documentos"] == []
        assert docs["error"] == "rag_no_disponible"
        assert "No se ha podido conectar con los reglamentos" in docs["nota"]
    finally:
        reglamentos.RAG_ACTIVO, reglamentos._rag_inicializado = original


def test_endpoints_reglamentos_usan_el_rag():
    client = TestClient(app)

    docs = client.get("/api/reglamentos/documentos").json()
    assert len(docs["laboratorios"]) == 5

    res = client.get("/api/reglamentos/buscar", params={"q": "carnet horas libres"}).json()
    assert res["motor"] == "chroma"
    assert res["resultados"]

    # Consulta vacía: respuesta inmediata, sin embedding inútil.
    vacia = client.get("/api/reglamentos/buscar", params={"q": ""}).json()
    assert "resultados" in vacia
