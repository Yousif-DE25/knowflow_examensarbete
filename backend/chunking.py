"""Två chunkingstrategier som jämförs i utvärderingen.

1. fixed: fast teckenlängd med överlapp, men ignorerar dokumentets struktur.
2. structure: delar vid rubriker och för att varje chunk är ett avsnitt.
"""

from dataclasses import dataclass


@dataclass
class Chunk:
    chunk_id: str
    source: str
    strategy: str
    text: str


def _clean(text: str) -> str:
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())

# LLM generated code
def chunk_fixed(source: str, text: str, size: int = 400, overlap: int = 80) -> list[Chunk]:
    text = _clean(text).replace("# ", "")
    step = size - overlap
    chunks = []
    for i, start in enumerate(range(0, len(text), step)):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append(Chunk(f"{source}::fixed::{i}", source, "fixed", piece))
        if start + size >= len(text):
            break
    return chunks

def is_heading(line: str) -> bool:
    """Rubrik: börjar med '#', eller är en kort rad utan punkt på slutet."""
    return line.startswith("#") or (len(line) < 40 and not line.endswith((".", ":", "?")))

# LLM generated code
def chunk_structure(source: str, text: str, max_chars: int = 800) -> list[Chunk]:
    sections: list[list[str]] = []
    for line in _clean(text).splitlines():
        line = line.lstrip("# ").strip()
        if is_heading(line) or not sections:
            sections.append([line])
        else:
            sections[-1].append(line)

    chunks = []
    for n, section in enumerate(sections):
        heading, body = section[0], section[1:]
        if not body:
            # Enbart rubrik, som dokumenttitel
            if n + 1 < len(sections):
                sections[n + 1][0] = f"{heading} - {sections[n + 1][0]}"
            continue
        current = heading
        for line in body:
            if len(current) + len(line) + 1 > max_chars and current != heading:
                chunks.append(current)
                current = heading
            current += "\n" + line
        chunks.append(current)

    return [Chunk(f"{source}::structure::{i}", source, "structure", c) for i, c in enumerate(chunks)]


STRATEGIES = {"fixed": chunk_fixed, "structure": chunk_structure}

def chunk_document(strategy: str, source: str, text: str) -> list[Chunk]:
    return STRATEGIES[strategy](source, text)