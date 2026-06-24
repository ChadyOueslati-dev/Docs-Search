# API Reference

Nexus exposes a REST API when running in server mode. All endpoints return JSON.

## Base URL

```
http://localhost:8000/api/v1
```

## Endpoints

### GET /search

Search indexed documents.

**Query parameters**

| Parameter | Type   | Required | Description                                      |
|-----------|--------|----------|--------------------------------------------------|
| q         | string | yes      | The search query                                 |
| mode      | string | no       | Search mode: keyword, semantic, or hybrid        |
| limit     | int    | no       | Maximum number of results to return. Default 10  |

**Example request**

```
GET /api/v1/search?q=installation+guide&mode=hybrid&limit=5
```

**Example response**

```json
{
  "query": "installation guide",
  "results": [
    {
      "file_path": "docs/installation.md",
      "title": "Installation Guide",
      "chunk": "Open PowerShell as Administrator and run pip install nexus-cli.",
      "score": 0.91
    }
  ],
  "total": 1,
  "mode": "hybrid"
}
```

### GET /documents

List all indexed documents.

**Example response**

```json
{
  "documents": [
    {
      "file_path": "docs/getting-started.md",
      "title": "Getting Started",
      "chunk_count": 4,
      "last_modified": 1747123200.0
    }
  ],
  "total": 6
}
```

### POST /index

Trigger a re-index of the docs directory.

**Example response**

```json
{
  "status": "ok",
  "documents_indexed": 6,
  "chunks_created": 38
}
```

### GET /health

Check if the server is running.

**Example response**

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```
