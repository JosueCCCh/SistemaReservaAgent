# 🎓 Sistema de Reserva de Laboratorios URP + Agente IA & RAG

Sistema web integral para la gestión y reserva de horas libres en los laboratorios de la **Universidad Ricardo Palma (URP)**, integrado con un **Agente Inteligente (Google Gemini)** dotado de **Function Calling** y un motor **RAG (Retrieval-Augmented Generation)** para consulta de reglamentos y normativas de seguridad.

---

## 🚀 Características Principales

- **Dashboard Web Moderno y Responsivo:** Construido con **React 18, TypeScript y Vite**. Sin necesidad de login; la identidad se valida mediante el código universitario del estudiante.
- **Motor de Disponibilidad en Tiempo Real:**
  $$\text{Horas Libres} = \text{Horario Atención} - (\text{Refrigerios} \cup \text{Clases Ocupadas} \cup \text{Reservas Activas})$$
  Filtra automáticamente horas y fechas pasadas en zona horaria `America/Lima` (UTC-5).
- **Asistente IA con Function Calling (Gemini):** Chatbot interactivo con 13 tools distribuidas en sus módulos de dominio — disponibilidad, reservas, equipos, reglamentos y métricas — con soporte de historial de conversación.
- **RAG de Reglamentos y Manuales:** Búsqueda semántica con ChromaDB (`rag_labs_urp/chroma_db`, colección `reglamentos_labs`) como única fuente de reglamentos, con citas normativas precisas (*Documento + Artículo*); si ChromaDB no está disponible responde con un mensaje claro de error.
- **Notificaciones Automáticas por Correo:** Integración con **smtplib + Gmail SMTP** para el envío de confirmaciones, cancelaciones y actualizaciones de equipos con recordatorios de los artículos relevantes del reglamento URP.
- **Control de Concurrencia:** Base de datos **SQLite (WAL mode)** que previene colisiones y dobles reservas simultáneas.
- **Renderizado Markdown en el Chat:** Los mensajes del asistente se renderizan con `react-markdown` y `@tailwindcss/typography` para mostrar negritas, listas y formato correctamente.

---

## 🏗️ Arquitectura del Sistema

```
┌──────────────────────────────────────────────┐
│           Dashboard Web (React + TS)         │
│  [Inicio] [Laboratorios] [Reservar] [RAG]    │
│  [Métricas IA]  [+ Chatbot IA Flotante]      │
└──────────────────────┬───────────────────────┘
                       │ HTTP / JSON
                       ▼
┌──────────────────────────────────────────────┐
│          Backend Python + FastAPI            │
│  (Rutas REST, Servicios de Negocio, Pydantic)│
└───────┬──────────────┬──────────────┬────────┘
        │              │              │
 ┌──────▼──────┐ ┌─────▼──────┐ ┌─────▼──────────┐
 │   SQLite    │ │ Gemini API │ │  smtplib/Gmail  │
 │ (SQLite) │ │ (Agent IA) │ │  (SMTP SSL)    │
 └─────────────┘ └────────────┘ └────────────────┘
         │
  ┌──────▼──────┐
  │  ChromaDB   │  (opcional: RAG semántico)
  └─────────────┘
```

---

## 🛠️ Stack Tecnológico

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, `react-markdown`, `@tailwindcss/typography`, Lucide Icons.
- **Backend:** Python 3.11+, FastAPI, Uvicorn, SQLite3 (WAL), Pydantic v2.
- **Inteligencia Artificial:** `google-generativeai` SDK con `gemini-3.5-flash-lite` y Function Calling con automatic function calling habilitado.
- **RAG:** ChromaDB (semántico), única fuente de reglamentos; si no conecta, la tool responde con un mensaje de error.
- **Correos:** `smtplib` con autenticación de aplicación Gmail (SMTP SSL port 465).
- **Testing:** `pytest` con `httpx` y `fastapi.testclient`.

---

## 📁 Estructura del Proyecto

