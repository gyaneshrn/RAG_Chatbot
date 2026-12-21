# Enterprise Agentic RAG

An experimental, document-grounded assistant for technical knowledge. The
project combines a Streamlit chat UI, a FastAPI API, a LangGraph workflow, Gemini
embeddings, Zilliz Cloud vector search, and local FlashRank reranking.

The design distinguishes between conversational messages and questions that
need document retrieval. For technical questions, it retrieves relevant chunks
from the indexed knowledge base before answering. Conversation state is held
in LangGraph's in-memory `MemorySaver`, keyed by the UI's `thread_id`.

> **Current status:** document ingestion and indexing, the API health route,
> and the `/graph` visualization are implemented. The chat response path is
> currently incomplete: `app.agents.nodes.responder` imports
> `app.gateway`, but that module has not been implemented. Consequently,
> `/query` returns HTTP 503 when it reaches the responder. The NeMo Guardrails
> integration is also not active; its import and call sites are commented out.

## High-level architecture

```mermaid
flowchart LR
    subgraph Ingestion
        Files["Local documents\nPDF · HTML · TXT · DOCX · PPTX"]
        Parse["Format-specific\nparsers"]
        Chunk["Paragraph-aware chunking\nmax 1,500 characters"]
        JSON["Local processed_data/\nchunk JSON"]
        Embed["Embeddings\nGemini 3072-dim\nor local fallback 768-dim"]
        Files --> Parse --> Chunk --> JSON
        Chunk --> Embed
    end

    subgraph Knowledge["Knowledge store"]
        Zilliz[("Zilliz Cloud\nCOSINE vector search")]
        Embed -->|upsert chunks and metadata| Zilliz
    end

    subgraph Query["Query path"]
        UI["Streamlit chat UI"] --> API["FastAPI\nPOST /query"]
        API --> Planner["LangGraph planner\nGroq"]
        Planner -->|conversational| Respond["Responder\nPortkey integration"]
        Planner -->|technical question| QueryEmbed["Embed query"]
        QueryEmbed --> Search["Zilliz top 15"]
        Zilliz --> Search
        Search --> Rank["FlashRank rerank\nkeep top 5"]
        Rank --> Respond
        Respond --> Answer["Answer + sources"]
        Answer --> UI
        Memory[("MemorySaver\nin-process conversation state")]
        Planner -. conversation state .-> Memory
        Memory -. prior turns .-> Planner
    end

    Respond -. "currently blocked:\napp.gateway is missing" .-> Blocked["/query returns 503"]
    API -. traces .-> Logfire["Logfire"]
```

The graph shows the intended end-to-end response flow. In the current checkout,
the responder cannot complete until `app.gateway` is implemented. The ingestion
pipeline and API/graph routes are separate from that missing response
integration.

## Components

### Ingestion

`app.ingestion.processor` scans a directory and selects a parser based on file
type:

- PDF: `pypdf` with `pdfplumber` fallback
- HTML: BeautifulSoup-based parser
- TXT: plain-text parser
- DOCX/PPTX: Office document parser

Extracted text is split on paragraph boundaries and oversized paragraphs are
wrapped so chunks stay within 1,500 characters. The chunks and source metadata
are saved locally under `processed_data/`, then embedded and upserted into
Zilliz.

Gemini `gemini-embedding-2-preview` is preferred. If its probe fails, the
embedding service falls back to local `all-mpnet-base-v2`. Those models produce
3072- and 768-dimensional vectors respectively. The Zilliz collection is
created using the active model's dimension; use a consistent embedding model
for ingestion and query. If changing models, recreate the collection and
re-ingest the documents.

### Query workflow

1. The Streamlit UI sends the query and a conversation `thread_id` to FastAPI.
2. The LangGraph planner uses the configured Groq model to classify the input
   as conversational or technical.
3. Conversational input skips retrieval. Technical input is embedded and
   searched against Zilliz for up to 15 candidates.
4. FlashRank locally reranks the candidates and selects up to five chunks.
5. The responder is intended to synthesize an answer from the conversation
   history and retrieved context using Portkey. This final step is currently
   blocked because `app.gateway` does not exist.

