"""Läser in dokumenten och delar upp dem med båda strategierna.

Körs med:  uv run python backend/ingest.py .
Embeddings och LanceDB kommer i issue 4.
"""

from pathlib import Path

from chunking import STRATEGIES, Chunk, chunk_document
from loaders import load_folder

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "dokument"


def build_chunks(strategy: str, docs_dir: Path = DOCS_DIR) -> list[Chunk]:
    chunks = []
    for name, text in load_folder(docs_dir).items():
        chunks.extend(chunk_document(strategy, name, text))
    return chunks

# LLM generated code
if __name__ == "__main__":
    for strategy in STRATEGIES:
        chunks = build_chunks(strategy)
        lengths = [len(c.text) for c in chunks]
        print(f"{strategy}: {len(chunks)} chunks, "
              f"medel {sum(lengths) // len(lengths)} tecken, "
              f"min {min(lengths)}, max {max(lengths)}")