import os 
from pathlib import Path
from dataclasses import dataclass
from typing import Generator

@dataclass
class RawDocument:
    file_path: str
    title: str
    content: str
    last_modified: float

def extract_title(content: str, file_path: str) -> str:
    for line in content.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
        return Path(file_path).stem.replace("-", " ").replace("_", " ")
        
def crawl(docs_dir: str) -> Generator[RawDocument, None, None]:
    root = Path(docs_dir)
    if not root.exists():
        raise FileNotFoundError(f"Directory '{docs_dir}' does not exist.")

    extensions = {".md", ".txt", ".mdx"}

    for path in sorted(root.rglob("*")):
        if path.suffix.lower() not in extensions:
            continue
        if any(part.startswith(".") for part in path.parts):
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore").strip()
        except (PermissionError, OSError):
            continue

        yield RawDocument(
            file_path=str(path),
            title=extract_title(content, str(path)),
            content=content,
            last_modified=path.stat().st_mtime,
        )      

def crawl_single(file_path: str):
    path = Path(file_path)
    if not path.exists() or path.suffix.lower() not in {".md", ".txt", ".mdx"}:
        return None
    try:
        content = path.read_text(encoding="utf-8", errors="ignore").strip()
    except (PermissionError, OSError):
        return None
    if not content:
        return None
    return RawDocument(
        file_path=str(path),
        title=extract_title(content, str(path)),
        content=content,
        last_modified=path.stat().st_mtime,
    )