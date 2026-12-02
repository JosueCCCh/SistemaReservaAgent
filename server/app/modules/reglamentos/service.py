import os
import re
import shutil
from contextlib import closing
from pathlib import Path
from app.config import BASE_DIR, COLLECTION_NAME, RAG_DB_PATH
from app.db.database import _conectar
from app.modules.disponibilidad.service import _lab_no_encontrado
from app.utils.intervalos import _resolver_lab
from app.utils.tool_logger import registrar_tool

try:
    import chromadb
except ImportError:
    chromadb = None

# Fuente versionada de la base vectorial (se copia a RAG_DB_PATH si falta; ver tools/setup-rag.mjs)
FUENTE_RAG = str(Path(BASE_DIR).parent / "rag_labs_urp" / "chroma_db")

# Prefijo con el que se ingirieron los chunks: "[Reglamento ... (Art. 17)] texto..."
_PREFIJO_CITA = re.compile(r"^\[[^\]]+\]\s*")

# El RAG (ChromaDB) es la ÚNICA fuente de reglamentos: si no conecta, no hay respaldo.
MENSAJE_RAG_CAIDO = (
    "No se ha podido conectar con los reglamentos. "
    "La base de conocimiento (ChromaDB) no está disponible, inténtalo de nuevo más tarde."
)

RAG_ACTIVO: "RAGVectorStore | None" = None
_rag_inicializado = False


class RAGVectorStore:
    """Clase para cargar la base de datos vectorial (ChromaDB) igual que en Agente_IA_labs_urp.ipynb"""

    def __init__(self, persit_directory: str = RAG_DB_PATH, collection_name: str = COLLECTION_NAME):
        self.persit_directory = persit_directory
        self.collection_name = collection_name
        self.collection = None

        if chromadb is None or not os.path.exists(self.persit_directory):
            return

        self.client = chromadb.PersistentClient(path=self.persit_directory)
        try:
            self.collection = self.client.get_collection(collection_name)
            print("Coleccion ChromaDB cargada")
        except Exception as e:
            print(f"Error al cargar la coleccion ChromaDB: {e}")
            self.collection = None

    def search(self, query: str, n_results: int = 5, filter_metadata: dict | None = None):
        if not self.collection:
            return []
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filter_metadata,
            )
            documents = []
            if results["documents"] and results["documents"][0]:
                for i in range(len(results["documents"][0])):
                    meta = results["metadatas"][0][i] if results["metadatas"] else {}
                    doc = {
                        "text": results["documents"][0][i],
                        "metadata": meta,
                        "cita": self.formato_cita(meta),
                        "distance": results["distances"][0][i] if results["distances"] else None,
                    }
                    documents.append(doc)
            return documents
        except Exception as e:
            print(f"Error en la busqueda del RAG: {e}")
            return []

    @staticmethod
    def formato_cita(meta: dict) -> str:
        """Arma la cita: Documento (Art. 17)"""
        if "articulo" in meta:
            ref = meta["articulo"] if meta["articulo"] in ("general", "preámbulo") else f"Art. {meta['articulo']}"
        elif "seccion" in meta:
            ref = f"Sección {meta['seccion']}"
        else:
            ref = ""
        return f"{meta.get('documento', meta.get('source', ''))} ({ref})"

    def listar_documentos(self):
        if not self.collection:
            return []
        data = self.collection.get(include=["metadatas"])
        vistos = {}
        for m in data["metadatas"]:
            vistos[m["documento"]] = {
                "documento": m["documento"],
                "laboratorio": m["laboratorio"],
                "escuela": m["escuela"],
                "tipo": m["tipo"],
            }
        return list(vistos.values())

    def count(self) -> int:
        if self.collection:
            return self.collection.count()
        return 0

    def probar(self) -> tuple[bool, str]:
        """Ejecuta una búsqueda real: descarga/prepara el modelo ONNX y valida la colección.

        A diferencia de `search`, aquí los errores NO se tragan: sirve para decidir si el
        RAG queda activo o si la fuente no existe (en ese caso, mensaje de error al consultar).
        """
        if not self.collection:
            return False, f"coleccion no disponible en {self.persit_directory}"
        try:
            self.collection.query(query_texts=["prueba de consulta"], n_results=1)
            return True, f"{self.count()} chunks en '{self.collection_name}'"
        except Exception as e:  # noqa: BLE001 - queremos el motivo, no la excepción
            return False, f"{type(e).__name__}: {e}"


