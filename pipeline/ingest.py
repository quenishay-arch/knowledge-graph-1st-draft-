from pathlib import Path

import fitz


def ingest_document(pdf_path: str | Path) -> str:
    """Load a PDF and return plain text."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    doc = fitz.open(path)
    pages = [page.get_text("text") for page in doc]
    return "\n".join(pages)
