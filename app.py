import chromadb
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

DB_PATH = "./chroma_db/"

app = FastAPI()
client = chromadb.PersistentClient(path=DB_PATH)
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

collection = client.get_collection("my_collection")
app.mount("/static", StaticFiles(directory=SRC_DIR), name="static")


@app.get("/search")
def search(q: str = Query(..., min_length=1), n: int = Query(5, ge=1, le=20)):
    if collection is None:
        return JSONResponse(
            {"error": "No collection found. Run ingest.py first."}, status_code=500
        )
    results = collection.query(query_texts=[q], n_results=n)

    hits = []
    for doc, meta, dist in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        score = round(max(0, 1 - dist / 2) * 100, 1)
        hits.append(
            {
                "text": doc,
                "source": meta.get("source", "unknown"),
                "chunk": meta.get("chunk_index"),
                "score": score,
            }
        )
    return {"query": q, "results": hits}


@app.get("/status")
def status():
    count = collection.count() if collection else 0
    return {"indexed_chunks": count, "ready": collection is not None}

@app.get("/")
def root():
    return FileResponse(SRC_DIR / "index.html")
