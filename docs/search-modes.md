# Search Modes

Nexus supports three search modes. Each works differently and suits different types of queries.

## Keyword Search

Keyword search uses SQLite FTS5 to find documents containing the exact words in your query. It is fast and works well when you know the specific term you are looking for.

For example, searching for "pip install" will return any chunk that contains those exact words.

**Best for:** Looking up specific commands, error messages, or function names.

## Semantic Search

Semantic search converts your query into a vector using the all-MiniLM-L6-v2 embedding model, then finds chunks with the most similar vectors in ChromaDB. It understands meaning, not just exact words.

For example, searching for "how do I set up the tool" will match chunks about installation even if they never use the word "set up".

**Best for:** Natural language questions, finding related concepts, searching when you do not know the exact wording.

## Hybrid Search

Hybrid search runs both keyword and semantic search, then combines the scores to produce a single ranked list. This gives you the precision of keyword search and the flexibility of semantic search at the same time.

This is the default mode and works well for most queries.

**Best for:** General use. When in doubt, use hybrid.

## Changing the Default Mode

You can set the default search mode in nexus.config.json:

```json
{
  "default_search_mode": "hybrid"
}
```

You can also override it per query using the mode parameter in the API or the dropdown in the search UI.