`MemorySaver` stores conversation state only in the running process; it is not
persistent across server restarts.

### Observability

The API and ingestion pipeline configure Pydantic Logfire with distinct service
names. A `LOGFIRE_TOKEN` enables sending telemetry to the configured Logfire
project. Do not put credentials in documentation or commit them to Git.

## Requirements and local setup

- Python 3.11–3.13
- Zilliz Cloud credentials for ingestion and technical retrieval
- A Groq API key for the planner
- A Gemini API key for preferred embeddings; without a usable Gemini key, the
  application attempts the local `all-mpnet-base-v2` fallback
- Optional Logfire token for hosted traces

Create and activate a virtual environment, then install the dependencies from
the repository's full requirements file:

```bash
uv venv --python 3.11
source .venv/bin/activate
uv pip install -r requirement.txt
```

Create a local `.env` file in the project root and set the values you need:

```env
GROQ_API_KEY=<your-groq-api-key>
GROQ_MODEL=openai/gpt-oss-20b

GEMINI_API_KEY=<your-gemini-api-key>

ZILLIZ_URI=https://<your-zilliz-cluster-endpoint>
ZILLIZ_TOKEN=<your-zilliz-api-token>
ZILLIZ_COLLECTION=enterprise_rag

LOGFIRE_TOKEN=<your-logfire-token>
BACKEND_URL=http://localhost:8000
```

`GROQ_MODEL` is optional; the application defaults to
`openai/gpt-oss-20b`. `BACKEND_URL` is used by `ui/app.py` and defaults to
`http://localhost:8000`. Keep `.env`, `DATA/`, and `processed_data/` local;
they are excluded by `.gitignore`.

> The responder currently expects `PORTKEY_API_KEY`, but adding that key alone
> does not enable responses: the required `app.gateway` module and its client
> setup still need to be implemented.

## Run the project

Run the API from the repository root:

```bash
uvicorn app.main:app --reload --port 8000
```

In another activated terminal, run the Streamlit chat UI:

```bash
streamlit run ui/app.py
```

The API exposes:

| Route | Current behavior |
| --- | --- |
| `GET /` | API health message |
| `GET /graph` | LangGraph workflow rendered as a PNG |
| `POST /query` | Accepts `{"q": "...", "thread_id": "..."}`; currently returns 503 when it reaches the missing gateway integration |

You can open `http://localhost:8000/docs` for the FastAPI/OpenAPI interface.

## Ingest documents

Place supported documents under `DATA/`, organized in folders if you want to
assign source types such as `true` or `noisy`. Ingest all subdirectories:

```bash
python -m app.ingestion.processor DATA
```

Ingest one directory and explicitly set its source type:

```bash
python -m app.ingestion.processor DATA/true_data true
```

The processor creates the configured Zilliz collection if it does not exist.
To **drop and recreate** the collection before ingestion:

```bash
python -m app.ingestion.processor DATA --wipe
```

`--wipe` deletes the collection's existing vectors. The local parsed chunk
metadata is written to `processed_data/<source_type>/`.

## Repository map

| Path | Purpose |
| --- | --- |
| `app/main.py` | FastAPI app, health, graph, and query routes |
| `app/agents/graph.py` | LangGraph nodes, routing, and in-memory checkpointing |
| `app/agents/nodes/` | Planner, retriever, and responder nodes |
| `app/ingestion/` | Parsers, chunking, and ingestion command |
| `app/services/retrieval/` | Embedding, Zilliz search adapter, and reranking |
| `app/db/zilliz.py` | Zilliz Cloud client and collection operations |
| `ui/app.py` | Streamlit chat interface |
| `DATA/` | Local source documents; ignored by Git |
| `processed_data/` | Local processed chunk JSON; ignored by Git |
| `requirement.txt` | Full dependency list used by the setup commands |

## Known gaps

- `app.gateway` is missing, so the responder cannot call Portkey and `/query`
  currently returns HTTP 503.
- NeMo Guardrails hooks are commented out, and there is no active
  `app.guardrails` module.
- `MemorySaver` is process-local and loses conversation history when the API
  process restarts.
- The reference architecture mentions evaluation tooling, but no evaluation
  workflow is documented as part of this repository's current runnable flow.