```
SistemaReservaAgent/
├── rag_labs_urp/                   # Fuente versionada de la BD vectorial (ChromaDB)
│   └── chroma_db/                  #   colección `reglamentos_labs`: 365 chunks, 8 documentos
├── tools/
│   ├── setup-rag.mjs               # npm run rag:setup -> copia chroma_db a server/data/
│   └── verificar-graficas.mjs
├── client/                         # Frontend React + Vite
│   ├── src/
│   │   ├── api/client.ts           # Funciones fetch a la API REST
│   │   ├── components/ChatWidget.tsx  # Chatbot IA con react-markdown
│   │   ├── components/MetricasModule.tsx  # Pestaña de métricas del agente
│   │   └── components/charts/Grafico.tsx  # Gráficas SVG (barras/linea/dona/kpi)
│   ├── tailwind.config.js
│   └── package.json
│
└── server/                         # Backend Python + FastAPI
    ├── .venv/                      # Virtualenv Python 3.12 (chromadb/onnxruntime)
    ├── app/
    │   ├── config.py               # Variables de entorno (.env)
    │   ├── main.py                 # Entrypoint FastAPI + CORS + lifespan (incluye inicializar_rag)
    │   ├── db/
    │   │   ├── database.py         # _conectar(), init_schema()
    │   │   └── seed.py             # inicializar_bd() con datos reales
    │   ├── utils/
    │   │   ├── intervalos.py       # Helpers de tiempo e intervalos
    │   │   ├── tool_logger.py      # LOG_TOOLS compartido entre módulos
    │   │   └── tool_kwargs.py      # tool_tolerante: defiende las tools de argumentos raros
    │   ├── modules/
    │   │   ├── laboratorios/service.py
    │   │   ├── disponibilidad/service.py   # + tool consultar_disponibilidad
    │   │   ├── notificaciones/service.py   # _enviar_correo (simulado/real)
    │   │   ├── reservas/service.py         # + tools crear/cancelar/equipos
    │   │   ├── reglamentos/service.py      # + tools buscar/listar, RAGVectorStore e inicializar_rag
    │   │   ├── metricas/
    │   │   │   ├── service.py              # store en memoria + tools crear/listar/borrar
    │   │   │   └── agregaciones.py         # + tool consultar_datos_metrica
    │   │   └── chat/agent.py               # AgenteAcademico + TOOLS list
    │   └── routes/api.py           # Endpoints FastAPI /api/*
    ├── data/chroma_db/             # Copia de trabajo (gitignorada) de rag_labs_urp/chroma_db
    ├── tests/
    │   ├── test_sistema.py         # Suite pytest (5 tests)
    │   ├── test_metricas.py        # Métricas: 21 tests
    │   └── test_rag.py             # RAG semántico: 6 tests (Chroma + mensaje de error si cae)
    ├── requirements.txt            # incluye chromadb>=1.5,<2
    └── .env
```

---

## 📋 Requisitos Previos

