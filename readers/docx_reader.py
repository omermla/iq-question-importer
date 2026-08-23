from pathlib import Path
import re

from docx import Document

from models.question import Question, Option
from readers.base_reader import BaseReader
from answer_key import ANSWER_KEY, QUESTION_TYPES


class DOCXReader(BaseReader):

    def read(self, file_path: Path) -> list[Question]:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"DOCX file not found: {file_path}"
            )

        print(f"Using DOCX: {file_path.name}")

        document = Document(file_path)

        lines = []

        for paragraph in document.paragraphs:

            text = paragraph.text.strip()

            if text:
                lines.append(text)

        for table in document.tables:

            for row in table.rows:

                for cell in row.cells:

                    text = cell.text.strip()

                    if text:
                        lines.append(text)

        questions = []

        current_number = None
        current_lines = []

        original_order = 0

        def save_current_question():

            nonlocal current_number
            nonlocal current_lines
            nonlocal original_order

            if current_number is None:
                return

            original_order += 1

            question_number = int(
                current_number
            )

            question_text = "\n".join(
                current_lines
            ).strip()

            question_type = QUESTION_TYPES.get(
                question_number,
                "multiple_choice"
            )

            correct_answer = ANSWER_KEY.get(
                question_number
            )

            options = self._extract_options(
                current_lines
            )

            needs_review = False
            review_reason = None

            if not question_text:

                needs_review = True

                review_reason = (
                    "Question text could not be "
                    "reliably extracted from DOCX."
                )

            if (
                question_type == "multiple_choice"
                and not options
            ):

                needs_review = True

                review_reason = (
                    "Multiple-choice question has "
                    "no extracted answer options."
                )

            questions.append(
                Question(
                    question_number=str(
                        question_number
                    ),
                    question_text=question_text,
                    question_type=question_type,
                    options=options,
                    correct_answer=correct_answer,
                    question_image=None,
                    source_file=file_path.name,
                    source_page=None,
                    original_order=original_order,
                    needs_review=needs_review,
                    review_reason=review_reason,
                )
            )

            print(
                f"  Found question "
                f"{question_number}"
            )

            for option in options:

                print(
                    f"    Option "
                    f"{option.label}: "
                    f"{option.text}"
                )

        for line in lines:

            match = re.match(
                r"^(\d{1,3})[.)]?\s*(.*)$",
                line
            )

            if match:

                number = int(
                    match.group(1)
                )

                if (
                    current_number is None
                    or number >
                    int(current_number)
                ):

                    save_current_question()

                    current_number = number

                    first_text = (
                        match.group(2).strip()
                    )

                    current_lines = []

                    if first_text:
                        current_lines.append(
                            first_text
                        )

                    continue

            if current_number is not None:

                current_lines.append(line)

        save_current_question()

        questions.sort(
            key=lambda question:
                question.original_order
        )

        print("\n" + "=" * 60)

        print(
            f"TOTAL QUESTIONS FOUND: "
            f"{len(questions)}"
        )

        print("=" * 60)

        return questions

    @staticmethod
    def _extract_options(
        lines: list[str]
    ) -> list[Option]:

        options = []

        option_pattern = re.compile(
            r"^([A-H])[\).:\-]?\s*(.+)$",
            re.IGNORECASE
        )

        for line in lines:

            match = option_pattern.match(
                line.strip()
            )

            if not match:
                continue

            label = (
                match.group(1)
                .upper()
            )

            text = (
                match.group(2)
                .strip()
            )

            options.append(
                Option(
                    label=label,
                    text=text,
                    image_path=None,
                    original_order=len(
                        options
                    ) + 1,
                )
            )

        return options