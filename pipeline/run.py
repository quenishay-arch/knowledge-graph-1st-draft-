"""
Phase 4: Run curriculum extraction across P1–S6 PDFs and export knowledge graph.
"""

import argparse
import json
import sys
from pathlib import Path

if __package__ is None or __package__ == "":
    # Enables running as: `python pipeline/run.py`
    # (adds project root to sys.path so `import pipeline...` works)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.chunking import chunk_document
from pipeline.config import (
    BY_GRADE_DIR,
    GRADES,
    KNOWLEDGE_GRAPH_JSON,
    KNOWLEDGE_GRAPH_XLSX,
    OUTPUT_DIR,
    RAW_PDF_DIR,
    discover_pdfs,
)
from pipeline.export import build_knowledge_graph, export_to_excel, export_to_json
from pipeline.extract import extract_entities, get_llm_client
from pipeline.ingest import ingest_document


def process_document(
    client,
    grade: str,
    pdf_path: Path,
    *,
    max_chunks: int | None = None,
) -> dict:
    print(f"\n=== {grade}: {pdf_path.name} ===")
    text = ingest_document(pdf_path)
    chunks = chunk_document(text)
    print(f"  Chunks: {len(chunks)}")

    if max_chunks is not None:
        chunks = chunks[:max_chunks]

    extractions = []
    for i, chunk in enumerate(chunks):
        print(f"  Extracting {i + 1}/{len(chunks)} …")
        try:
            ext = extract_entities(client, chunk)
            extractions.append(ext.model_dump())
        except Exception as e:
            print(f"  Warning chunk {i + 1}: {e}")
            extractions.append(
                {
                    "unit_title": chunk.get("unit_title", ""),
                    "grammar_points": [],
                    "vocabulary_themes": [],
                    "language_skills": [],
                    "_error": str(e),
                }
            )

    return {
        "grade": grade,
        "source_file": pdf_path.name,
        "extractions": extractions,
    }


def run_pipeline(
    *,
    max_chunks: int | None = None,
    grades: list[str] | None = None,
) -> dict:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    BY_GRADE_DIR.mkdir(parents=True, exist_ok=True)

    all_pdfs = discover_pdfs()
    available = {g for g, _ in all_pdfs}

    pdfs = all_pdfs
    if grades:
        wanted = set(grades)
        pdfs = [(g, p) for g, p in all_pdfs if g in wanted]
        if not pdfs:
            raise FileNotFoundError(
                f"No PDFs found for requested grades {sorted(wanted)} in {RAW_PDF_DIR}. "
                f"Available grades: {sorted(available) if available else 'none'}"
            )

    missing = [g for g in GRADES if g not in available]
    if missing:
        print("Missing PDFs for grades:", ", ".join(missing))
        print("  Add files under data/raw_pdfs/ (e.g. p2.pdf, p4.pdf)")

    if not all_pdfs:
        raise FileNotFoundError(
            f"No PDFs found in {RAW_PDF_DIR}. "
            "Place p1.pdf … p6.pdf in data/raw_pdfs/"
        )

    client = get_llm_client()
    documents = []

    for grade, path in pdfs:
        doc = process_document(client, grade, path, max_chunks=max_chunks)
        documents.append(doc)
        grade_path = BY_GRADE_DIR / f"{grade}.json"
        with grade_path.open("w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
        print(f"  Saved {grade_path}")

    graph = build_knowledge_graph(documents)
    export_to_json(graph, KNOWLEDGE_GRAPH_JSON)
    export_to_excel(graph, KNOWLEDGE_GRAPH_XLSX)

    print(f"\nKnowledge graph JSON: {KNOWLEDGE_GRAPH_JSON}")
    print(f"Knowledge graph Excel: {KNOWLEDGE_GRAPH_XLSX}")
    return graph


def main():
    parser = argparse.ArgumentParser(description="P1–S6 curriculum knowledge graph export")
    parser.add_argument(
        "--max-chunks",
        type=int,
        default=None,
        help="Limit chunks per PDF (for testing)",
    )
    parser.add_argument(
        "--grades",
        nargs="*",
        help="Only run these grades (e.g. P1 P3)",
    )
    args = parser.parse_args()
    run_pipeline(max_chunks=args.max_chunks, grades=args.grades)


if __name__ == "__main__":
    main()
