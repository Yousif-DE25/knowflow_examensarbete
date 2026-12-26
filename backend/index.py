"""Vektorindex i LanceDB med synkning mot dokumentmappen.

En tabell per chunkingstrategi, "chunks_fixed" och "chunks_structure", för att strategierna
kan jämföras i utvärderingen. "sync_index" jämför filernas hash med det som redan finns:
nya filer läggs till, ändrade byts ut, borttagna raderas och oförändrade lämnas ifred.
"""

import hashlib
from pathlib import Path

import lancedb

from chunking import chunk_document
from embeddings import embed_passages, embed_query
from loaders import load_folder

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "lancedb"
DOCS_DIR = ROOT / "data" / "dokument"


def _table_name(strategy: str) -> str:
    return f"chunks_{strategy}"


def _quote(value: str) -> str:
    return value.replace("'", "''")

# LLM generated code
def _open_table(db, strategy: str):
    name = _table_name(strategy)
    try:
        return db.open_table(name)
    except Exception:
        return None

# LLM generated code
def sync_index(strategy: str, docs_dir: Path = DOCS_DIR, db_dir: Path = DB_DIR,
               embed_fn=embed_passages) -> dict[str, list[str]]:
    """Synkar indexet med dokumentmappen."""
    db = lancedb.connect(str(db_dir))
    table = _open_table(db, strategy)

    docs = load_folder(docs_dir)
    hashes = {name: hashlib.sha256(text.encode("utf-8")).hexdigest() for name, text in docs.items()}

    indexed: dict[str, str] = {}
    if table is not None:
        for row in table.to_arrow().select(["source", "file_hash"]).to_pylist():
            indexed[row["source"]] = row["file_hash"]

    report = {"added": [], "updated": [], "removed": [], "unchanged": []}
    for name in indexed:
        if name not in docs:
            table.delete(f"source = '{_quote(name)}'")
            report["removed"].append(name)

    for name, text in docs.items():
        if name in indexed and indexed[name] == hashes[name]:
            report["unchanged"].append(name)
            continue
        if name in indexed:
            table.delete(f"source = '{_quote(name)}'")
            report["updated"].append(name)
        else:
            report["added"].append(name)

        chunks = chunk_document(strategy, name, text)
        vectors = embed_fn([c.text for c in chunks])
        rows = [
            {"chunk_id": c.chunk_id, "source": c.source, "strategy": c.strategy,
             "text": c.text, "file_hash": hashes[name], "vector": v}
            for c, v in zip(chunks, vectors)
        ]
        if table is None:
            table = db.create_table(_table_name(strategy), data=rows)
        else:
            table.add(rows)
    return report


def search(strategy: str, query: str, k: int = 5, db_dir: Path = DB_DIR,
           embed_fn=embed_query) -> list[dict]:
    """Returnerar de "k" som är mest lika chunkarna."""
    # LLM generated code
    table = _open_table(lancedb.connect(str(db_dir)), strategy)
    if table is None:
        raise RuntimeError(f"Indexet för '{strategy}' saknas. Kör: uv run python backend/ingest.py")
    hits = table.search(embed_fn(query)).limit(k).to_list()
    return [{"chunk_id": h["chunk_id"], "source": h["source"], "text": h["text"],
             "distance": h["_distance"]} for h in hits]
