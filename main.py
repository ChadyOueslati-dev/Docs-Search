import sys
from rich.console import Console
from rich.progress import track
from indexer.crawler import crawl
from indexer.chunker import chunk_document
from indexer.storage import (init_db, upsert_document, delete_chunks,
                              insert_chunks, hybrid_search, get_stats)

console = Console()

def run_index(docs_dir: str):
    console.print(f"[bold]Indexing[/bold] {docs_dir}")
    init_db()
    docs = list(crawl(docs_dir))
    console.print(f"Found {len(docs)} files")
    total_chunks = 0
    for doc in track(docs, description="Chunking and embedding..."):
        chunks = chunk_document(doc.file_path, doc.title, doc.content)
        upsert_document(doc.file_path, doc.title, doc.last_modified)
        delete_chunks(doc.file_path)
        insert_chunks(chunks)
        total_chunks += len(chunks)
    stats = get_stats()
    console.print(f"[green]Done.[/green] {stats['documents']} docs, {stats['chunks']} chunks indexed.")

def run_search(query: str):
    results = hybrid_search(query)
    if not results:
        console.print("No results.")
        return
    for r in results:
        console.print(f"\n[bold]{r['title']}[/bold]  [dim]{r['file_path']}[/dim]")
        snippet = r['chunk_text'][:200].replace("\n", " ")
        console.print(f"  {snippet}...")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        console.print("Usage: python main.py index <path>  |  python main.py search <query>  |  python main.py watch <path>")
        sys.exit(1)

    command = sys.argv[1]
    if command == "index" and len(sys.argv) >= 3:
        run_index(sys.argv[2])
    elif command == "search" and len(sys.argv) >= 3:
        run_search(" ".join(sys.argv[2:]))
    elif command == "watch" and len(sys.argv) >= 3:
        from watcher import start_watcher
        start_watcher(sys.argv[2])
    else:
        console.print("Unknown command.")