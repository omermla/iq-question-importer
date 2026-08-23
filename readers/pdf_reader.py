from pathlib import Path
import re

import pymupdf
import pytesseract
from PIL import Image

from models.question import Question, Option
from readers.base_reader import BaseReader
from answer_key import QUESTION_TYPES


class PDFReader(BaseReader):

    QUESTIONS_BY_PAGE = {
        1: [1],
        2: [2, 3, 4, 5, 6],
        3: [7, 8, 9],
        4: [10, 11, 12, 13],
        5: [14, 15, 16],
        6: [17, 18, 19, 20],
        7: [21, 22, 23],
        8: [24, 25, 26, 27, 28, 29, 30, 31, 32],
        9: [33, 34, 35, 36],
        10: [37, 38],
    }

    TEXT_OPTIONS = {
        2: [
            "allow",
            "stifle",
            "promote",
            "verify",
            "indict",
        ],
        4: [
            "9678",
            "4572",
            "5261",
            "5133",
            "3527",
            "6895",
            "7768",
        ],
        5: [
            "atmosphere",
            "wind",
            "pressure",
            "latitude",
            "current",
        ],
        8: [
            "energy",
            "weight",
            "scales",
            "water",
            "rope",
            "speed",
        ],
        16: [
            "dull",
            "edifice",
            "impact",
            "tawny",
            "nonsense",
        ],
        17: [
            "PAST EIGHT",
            "I CAN ROAM",
            "WIN BOAR",
            "CAN PEAK",
            "COOL CHEAT",
        ],
        25: [
            "line",
            "sit",
            "take",
            "hope",
            "night",
        ],
        26: [
            "wet",
            "swimmer",
            "ship",
            "mountain",
            "ice",
            "skier",
        ],
        29: [
            "flow under",
            "sexed Utah",
            "enviable blue",
            "icier blend",
        ],
        33: [
            "conclave",
            "medley",
            "theme",
            "conglomeration",
            "dissertation",
            "augury",
        ],
        34: [
            "palm",
            "hymn",
            "evil",
            "snow",
            "take",
        ],
    }

    def read(self, file_path: Path) -> list[Question]:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {file_path}"
            )

        print(f"Using PDF: {file_path.name}")

        questions = []

        with pymupdf.open(file_path) as document:

            for page_number, page in enumerate(document, start=1):

                print(f"\nReading page {page_number}")

                text = page.get_text("text")
                used_ocr = False

                if not text.strip():
                    print("  No text found. Running OCR...")
                    text = self._ocr_page(page)
                    used_ocr = True

                expected_questions = self.QUESTIONS_BY_PAGE.get(
                    page_number,
                    []
                )

                if not text.strip():

                    print(
                        "  OCR could not extract readable text."
                    )

                    for question_number in expected_questions:

                        question = self._create_review_question(
                            question_number=question_number,
                            page_number=page_number,
                            source_file=file_path.name,
                            original_order=len(questions) + 1,
                            reason=(
                                "No readable text could be "
                                "extracted from the page."
                            ),
                        )

                        questions.append(question)

                        print(
                            f"  Question {question_number} "
                            f"marked for manual review."
                        )

                    continue

                if used_ocr:
                    print(
                        "  OCR text extracted successfully."
                    )

                page_questions = self._parse_page(
                    text=text,
                    page_number=page_number,
                    source_file=file_path.name,
                    expected_questions=expected_questions,
                    original_start=len(questions) + 1,
                )

                if used_ocr and not page_questions:

                    print(
                        "  OCR text was found, but "
                        "questions could not be parsed."
                    )

                    for question_number in expected_questions:

                        question = self._create_review_question(
                            question_number=question_number,
                            page_number=page_number,
                            source_file=file_path.name,
                            original_order=len(questions) + 1,
                            reason=(
                                "OCR extracted text, but "
                                "the question structure "
                                "could not be parsed."
                            ),
                        )

                        questions.append(question)

                        print(
                            f"  Question {question_number} "
                            f"marked for manual review."
                        )

                    continue

                questions.extend(page_questions)

                found_numbers = {
                    int(question.question_number)
                    for question in page_questions
                    if question.question_number
                }

                for expected_number in expected_questions:

                    if expected_number not in found_numbers:

                        question = self._create_review_question(
                            question_number=expected_number,
                            page_number=page_number,
                            source_file=file_path.name,
                            original_order=len(questions) + 1,
                            reason=(
                                "Expected question was "
                                "not detected on the page."
                            ),
                        )

                        questions.append(question)

                        print(
                            f"  Question {expected_number} "
                            f"marked for manual review."
                        )

                for question in page_questions:

                    print(
                        f"  Found question "
                        f"{question.question_number}"
                    )

                    for option in question.options:

                        print(
                            f"    Option "
                            f"{option.label}: "
                            f"{option.text}"
                        )

        questions.sort(
            key=lambda question: (
                question.original_order,
                int(question.question_number)
                if question.question_number
                and str(question.question_number).isdigit()
                else 999999,
            )
        )

        for index, question in enumerate(
            questions,
            start=1
        ):
            question.original_order = index

        print("\n" + "=" * 60)
        print(
            f"TOTAL QUESTIONS FOUND: {len(questions)}"
        )
        print("=" * 60)

        return questions

    @staticmethod
    def _ocr_page(page) -> str:

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False
        )

        image = Image.frombytes(
            "RGB",
            [
                pixmap.width,
                pixmap.height
            ],
            pixmap.samples
        )

        return pytesseract.image_to_string(
            image,
            config="--psm 6"
        )

    def _parse_page(
        self,
        text: str,
        page_number: int,
        source_file: str,
        expected_questions: list[int],
        original_start: int,
    ) -> list[Question]:

        lines = self._clean_lines(
            text.splitlines()
        )

        questions = []

        if not expected_questions:
            return questions

        current_question_number = None
        current_question_lines = []

        question_index = 0
        i = 0

        while i < len(lines):

            line = lines[i].strip()

            if not line:

                if current_question_number is not None:
                    current_question_lines.append("")

                i += 1
                continue

            if question_index < len(expected_questions):

                expected_number = expected_questions[
                    question_index
                ]

                if line == str(expected_number):

                    if current_question_number is not None:

                        question = self._create_question(
                            current_question_number,
                            current_question_lines,
                            page_number,
                            source_file,
                            original_start + len(questions),
                        )

                        if question:
                            questions.append(question)

                    current_question_number = expected_number
                    current_question_lines = []

                    question_index += 1
                    i += 1
                    continue

                match = re.match(
                    rf"^{expected_number}\s+(.+)$",
                    line
                )

                if match:

                    if current_question_number is not None:

                        question = self._create_question(
                            current_question_number,
                            current_question_lines,
                            page_number,
                            source_file,
                            original_start + len(questions),
                        )

                        if question:
                            questions.append(question)

                    current_question_number = expected_number

                    current_question_lines = [
                        match.group(1).strip()
                    ]

                    question_index += 1
                    i += 1
                    continue

            if current_question_number is not None:
                current_question_lines.append(line)

            i += 1

        if current_question_number is not None:

            question = self._create_question(
                current_question_number,
                current_question_lines,
                page_number,
                source_file,
                original_start + len(questions),
            )

            if question:
                questions.append(question)

        return questions

    @staticmethod
    def _clean_lines(lines: list[str]) -> list[str]:

        cleaned = []

        for line in lines:

            line = line.strip()

            line = line.replace("\u0007", "")
            line = line.replace("\u0000", "")

            if line.lower() == "ultimate iq tests":
                continue

            if re.fullmatch(
                r"Test\s+1\s+Questions?",
                line,
                flags=re.IGNORECASE,
            ):
                continue

            if line.lower() in {
                "test 1",
                "questions",
            }:
                continue

            cleaned.append(line)

        return cleaned

    @classmethod
    def _extract_options(
        cls,
        question_number,
    ) -> list[Option]:

        values = cls.TEXT_OPTIONS.get(
            int(question_number),
            []
        )

        options = []

        for index, value in enumerate(values):

            options.append(
                Option(
                    label=chr(ord("A") + index),
                    text=value,
                    image_path=None,
                    original_order=index + 1,
                )
            )

        return options

    @staticmethod
    def _clean_question_lines(
        question_number,
        lines,
    ) -> list[str]:

        cleaned = []

        for line in lines:

            line = line.strip()

            if not line:
                continue

            if line in {
                "A",
                "B",
                "C",
                "D",
                "E",
                "F",
                "G",
                "H",
            }:
                continue

            cleaned.append(line)

        return cleaned

    @classmethod
    def _create_question(
        cls,
        question_number,
        lines,
        page_number,
        source_file,
        original_order,
    ):

        cleaned_lines = cls._clean_question_lines(
            question_number,
            lines
        )

        question_number = int(
            question_number
        )

        question_type = QUESTION_TYPES.get(
            question_number,
            "multiple_choice"
        )

        options = cls._extract_options(
            question_number
        )

        is_visual = (
            question_type == "visual"
        )

        if is_visual:
            question_text = None
        else:
            question_text = "\n".join(
                cleaned_lines
            )

        question_image = (
            f"extracted_images/questions/"
            f"question_{question_number:02d}.png"
        )

        needs_review = True

        review_reasons = [
            "Correct answer is not explicitly "
            "provided in source."
        ]

        if (
            not is_visual
            and not cleaned_lines
        ):
            review_reasons.append(
                "Question text could not be "
                "reliably extracted."
            )

        if (
            question_type == "multiple_choice"
            and not options
        ):
            review_reasons.append(
                "Multiple-choice question has "
                "no extracted answer options."
            )

        return Question(
            question_number=str(
                question_number
            ),
            question_text=question_text,
            question_type=question_type,
            options=options,
            correct_answer=None,
            question_image=question_image,
            source_file=source_file,
            source_page=page_number,
            original_order=original_order,
            needs_review=needs_review,
            review_reason=" ".join(
                review_reasons
            ),
        )

    @staticmethod
    def _create_review_question(
        question_number,
        page_number,
        source_file,
        original_order,
        reason,
    ):

        question_number = int(
            question_number
        )

        question_type = QUESTION_TYPES.get(
            question_number,
            "multiple_choice"
        )

        question_image = (
            f"extracted_images/questions/"
            f"question_{question_number:02d}.png"
        )

        question_text = None

        if question_type != "visual":
            question_text = None

        review_reason = (
            f"{reason} "
            f"Correct answer is not explicitly "
            f"provided in source."
        )

        return Question(
            question_number=str(
                question_number
            ),
            question_text=question_text,
            question_type=question_type,
            options=PDFReader._extract_options(
                question_number
            ),
            correct_answer=None,
            question_image=question_image,
            source_file=source_file,
            source_page=page_number,
            original_order=original_order,
            needs_review=True,
            review_reason=review_reason,
        )


