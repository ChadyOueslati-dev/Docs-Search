import os
import time
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver
from watchdog.events import FileSystemEventHandler
from indexer.crawler import crawl_single
from indexer.chunker import chunk_document
from indexer.storage import (upsert_document, delete_chunks,
                              insert_chunks, delete_document, init_db)
from rich.console import Console

console = Console()
WATCHED_EXTENSIONS = {".md", ".txt", ".mdx"}

class DocsHandler(FileSystemEventHandler):

    def on_modified(self, event):
        if event.is_directory:
            return
        if any(event.src_path.endswith(ext) for ext in WATCHED_EXTENSIONS):
            console.print(f"[yellow]Modified:[/yellow] {event.src_path}")
            reindex_file(event.src_path)

    def on_created(self, event):
        if event.is_directory:
            return
        if any(event.src_path.endswith(ext) for ext in WATCHED_EXTENSIONS):
            console.print(f"[green]Created:[/green] {event.src_path}")
            reindex_file(event.src_path)

    def on_deleted(self, event):
        if event.is_directory:
            return
        if any(event.src_path.endswith(ext) for ext in WATCHED_EXTENSIONS):
            console.print(f"[red]Deleted:[/red] {event.src_path}")
            delete_document(event.src_path)

def reindex_file(file_path: str):
    try:
        doc = crawl_single(file_path)
        if doc is None:
            return
        chunks = chunk_document(doc.file_path, doc.title, doc.content)
        upsert_document(doc.file_path, doc.title, doc.last_modified)
        delete_chunks(doc.file_path)
        insert_chunks(chunks)
        console.print(f"[green]Re-indexed:[/green] {file_path} ({len(chunks)} chunks)")
    except Exception as e:
        console.print(f"[red]Error re-indexing {file_path}:[/red] {e}")

def start_watcher(docs_dir: str):
    init_db()
    use_polling = os.environ.get("WATCH_POLLING", "").lower() in ("1", "true", "yes")
    observer = PollingObserver() if use_polling else Observer()
    observer.schedule(DocsHandler(), path=docs_dir, recursive=True)
    observer.start()
    console.print(f"[bold]Watching[/bold] {docs_dir} for changes...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()