- **Python 3.11 o 3.12** (probado con 3.12: `chromadb` y `onnxruntime` todavía no publican wheels para Python 3.15, por eso el proyecto usa una venv en `server/.venv`)
- **Node.js 18+** (para el frontend)
- Cuenta y API Key de [Google AI Studio](https://aistudio.google.com/)
- Cuenta de Gmail con contraseña de aplicación habilitada (opcional, para correos reales)
- Base vectorial del RAG incluida en el repo: `rag_labs_urp/chroma_db` (colección `reglamentos_labs`, 365 chunks: 5 reglamentos + 3 manuales)

---

## ⚙️ Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone https://github.com/JosueCCCh/SistemaReservaAgent.git
cd SistemaReservaAgent
```

### 2. Configurar variables de entorno del servidor
El archivo `server/.env` ya incluye valores por defecto. Edítalo con tus credenciales:

```env
PORT=3000
DB_PATH=./data/reservas.db
TZ=America/Lima

# Notificaciones por Correo
MAIL_MODE=simulado           # 'real' para enviar Gmails | 'simulado' para pruebas locales
MAIL_FROM=tu_correo@gmail.com
MAIL_APP_PASSWORD=tu_clave_de_aplicacion_google
ALLOWED_EMAIL_DOMAINS=       # vacío = cualquier dominio; ej: urp.edu.pe

# Agente IA Gemini
GEMINI_API_KEY=tu_api_key_de_gemini
GEMINI_MODEL=gemini-3.5-flash-lite

# RAG ChromaDB (opcional)
RAG_DB_PATH=./data/chroma_db
COLLECTION_NAME=reglamentos_labs
```

### 3. Instalar dependencias del backend (Python)
```bash
cd server
py -3.12 -m venv .venv                      # Python 3.11 o 3.12
.venv\Scripts\python -m pip install -r requirements.txt
```
> En Linux/macOS: `python -m venv .venv`, `source .venv/bin/activate` y `pip install -r requirements.txt`.
> Los scripts npm del paso 5 apuntan a `server\.venv\Scripts\python.exe` (Windows).

### 4. Instalar dependencias del frontend
```bash
cd ../client
npm install
```

### 5. Montar la base del RAG (ChromaDB)
```bash
npm run rag:setup
```
> Copia `rag_labs_urp/chroma_db` → `server/data/chroma_db`. Si no lo haces, igual funciona:
> `inicializar_rag()` la copia sola en el arranque. Si algo falta (carpeta o `chromadb`),
> los reglamentos no se pueden consultar y la tool responde con un mensaje claro de error.
> La primera búsqueda descarga el modelo de embeddings (`all-MiniLM-L6-v2`, ~80 MB) a
> `~/.cache/chroma/onnx_models`; a partir de ahí todo es local y sin llamadas externas.

---

## ▶️ Ejecución del Proyecto

### Iniciar el servidor backend:
```bash
cd server
python -m uvicorn app.main:app --reload --port 3000
```
> La API iniciará en `http://localhost:3000`. La base de datos se inicializa automáticamente al arrancar si está vacía.
> En el arranque también se prepara el RAG: verás `[rag] ChromaDB activo: 365 chunks en 'reglamentos_labs'`
> (o `[rag] ChromaDB NO disponible (...) -> los reglamentos no podran consultarse` si la carpeta o `chromadb` no están).

### Iniciar el frontend:
En otra terminal:
```bash
cd client
npm run dev
```
> Abre tu navegador en `http://localhost:5173`.

### Scripts del `package.json` raíz:
```bash
npm run dev:server   # Inicia el backend FastAPI en puerto 3000
npm run dev:client   # Inicia el frontend Vite en puerto 5173
npm run seed         # Fuerza la reinicialización de la base de datos
npm run test:server  # Ejecuta la suite pytest
npm run rag:setup    # Copia la base vectorial ChromaDB a server/data/chroma_db
```

---

## 🧪 Pruebas

El proyecto incluye una suite de pruebas con **pytest** que cubre:

```bash
cd server
python -m pytest -v
```

| Test | Descripción |
|---|---|
| `test_disponibilidad_circuitos` | Calcula horas libres correctamente para un lunes |
| `test_buscar_reglamento_rag` | Encuentra Art. 17 con la cita exacta (vía ChromaDB) |
| `test_crear_y_duplicar_y_equipos_y_cancelar_reserva` | Flujo completo: crear → duplicado → equipos → cancelar |
| `test_telecomunicaciones_sin_reservas` | Rechaza reservas en labs sin horas libres |
| `test_fastapi_endpoints` | Verifica `/health`, `/api/laboratorios`, `/api/equipos`, `/api/reglamentos/documentos` |
| `tests/test_rag.py` (6) | Colección de 365 chunks, búsqueda sin palabras literales, filtro por laboratorio, `listar_documentos`, mensaje de error si Chroma cae y endpoints `/api/reglamentos/*` |
| `tests/test_metricas.py` (21) | Agregaciones, tools de métricas y tolerancia de `tool_kwargs` |

---

## 🤖 Tools del Agente IA

Las 13 herramientas están distribuidas en sus módulos de dominio y se pasan a Gemini vía `enable_automatic_function_calling=True`:

| Tool | Módulo | Descripción |
|---|---|---|
| `buscar_reglamento` | `reglamentos/` | Busca en ChromaDB con cita de artículo (si Chroma no conecta, devuelve un mensaje de error) |
| `listar_documentos` | `reglamentos/` | Lista documentos y laboratorios de la base |
| `consultar_disponibilidad` | `disponibilidad/` | Horas libres de un laboratorio en una fecha |
| `crear_reserva` | `reservas/` | Registra la reserva y envía correo de confirmación |
| `cancelar_reserva` | `reservas/` | Anula la reserva y envía correo de cancelación |
| `consultar_calendario` | `reservas/` | Lista reservas activas de un día con sus equipos |
| `consultar_equipos` | `reservas/` | Inventario y disponibilidad de equipos por horario |
| `reservar_equipo` | `reservas/` | Agrega equipos a una reserva existente |
| `cancelar_reserva_equipo` | `reservas/` | Quita equipos de una reserva |
| `consultar_datos_metrica` | `metricas/` | Datos crudos agregados (reservas, equipos, horas libres, correos) |
| `crear_metrica` | `metricas/` | **El agente compone la gráfica**: barras, línea, dona o KPI |
| `listar_metricas` | `metricas/` | Métricas creadas por el agente en la sesión |
| `eliminar_metrica` | `metricas/` | Borra una gráfica de la pestaña Métricas |

### 📊 Módulo de Métricas y Gráficos

Todo pasa por la pestaña **Métricas** del sidebar y sigue el flujo **datos → IA → mostrar**:

1. **datos:** el agente llama a `consultar_datos_metrica` y recibe conteos agregados (por laboratorio, día, hora, estado, estudiante, etc.).
2. **IA:** con esos números decide qué visualizar y llama a `crear_metrica`, definiendo título, tipo, etiquetas, valores, unidad y una conclusión.
3. **mostrar:** `POST /api/chat` devuelve `metricas: [...]`, el chat muestra el chip **«Ver en el módulo»** y el panel las pinta con gráficas en SVG puro + Tailwind (`client/src/components/charts/Grafico.tsx`).

**Características:**
- **No persisten:** viven en memoria del servidor, agrupadas por un `session_id` que el navegador genera al cargar la página (sin `session_id`, la API responde `400`). Al recargar o salir, el panel empieza de cero. **No hay tablas nuevas ni migraciones.**
- **El módulo nunca consulta SQLite:** solo recibe la especificación que construyó el agente.
- **Endpoints:** `GET /api/metricas?sessionId=`, `DELETE /api/metricas/{id}?sessionId=` y el campo `metricas` en `POST /api/chat`.
- **Tipos de gráfica:** `barras` (comparar categorías), `linea` (evolución), `dona` (proporción) y `kpi` (una cifra destacada), con tabla de datos accesible y animación respetando `prefers-reduced-motion`.
- **Tolerancia a errores de los tools:** `app/utils/tool_kwargs.py` repara nombres de parámetros inventados por el modelo y convierte cualquier excepción en un motivo que el agente pueda explicar, en vez de romper la conversación.

---

## 📜 Reglas de Dominio de la URP

- **Laboratorios reservables para horas libres:** *Circuitos y Dispositivos* y *Sistemas Digitales*.
- **Laboratorios de solo consulta:** *Telecomunicaciones*, *CIM* y *Metal Mecánica*.
- **Cancelaciones:** Solo puede cancelar el alumno titular usando su código universitario registrado.
- **Normativa aplicada:** Art. 17 (tolerancia de ingreso), Art. 20 (prohibición de alimentos/bebidas/fumar), Art. 28 (uso de horas libres y control de ambientes), Art. 31 (préstamo de equipos).

---

## 👥 Autores

- **Josué Córdova** - [GitHub](https://github.com/JosueCCCh)
- **Rogelio Minaya** - [GitHub](https://github.com/rogeliominaya21)
