# Local Document Search (FastAPI + ChromaDB)

Small local document-search app:

- Ingest `.pdf` and `.txt` files into ChromaDB
- Query chunks with semantic search
- View results in a simple browser UI

## Requirements

- Python 3.10+
- `pip`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Add demo documents

Put source files in `./docs`:

- `*.pdf`
- `*.txt`

## Ingest documents

```bash
python ingest.py
```

or specify a custom path:

```bash
python ingest.py <path_to_docs>
```

This creates/replaces Chroma collection `my_collection` in `./chroma_db`.

## Run the API + UI

```bash
uvicorn app:app --reload
```

Open:

- UI: http://127.0.0.1:8000/

## Example search queries

- `How do transactions and COMMIT/ROLLBACK work?`
- `What is the difference between LEFT JOIN and INNER JOIN?`
- `How do I use EXPLAIN ANALYZE?`
- `What is VACUUM used for?`

## Project layout

```text
.
├── app.py           # FastAPI app + search/status routes
├── ingest.py        # extraction, chunking, and Chroma ingestion
├── docs/            # source documents to ingest
├── chroma_db/       # persistent vector store
└── src/
    ├── index.html   # UI
    ├── index.js     # frontend search logic
    └── styles.css   # UI styles
```
