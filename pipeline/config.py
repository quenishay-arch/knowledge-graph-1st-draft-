import os
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PDF_DIR = PROJECT_ROOT / "data" / "raw_pdfs"
OUTPUT_DIR = PROJECT_ROOT / "data" / "outputs"
BY_GRADE_DIR = OUTPUT_DIR / "by_grade"

GRADES = ["P1", "P2", "P3", "P4", "P5", "P6"]

KNOWLEDGE_GRAPH_JSON = OUTPUT_DIR / "knowledge_graph.json"
KNOWLEDGE_GRAPH_XLSX = OUTPUT_DIR / "knowledge_graph.xlsx"

DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "DeepSeek-V4-Flash")


def grade_from_path(pdf_path: Path) -> str:
    """Infer grade label from filename (e.g. p3b.pdf -> P3)."""
    match = re.match(r"p(\d+)", pdf_path.stem.lower())
    if match:
        return f"P{match.group(1)}"
    return pdf_path.stem.upper()


def discover_pdfs() -> list[tuple[str, Path]]:
    """Return (grade, path) for each PDF in raw_pdfs, sorted by grade."""
    if not RAW_PDF_DIR.exists():
        return []

    found: dict[str, Path] = {}
    for path in sorted(RAW_PDF_DIR.glob("*.pdf")):
        grade = grade_from_path(path)
        if grade not in found:
            found[grade] = path

    return [(grade, found[grade]) for grade in GRADES if grade in found]
