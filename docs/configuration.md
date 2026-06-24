# Configuration

Nexus uses a configuration file called nexus.config.json in your project root. If the file does not exist, Nexus creates it automatically on first run with default values.

## Default Configuration

```json
{
  "docs_dir": "./docs",
  "chunk_size": 500,
  "chunk_overlap": 50,
  "embedding_model": "all-MiniLM-L6-v2",
  "server_port": 8000,
  "exclude_hidden": true,
  "supported_extensions": [".md", ".txt", ".mdx"]
}
```

## Options

**docs_dir**
The folder Nexus crawls for documents. Can be a relative or absolute path.

**chunk_size**
Maximum number of tokens per chunk. The default is 500. Lowering this increases search precision but slows indexing.

**chunk_overlap**
Number of tokens shared between consecutive chunks. Keeps context intact at boundaries. Default is 50.

**embedding_model**
The sentence-transformers model used to generate embeddings. Changing this requires re-indexing all documents.

**server_port**
The port the search server listens on. Change this if 8000 is already in use on your machine.

**exclude_hidden**
When true, Nexus skips any file or folder starting with a dot. This includes .git, .venv, and .DS_Store.

## Applying Changes

After editing nexus.config.json, re-run the index command for changes to take effect:

```bash
nexus index ./docs --force
```

The --force flag clears the existing index before rebuilding.
