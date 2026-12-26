"""Läser in dokumenten, delar upp dem med båda strategierna och uppdaterar indexet.

Körs med: uv run python backend/ingest.py
Flaggan --stats visar bara chunkstatistik utan att anropa embedding-API:t.
"""

import sys
from pathlib import Path

from chunking import STRATEGIES, Chunk, chunk_document
from index import sync_index
from loaders import load_folder

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "dokument"


def build_chunks(strategy: str, docs_dir: Path = DOCS_DIR) -> list[Chunk]:
    chunks = []
    for name, text in load_folder(docs_dir).items():
        chunks.extend(chunk_document(strategy, name, text))
    return chunks

# LLM generated code
def print_stats() -> None:
    for strategy in STRATEGIES:
        chunks = build_chunks(strategy)
        lengths = [len(c.text) for c in chunks]
        print(f"{strategy}: {len(chunks)} chunks, medel {sum(lengths) // len(lengths)} tecken, "
              f"min {min(lengths)}, max {max(lengths)}")

# LLM generated code
if __name__ == "__main__":
    if "--stats" in sys.argv:
        print_stats()
    else:
        for strategy in STRATEGIES:
            report = sync_index(strategy)
            print(strategy, {k: len(v) for k, v in report.items()})