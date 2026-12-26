"""Läser in dokument till ren text, en rad per stycke.

Rubriker markeras med '#' i början av raden för Markdown och Word.
För PDF finns ingen rubrikinformation, där hittar chunking.py rubriker med en enkel regel.
"""

from pathlib import Path

from docx import Document
from pypdf import PdfReader

SUPPORTED = {".md", ".docx", ".pdf"}


def load_markdown(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_docx(path: Path) -> str:
    lines = []
    for p in Document(path).paragraphs:
        text = p.text.strip()
        if not text:
            continue
        # Rubrikstilar i Word heter till exempel: Title, Heading 1, osv.
        if p.style.name == "Title" or p.style.name.startswith("Heading"):
            text = "# " + text
        lines.append(text)
    return "\n".join(lines)

# LLM generated code
def load_pdf(path: Path) -> str:
    reader = PdfReader(path)
    raw = "\n".join(page.extract_text() or "" for page in reader.pages)
    # PDF bryter rader mitt i meningar. Slå ihop så att varje stycke blir en rad.
    lines: list[str] = []
    for line in (l.strip() for l in raw.splitlines() if l.strip()):
        prev = lines[-1] if lines else ""
        if len(prev) >= 60 and not prev.endswith((".", "?", "!", ":")):
            lines[-1] = prev + " " + line
        else:
            lines.append(line)
    return "\n".join(lines)

# LLM generated code
def load_document(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".md":
        return load_markdown(path)
    if suffix == ".docx":
        return load_docx(path)
    if suffix == ".pdf":
        return load_pdf(path)
    raise ValueError(f"Filtypen stöds inte: {path.name}")


def load_folder(folder: Path) -> dict[str, str]:
    """Returnerar 'filnamn: text' för alla filer som stöds."""
    docs = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in SUPPORTED:
            docs[path.name] = load_document(path)
    return docs