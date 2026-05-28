from pydantic import BaseModel, Field
from typing import List


class CurriculumExtraction(BaseModel):
    """Structured unit extraction from a textbook chunk."""

    unit_title: str = ""
    grammar_points: List[str] = Field(default_factory=list)
    vocabulary_themes: List[str] = Field(default_factory=list)
    # Optional for now — keep empty unless the chunk explicitly lists words.
    vocabulary_words: List[str] = Field(default_factory=list)
    language_skills: List[str] = Field(default_factory=list)