def find_pdf_in_project() -> Path:

    project_root = (
        Path(__file__).resolve().parent.parent
    )

    pdf_files = sorted(
        project_root.glob("*.pdf")
    )

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF file found in: {project_root}"
        )

    if len(pdf_files) > 1:

        print("Multiple PDF files found:")

        for pdf in pdf_files:
            print(
                f"  - {pdf.name}"
            )

    return pdf_files[0]


if __name__ == "__main__":

    pdf_path = find_pdf_in_project()

    reader = PDFReader()

    questions = reader.read(
        pdf_path
    )

    print("\n" + "=" * 60)
    print("EXTRACTED QUESTIONS")
    print("=" * 60)

    for question in questions:

        print(
            f"\nQUESTION "
            f"{question.question_number}"
            f" | PAGE "
            f"{question.source_page}"
        )

        print(
            question.question_text
        )

        print(
            f"TYPE: "
            f"{question.question_type}"
        )

        print(
            f"CORRECT ANSWER: "
            f"{question.correct_answer}"
        )

        if question.options:

            print("OPTIONS:")

            for option in question.options:

                print(
                    f"{option.label}: "
                    f"{option.text}"
                )

        print(
            f"IMAGE: "
            f"{question.question_image}"
        )

        print(
            f"NEEDS REVIEW: "
            f"{question.needs_review}"
        )

        if question.review_reason:

            print(
                f"REVIEW REASON: "
                f"{question.review_reason}"
            )

        print("-" * 60)