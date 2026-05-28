import re


UNIT_PATTERN = re.compile(
    r"(Unit\s*\d+.*|UNIT\s*\d+.*|Module\s*\d+.*|Chapter\s*\d+.*)",
    re.IGNORECASE,
)


def chunk_document(text: str) -> list[dict]:
    """Split textbook text into unit-level chunks with titles."""
    parts = re.split(UNIT_PATTERN, text)
    chunks: list[dict] = []
    current_title: str | None = None

    for part in parts:
        part = part.strip()
        if not part:
            continue

        if UNIT_PATTERN.match(part):
            current_title = part
            continue

        if current_title:
            chunks.append({"unit_title": current_title, "content": part})

    if not chunks and text.strip():
        chunks.append({"unit_title": "Document", "content": text.strip()})

    return chunks
