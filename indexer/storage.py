import sqlite3
from pathlib import Path
from chromadb import PersistentClient
from chromadb.utils import embedding_functions

DB_PATH = "data/index.db"
CHROMA_PATH = "data/chroma_db"
COLLECTION_NAME = "docs_chunks"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_chroma_client = None
_collection = None

def get_chroma_collection():
    global _chroma_client, _collection
    if _collection is None:
        Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)
        _chroma_client = PersistentClient(path=CHROMA_PATH)
        ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=MODEL_NAME
        )
        _collection = _chroma_client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
            metadata={"hnsw:space": "cosine"}
        )
    return _collection

def get_connection() -> sqlite3.Connection:
    Path("data").mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path     TEXT UNIQUE NOT NULL,
            title         TEXT NOT NULL,
            last_modified REAL NOT NULL
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            file_path UNINDEXED,
            title,
            chunk_index UNINDEXED,
            chunk_text,
            token_count UNINDEXED,
            content='',
            tokenize='porter unicode61'
        );
    """)
    conn.commit()
    conn.close()

def upsert_document(file_path: str, title: str, last_modified: float):
    conn = get_connection()
    conn.execute("""
        INSERT INTO documents (file_path, title, last_modified)
        VALUES (?, ?, ?)
        ON CONFLICT(file_path) DO UPDATE SET
            title = excluded.title,
            last_modified = excluded.last_modified
    """, (file_path, title, last_modified))
    conn.commit()
    conn.close()

def delete_chunks(file_path: str):
    conn = get_connection()
    conn.execute("DELETE FROM chunks_fts WHERE file_path = ?", (file_path,))
    conn.commit()
    conn.close()
    # remove from chroma
    collection = get_chroma_collection()
    existing = collection.get(where={"file_path": file_path})
    if existing and existing["ids"]:
        collection.delete(ids=existing["ids"])

def delete_document(file_path: str):
    conn = get_connection()
    conn.execute("DELETE FROM documents WHERE file_path = ?", (file_path,))
    conn.commit()
    conn.close()
    delete_chunks(file_path)

def insert_chunks(chunks: list):
    conn = get_connection()
    conn.executemany("""
        INSERT INTO chunks_fts (file_path, title, chunk_index, chunk_text, token_count)
        VALUES (?, ?, ?, ?, ?)
    """, [(c.file_path, c.title, c.chunk_index, c.chunk_text, c.token_count)
          for c in chunks])
    conn.commit()
    conn.close()

    # insert into chroma
    collection = get_chroma_collection()
    ids = [f"{c.file_path}::chunk::{c.chunk_index}" for c in chunks]
    documents = [c.chunk_text for c in chunks]
    metadatas = [{"file_path": c.file_path, "title": c.title,
                  "chunk_index": c.chunk_index} for c in chunks]
    collection.add(ids=ids, documents=documents, metadatas=metadatas)

def keyword_search(query: str, limit: int = 10) -> list[dict]:
    conn = get_connection()
    words = query.strip().split()
    fts_query = f'"{query}"' if len(words) > 1 else query.strip()
    try:
        rows = conn.execute("""
            SELECT file_path, title, chunk_index, chunk_text,
                   bm25(chunks_fts) AS score
            FROM chunks_fts
            WHERE chunks_fts MATCH ?
            ORDER BY score
            LIMIT ?
        """, (fts_query, limit)).fetchall()
    except Exception:
        rows = []
    conn.close()
    return [dict(r) for r in rows]

def semantic_search(query: str, limit: int = 10) -> list[dict]:
    collection = get_chroma_collection()
    results = collection.query(query_texts=[query], n_results=min(limit, collection.count()))
    output = []
    if not results or not results["ids"]:
        return output
    for i, doc_id in enumerate(results["ids"][0]):
        meta = results["metadatas"][0][i]
        output.append({
            "file_path": meta["file_path"],
            "title": meta["title"],
            "chunk_index": meta["chunk_index"],
            "chunk_text": results["documents"][0][i],
            "score": results["distances"][0][i]
        })
    return output

def hybrid_search(query: str, k: int = 5) -> list[dict]:
    bm25_results = keyword_search(query, limit=10)
    semantic_results = semantic_search(query, limit=10)

    # reciprocal rank fusion
    rrf_scores = {}
    all_chunks = {}

    for rank, r in enumerate(bm25_results):
        key = f"{r['file_path']}::chunk::{r['chunk_index']}"
        rrf_scores[key] = rrf_scores.get(key, 0) + 1 / (rank + 60)
        all_chunks[key] = r

    for rank, r in enumerate(semantic_results):
        key = f"{r['file_path']}::chunk::{r['chunk_index']}"
        rrf_scores[key] = rrf_scores.get(key, 0) + 1 / (rank + 60)
        if key not in all_chunks:
            all_chunks[key] = r

    ranked = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:k]
    return [all_chunks[key] for key, _ in ranked]

def get_stats() -> dict:
    conn = get_connection()
    doc_count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    chunk_count = conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0]
    conn.close()
    return {"documents": doc_count, "chunks": chunk_count}