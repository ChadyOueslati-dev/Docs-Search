import os
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from indexer.storage import hybrid_search, get_stats, init_db
from cache import cache_get, cache_set
from watcher import start_watcher
import re

DOCS_DIR = os.environ.get("DOCS_DIR", "docs")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    threading.Thread(target=start_watcher, args=(DOCS_DIR,), daemon=True).start()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def index():
    return FileResponse("static/index.html")

@app.get("/search")
def search(q: str = ""):
    if not q.strip():
        return {"results": [], "query": q}
    cache_key = f"search:{q.strip().lower()}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached
    results = hybrid_search(q, k=5)
    for r in results:
        r["snippet"] = extract_snippet(r["chunk_text"], q)
    response = {"results": results, "query": q}
    cache_set(cache_key, response)
    return response

@app.get("/document")
def document(path: str):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {"path": path, "content": content}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")

@app.get("/status")
def status():
    return get_stats()

def extract_snippet(text: str, query: str, radius: int = 150) -> str:
    text_clean = text.replace("\n", " ")
    match = re.search(re.escape(query), text_clean, re.IGNORECASE)
    if match:
        start = max(0, match.start() - radius)
        end = min(len(text_clean), match.end() + radius)
        snippet = text_clean[start:end]
        if start > 0:
            snippet = "..." + snippet
        if end < len(text_clean):
            snippet = snippet + "..."
        return snippet
    return text_clean[:300] + "..."