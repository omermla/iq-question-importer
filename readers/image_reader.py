from pathlib import Path
import re

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

from models.question import Question, Option
from readers.base_reader import BaseReader
from answer_key import QUESTION_TYPES


class ImageReader(BaseReader):

    SUPPORTED_EXTENSIONS = {
        ".jpg",
        ".jpeg",
        ".png",
    }

    def read(self, file_path: Path) -> list[Question]:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"Image file not found: {file_path}"
            )

        if file_path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported image format: {file_path.suffix}"
            )

        print(f"Using image: {file_path.name}")

        image = Image.open(file_path).convert("RGB")

        text = self._extract_ocr_text(image)

        question_number = (
            self._detect_question_number_from_text(text)
        )

        if question_number is None:
            question_number = self._detect_question_number(
                file_path.name
            )

        destination = self._copy_question_image(
            file_path,
            question_number
        )

        if not text:

            question = self._create_review_question(
                question_number=question_number,
                source_file=file_path.name,
                question_image=destination,
                reason=(
                    "OCR could not extract readable "
                    "text from image."
                )
            )

            print(
                f"  Found question "
                f"{question.question_number}"
            )

            print(
                "  REVIEW: OCR text could not be read."
            )

            return [question]

        question_text = self._extract_question_text(
            text,
            question_number
        )

        options = self._extract_options(text)

        question_type = QUESTION_TYPES.get(
            question_number,
            "multiple_choice"
        )

        correct_answer = None

        needs_review = False
        review_reason = None

        if not question_text:

            needs_review = True

            review_reason = (
                "Question text could not be "
                "reliably extracted from image."
            )

        if (
            question_type == "multiple_choice"
            and not options
        ):

            needs_review = True

            if review_reason:
                review_reason += " "

            review_reason += (
                "Multiple-choice question has "
                "no OCR-detected answer options."
            )

        if self._ocr_looks_unreliable(text):

            needs_review = True

            if review_reason:
                review_reason += " "

            review_reason += (
                "OCR output appears unreliable "
                "and requires manual review."
            )

        question = Question(
            question_number=str(question_number),
            question_text=question_text,
            question_type=question_type,
            options=options,
            correct_answer=correct_answer,
            question_image=destination,
            source_file=file_path.name,
            source_page=None,
            original_order=1,
            needs_review=needs_review,
            review_reason=review_reason,
        )

        print(
            f"  Found question "
            f"{question.question_number}"
        )

        for option in options:

            print(
                f"    Option "
                f"{option.label}: "
                f"{option.text}"
            )

        if needs_review:
            print(
                f"  REVIEW: {review_reason}"
            )

        return [question]

    @staticmethod
    def _extract_ocr_text(
        image: Image.Image
    ) -> str:

        candidates = []

        original = image.copy()

        candidates.append(original)

        gray = original.convert("L")

        enhanced = ImageEnhance.Contrast(
            gray
        ).enhance(2.0)

        enhanced = enhanced.filter(
            ImageFilter.SHARPEN
        )

        candidates.append(enhanced)

        width, height = enhanced.size

        if width < 1600:

            scale = 1600 / width

            resized = enhanced.resize(
                (
                    int(width * scale),
                    int(height * scale)
                )
            )

            candidates.append(resized)

        best_text = ""

        best_score = 0

        configs = [
            "--psm 6",
            "--psm 11",
            "--psm 3",
        ]

        for candidate in candidates:

            for config in configs:

                try:

                    text = pytesseract.image_to_string(
                        candidate,
                        config=config
                    ).strip()

                except Exception:
                    continue

                score = (
                    ImageReader
                    ._ocr_quality_score(text)
                )

                if score > best_score:

                    best_score = score
                    best_text = text

        return best_text.strip()

    @staticmethod
    def _ocr_quality_score(
        text: str
    ) -> int:

        if not text:
            return 0

        score = 0

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        if lines:
            score += 5

        if len(text) >= 20:
            score += 5

        if re.search(
            r"\b[A-H][\).:\-]\s*",
            text,
            re.IGNORECASE
        ):
            score += 10

        if re.search(
            r"\b\d{1,3}[\).:]?\s+",
            text
        ):
            score += 10

        readable_chars = sum(
            char.isalnum() or char.isspace()
            for char in text
        )

        if len(text) > 0:

            ratio = (
                readable_chars /
                len(text)
            )

            if ratio >= 0.85:
                score += 10

        return score

    @staticmethod
    def _ocr_looks_unreliable(
        text: str
    ) -> bool:

        if not text:
            return True

        compact = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        if len(compact) < 8:
            return True

        alphanumeric_count = sum(
            char.isalnum()
            for char in compact
        )

        if alphanumeric_count < 5:
            return True

        strange_ratio = sum(
            not (
                char.isalnum()
                or char.isspace()
                or char in ".,:;!?'-/()[]"
            )
            for char in compact
        ) / max(
            len(compact),
            1
        )

        if strange_ratio > 0.25:
            return True

        repeated_single_chars = re.findall(
            r"\b([A-Za-z])\s+\1\b",
            compact,
            re.IGNORECASE
        )

        if len(repeated_single_chars) >= 3:
            return True

        return False

    @staticmethod
    def _detect_question_number(
        file_name: str
    ) -> int:

        match = re.search(
            r"(\d+)",
            file_name
        )

        if match:
            return int(match.group(1))

        return 1

    @staticmethod
    def _detect_question_number_from_text(
        text: str
    ) -> int | None:

        for line in text.splitlines():

            line = line.strip()

            match = re.match(
                r"^(\d{1,3})[.)]?\s+",
                line
            )

            if match:

                number = int(
                    match.group(1)
                )

                if 1 <= number <= 38:
                    return number

        return None

    @staticmethod
    def _extract_question_text(
        text: str,
        question_number: int
    ) -> str:

        lines = []

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            if line == str(question_number):
                continue

            if re.match(
                r"^[A-H][\).:\-]?\s+",
                line,
                re.IGNORECASE
            ):
                continue

            if re.match(
                r"^[A-H]\s*$",
                line,
                re.IGNORECASE
            ):
                continue

            lines.append(line)

        result = "\n".join(lines).strip()

        result = re.sub(
            r"^\d{1,3}[\).:\-]\s*",
            "",
            result
        )

        return result.strip()

    @staticmethod
    def _extract_options(
        text: str
    ) -> list[Option]:

        options = []

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        pattern = re.compile(
            r"^([A-H])[\).:\-]?\s*(.+)$",
            re.IGNORECASE
        )

        for line in lines:

            match = pattern.match(line)

            if match:

                label = match.group(1).upper()
                value = match.group(2).strip()

                if not value:
                    continue

                options.append(
                    Option(
                        label=label,
                        text=value,
                        image_path=None,
                        original_order=len(options) + 1,
                    )
                )

        if options:
            return options

        return ImageReader._extract_inline_options(
            text
        )

    @staticmethod
    def _extract_inline_options(
        text: str
    ) -> list[Option]:

        options = []

        normalized = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        matches = list(
            re.finditer(
                r"(?:^|\s)([A-H])[\).:\-]\s*",
                normalized,
                re.IGNORECASE
            )
        )

        for index, match in enumerate(matches):

            label = match.group(1).upper()

            start = match.end()

            if index + 1 < len(matches):

                end = matches[
                    index + 1
                ].start()

            else:

                end = len(normalized)

            value = normalized[
                start:end
            ].strip()

            if not value:
                continue

            options.append(
                Option(
                    label=label,
                    text=value,
                    image_path=None,
                    original_order=len(options) + 1,
                )
            )

        return options

    @staticmethod
    def _copy_question_image(
        source: Path,
        question_number: int
    ) -> str:

        destination_dir = (
            Path("extracted_images")
            / "questions"
        )

        destination_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        destination = (
            destination_dir
            / f"question_{question_number:02d}.png"
        )

        image = Image.open(source)
        image = image.convert("RGB")

        image.save(
            destination,
            format="PNG"
        )

        return str(
            destination
        ).replace("\\", "/")

    @staticmethod
    def _create_review_question(
        question_number: int,
        source_file: str,
        question_image: str,
        reason: str,
    ) -> Question:

        return Question(
            question_number=str(
                question_number
            ),
            question_text=None,
            question_type=QUESTION_TYPES.get(
                question_number,
                "multiple_choice"
            ),
            options=[],
            correct_answer=None,
            question_image=question_image,
            source_file=source_file,
            source_page=None,
            original_order=1,
            needs_review=True,
            review_reason=reason,
        )
