"""Embeddings. Två alternativ som väljs med EMBEDDING_BACKEND i .env:

  nvidia "standard": NVIDIA API, kräver NVIDIA_API_KEY. Modell via EMBEDDING_MODEL.
  local: körs på den egna datorn med fastembed, ingen nyckel behövs. 
  Första körningen laddar ner modellen.
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()

BACKEND = os.getenv("EMBEDDING_BACKEND", "nvidia")
URL = "https://integrate.api.nvidia.com/v1/embeddings"
MODEL = os.getenv("EMBEDDING_MODEL", "nvidia/nemotron-3.5-embed-1b")
# LLM generated code
LOCAL_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
BATCH = 32

_local_model = None

# LLM generated code
def _embed_local(texts: list[str]) -> list[list[float]]:
    global _local_model
    if _local_model is None:
        from fastembed import TextEmbedding
        _local_model = TextEmbedding(LOCAL_MODEL)
    return [v.tolist() for v in _local_model.embed(texts)]


def _embed_nvidia(texts: list[str], input_type: str) -> list[list[float]]:
    key = os.getenv("NVIDIA_API_KEY")
    if not key:
        raise RuntimeError("NVIDIA_API_KEY saknas. Lägg den i .env i projektets rot.")
    vectors = []
    # LLM generated code
    for i in range(0, len(texts), BATCH):
        batch = texts[i:i + BATCH]
        payload = {"model": MODEL, "input": batch, "input_type": input_type,
                   "encoding_format": "float", "truncate": "END"}
        if "3.5" in MODEL:
            payload["modality"] = ["text"] * len(batch)
        resp = requests.post(URL, headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=60)
        if not resp.ok:
            raise RuntimeError(f"NVIDIA API svarade {resp.status_code}: {resp.text}")
        data = sorted(resp.json()["data"], key=lambda d: d["index"])
        vectors.extend(d["embedding"] for d in data)
    return vectors


def _embed(texts: list[str], input_type: str) -> list[list[float]]:
    if BACKEND == "local":
        return _embed_local(texts)
    return _embed_nvidia(texts, input_type)


def embed_passages(texts: list[str]) -> list[list[float]]:
    """För dokumentbitar som ska sparas."""
    return _embed(texts, "passage")


def embed_query(text: str) -> list[float]:
    """För användarens fråga."""
    return _embed([text], "query")[0]