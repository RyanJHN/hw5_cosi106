"""PDF / DOCX / MD -> plain text."""
import logging
from pathlib import Path
from pypdf import PdfReader
import docx

# pypdf emits noisy warnings ("Ignoring wrong pointing object ...") for PDFs
# with malformed xref tables. Extraction still works; silence them.
logging.getLogger("pypdf").setLevel(logging.ERROR)


def extract(path: Path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        d = docx.Document(str(path))
        return "\n".join(p.text for p in d.paragraphs)
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    raise ValueError(f"unsupported file type: {suffix}")