def inicializar_rag() -> "RAGVectorStore | None":
    """Prepara el RAG semántico una sola vez y lo deja registrado en `RAG_ACTIVO`.

    Idempotente: sirve tanto en el arranque del servidor (lifespan) como en la primera
    llamada a una tool. Si ChromaDB no está, falta la carpeta o el modelo ONNX no puede
    cargarse, deja `RAG_ACTIVO = None` y las tools responden con `MENSAJE_RAG_CAIDO`.
    """
    global RAG_ACTIVO, _rag_inicializado
    if _rag_inicializado:
        return RAG_ACTIVO
    _rag_inicializado = True

    # La BD vive fuera de data/ (que está en .gitignore): si falta, se copia desde su fuente.
    if not os.path.exists(RAG_DB_PATH) and os.path.exists(FUENTE_RAG):
        try:
            shutil.copytree(FUENTE_RAG, RAG_DB_PATH)
            print(f"[rag] Base copiada desde {FUENTE_RAG}")
        except OSError as e:
            print(f"[rag] No se pudo copiar la base ({e}); los reglamentos no podran consultarse")

    store = RAGVectorStore()
    ok, detalle = store.probar()
    if not ok:
        print(f"[rag] ChromaDB NO disponible ({detalle}) -> los reglamentos no podran consultarse")
        RAG_ACTIVO = None
        return None

    RAG_ACTIVO = store
    print(f"[rag] ChromaDB activo: {detalle}")
    return store


def _limpiar_texto(texto: str) -> str:
    """Quita el prefijo de cita embebido en el chunk para no repetirlo junto al badge."""
    return _PREFIJO_CITA.sub("", texto, count=1).strip()


def _rag_caido() -> dict:
    """Respuesta cuando ChromaDB no está disponible: el RAG es la única fuente de reglamentos."""
    return {"resultados": [], "nota": MENSAJE_RAG_CAIDO, "error": "rag_no_disponible"}


# ---------- TOOLS DEL AGENTE (Módulo Reglamentos / RAG) ----------
def buscar_reglamento(consulta: str, laboratorio: str = "") -> dict:
    """Busca en los reglamentos y manuales de los laboratorios de la URP (RAG) y devuelve fragmentos con su cita (documento y artículo).
    Úsala para normas, seguridad, procedimientos, préstamo de equipos, tolerancia de ingreso, recuperación de experimentos, taller de circuitos impresos, etc.

    Args:
      consulta: la pregunta o tema a buscar, en español.
      laboratorio: laboratorio al que se refiere el usuario (Circuitos, Sistemas Digitales, Telecomunicaciones, CIM o Metal Mecánica). Vacío si no menciona ninguno.
    """
    registrar_tool("buscar_reglamento", consulta=consulta, laboratorio=laboratorio)
    if not consulta or not consulta.strip():
        return {"resultados": [], "nota": "Ingresa una consulta para buscar."}
    inicializar_rag()
    if not RAG_ACTIVO or RAG_ACTIVO.count() == 0:
        print("[rag] busqueda rechazada: ChromaDB no disponible")
        return _rag_caido()

    filtro = None
    if laboratorio.strip():
        with closing(_conectar()) as conn:
            lab = _resolver_lab(conn, laboratorio)
            if not lab:
                return _lab_no_encontrado(conn)
            filtro = {"laboratorio": lab["nombre"]}

    resultados = RAG_ACTIVO.search(consulta, n_results=5, filter_metadata=filtro)
    if not resultados:
        return {
            "resultados": [],
            "nota": "No encontré información en los reglamentos para esa consulta.",
            "motor": "chroma",
        }

    salida = []
    for r in resultados:
        item = {
            "cita": r["cita"],
            "laboratorio": r["metadata"].get("laboratorio", ""),
            "texto": _limpiar_texto(r["text"])[:1500],
        }
        if r["distance"] is not None:
            item["relevancia"] = round(1 - r["distance"], 3)
        salida.append(item)
    return {"resultados": salida, "motor": "chroma"}


def listar_documentos() -> dict:
    """Devuelve los documentos y laboratorios reales de la base de conocimiento (RAG). Úsala cuando pregunten qué documentos, reglamentos o laboratorios hay."""
    registrar_tool("listar_documentos")
    inicializar_rag()
    if not RAG_ACTIVO or RAG_ACTIVO.count() == 0:
        print("[rag] listado rechazado: ChromaDB no disponible")
        return {
            "laboratorios": [],
            "documentos": [],
            "nota": MENSAJE_RAG_CAIDO,
            "error": "rag_no_disponible",
        }
    docs = RAG_ACTIVO.listar_documentos()
    if not docs:
        return {
            "laboratorios": [],
            "documentos": [],
            "nota": "No hay documentos cargados en la base de conocimiento.",
            "motor": "chroma",
        }
    labs = sorted({d["laboratorio"] for d in docs})
    return {"laboratorios": labs, "documentos": docs, "motor": "chroma"}
