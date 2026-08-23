from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Option:
    label: str
    text: Optional[str] = None
    image_path: Optional[str] = None
    original_order: int = 0


@dataclass
class Question:
    question_number: Optional[str] = None
    question_text: Optional[str] = None
    question_type: Optional[str] = None
    options: list[Option] = field(default_factory=list)
    correct_answer: Optional[str] = None

    question_image: Optional[str] = None

    source_file: Optional[str] = None
    source_page: Optional[int] = None
    original_order: int = 0

    needs_review: bool = False
    review_reason: Optional[str] = None