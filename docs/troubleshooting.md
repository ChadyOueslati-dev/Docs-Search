# Troubleshooting

This page covers the most common problems and how to fix them.

## Indexing produces no results

**Cause:** Your docs folder is empty or contains no supported file types.

**Fix:** Make sure the folder you are pointing at contains at least one .md or .txt file. Run:

```bash
nexus index ./docs --verbose
```

The --verbose flag prints each file as it is processed so you can see exactly what is being picked up.

## Search returns irrelevant results

**Cause:** The index is stale. Files were added or changed after the last index run.

**Fix:** Re-run the index command:

```bash
nexus index ./docs
```

Nexus checks the last_modified timestamp on each file and only re-indexes files that have changed.

## Server fails to start on port 8000

**Cause:** Another process is already using port 8000.

**Fix:** Change the port in nexus.config.json:

```json
{
  "server_port": 8080
}
```

Then restart the server with nexus serve.

## Embeddings are slow on first run

**Cause:** The embedding model is being downloaded for the first time. The all-MiniLM-L6-v2 model is about 80MB.

**Fix:** Wait for the download to complete. Subsequent runs use the cached model and are much faster. The model is stored in your home directory under .cache/huggingface.

## Permission error during pip install

**Cause:** You do not have write access to the system Python directory.

**Fix:** Add the --user flag:

```bash
pip install nexus-cli --user
```

Or use a virtual environment to avoid permission issues entirely.
