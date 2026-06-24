from dataclasses import dataclass
from transformers import AutoTokenizer

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

@dataclass
class Chunk:
    file_path: str
    title: str
    chunk_index: int
    chunk_text: str
    token_count: int

_tokenizer = None

def get_tokenizer():
    global _tokenizer
    if _tokenizer is None:
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    return _tokenizer

def chunk_document(file_path: str, title: str, content: str) -> list[Chunk]:
    tokenizer = get_tokenizer()
    tokens = content.split()
    chunks = []
    current_lines = []
    current_tokens = 0 
    chunk_index = 0 
    heading_context = ""

    lines = content.splitlines()

    for line in lines:
        if line.startswith("## ") or line.startswith("### "):
            heading_context = line.strip("#").strip()

        line_tokens = len(tokenizer.encode(line, add_special_tokens=False))
        if current_tokens + line_tokens > CHUNK_SIZE and current_lines:
            chunk_text = "\n".join(current_lines).strip()
            if heading_context:
                chunk_text = f"[{heading_context}]\n{chunk_text}"
            
            chunks.append(Chunk(
                file_path=file_path,
                title=title,
                chunk_index=chunk_index,
                chunk_text=chunk_text,
                token_count=current_tokens,
            ))
            chunk_index += 1


            overlap_lines = []
            overlap_tokens = 0
            for prev_line in reversed(current_lines):
                t = len(tokenizer.encode(prev_line, add_special_tokens=False))
                if overlap_tokens + t > CHUNK_OVERLAP:
                    break
                overlap_lines.insert(0, prev_line)
                overlap_tokens += t

            current_lines = overlap_lines
            current_tokens = overlap_tokens

        current_lines.append(line)
        current_tokens += line_tokens

    if current_lines:
        chunk_text = "\n".join(current_lines).strip()
        if heading_context:
            chunk_text = f"[{heading_context}]\n{chunk_text}"
        
        chunks.append(Chunk(
            file_path=file_path,
            title=title,
            chunk_index=chunk_index,
            chunk_text=chunk_text,
            token_count=current_tokens,
        ))
    return chunks