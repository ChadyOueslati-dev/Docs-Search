# Docs Search

A hybrid (BM25 + semantic) search engine for local markdown/text documentation, with a FastAPI web UI and Redis-backed result caching.

## Features

- **Hybrid search** — combines SQLite FTS5 (BM25 keyword search) with Chroma + `sentence-transformers` (semantic search) via reciprocal rank fusion.
- **Live re-indexing** — a filesystem watcher runs as a background thread inside the app process and re-indexes changed docs automatically.
- **Redis caching** — repeated search queries are served from Redis instead of re-running BM25/embedding search.
- **Dockerized** — `app` + `redis` services via Docker Compose.

## Running with Docker

```bash
docker compose up -d --build
```

This starts:
- `redis` — the search result cache
- `app` — the FastAPI server (with its background watcher thread), available at http://localhost:8000

The `./data` (search index) and `./docs` (source documents) directories are bind-mounted into the `app` container so they persist and stay editable without rebuilding the image. Drop a new `.md`/`.txt`/`.mdx` file into `docs/` and the watcher picks it up automatically — no manual re-index needed.

`WATCH_POLLING=1` is set for the container because native filesystem events (`inotify`) don't reliably propagate across Docker Desktop's Windows bind mounts; the watcher falls back to periodic polling instead.

Note: cached `/search` results in Redis (1-hour TTL) aren't invalidated when the watcher re-indexes a doc, so a query touching a just-changed file can return a stale cached result until that key expires.

Chroma's embedded `PersistentClient` does not support being opened by more than one process at a time against the same directory — that's why the watcher runs as a thread inside the `app` process rather than as a separate container/process.

Useful commands:

```bash
docker compose restart app       # restart just the app (cache stays warm)
docker compose up -d --build app # rebuild after a code change, then restart
docker compose logs -f app       # tail app logs
```

## Running locally

Dependencies are managed with [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Index a docs folder, then start the server:

```bash
uv run python main.py index ./docs
uv run uvicorn app:app --reload
```

The server starts its own background watcher on the `docs/` folder (override with the `DOCS_DIR` environment variable) — no need to run `main.py watch` separately while the server is up. Running both at once would point two separate processes at the same Chroma directory, which Chroma doesn't support concurrently.

Other CLI commands:

```bash
uv run python main.py search "your query"   # search from the command line
uv run python main.py watch ./docs          # standalone watcher, for use without the server running
uv run python eval.py                       # run precision/recall eval against the gold-standard query set
```

By default Redis is expected at `redis://localhost:6379/0`; override with the `REDIS_URL` environment variable.

## API

| Endpoint | Description |
|---|---|
| `GET /` | Search UI |
| `GET /search?q=...` | Hybrid search, returns top results with snippets (cached in Redis) |
| `GET /document?path=...` | Fetch the full contents of an indexed document |
| `GET /status` | Document/chunk counts in the index |

## Project structure

```
app.py              FastAPI app, HTTP endpoints, and watcher startup thread
main.py              CLI entrypoint (index / search / watch)
watcher.py           Filesystem watcher for live re-indexing (used by app.py and the standalone CLI)
cache.py             Redis caching helpers
eval.py              Precision/recall evaluation against a gold-standard query set
indexer/
  crawler.py         Walks a docs directory, reads files
  chunker.py         Splits documents into token-bounded chunks
  storage.py         SQLite FTS5 + Chroma storage and hybrid search
static/              Web UI
data/                SQLite index + Chroma vector store (persisted)
docs/                Example documentation corpus
```
