import os
import sys

import chromadb
import fitz

CHUNK_SIZE = 500
CHUNK_OVERLAP = 80
DOCS_DIR = "./docs"
DB_PATH = "./chroma_db"


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_pdf(path: str) -> str:
    doc = fitz.open(path)
    pages = [page.get_text() for page in doc]
    text = "\n".join(pages)
    return text


def extract_text(path: str) -> str:
    if path.endswith(".pdf"):
        return read_pdf(path)
    elif path.endswith(".txt"):
        return read_text(path)
    else:
        raise ValueError(f"Unsupported file type: {path}")


def chunk_text(
    text: str, path: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP
) -> list[dict]:
    """
    chunks:
        {
            "chunk_id": "unique_chunk_id",
            "text": "chunk_text",
            "metadata": {
                "source": "source_file_path",
                "chunk_index": chunk_index,
                }
        }
    """
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = {
            "chunk_id": f"{path}::chunk_{start}_{end}",
            "text": text[start:end],
            "metadata": {
                "source": f"{path}",
                "chunk_index": len(chunks),
            },
        }
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def ingest_file(path: str) -> list[dict]:
    text = extract_text(path)
    chunks = chunk_text(text, path)
    return chunks


def ingest_files(paths: list[str]) -> list[dict]:
    all_chunks = []
    for path in paths:
        print(f"Ingesting file: {path}")
        chunks = ingest_file(path)
        all_chunks.extend(chunks)
        print(f"Extracted {len(chunks)} chunks from {path}.")
    return all_chunks


def create_collection(chunks: list[dict], collection_name: str, batch_size: int = 1000):
    client = chromadb.PersistentClient(path=DB_PATH)
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    collection = client.create_collection(name=collection_name)
    print(f"Creating collection and adding {len(chunks)} chunks...")
    total_chunks = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        collection.add(
            ids=[chunk["chunk_id"] for chunk in batch],
            documents=[chunk["text"] for chunk in batch],
            metadatas=[chunk["metadata"] for chunk in batch],
        )
        total_chunks += len(batch)
        if total_chunks % 100 == 0 or total_chunks == len(chunks):
            print(f"Added {total_chunks} chunks...")
    print(f"Added {total_chunks} chunks to collection '{collection_name}'.")


if __name__ == "__main__":
    docs_dir = sys.argv[1] if len(sys.argv) > 1 else DOCS_DIR
    # Get all file paths in the docs directory
    file_paths = [
        os.path.join(docs_dir, filename)
        for filename in os.listdir(docs_dir)
        if filename.endswith((".pdf", ".txt"))
    ]
    print(f"Found {len(file_paths)} files to ingest.")
    # Ingest files and create collection
    chunks = ingest_files(file_paths)
    create_collection(chunks, collection_name="my_collection")
