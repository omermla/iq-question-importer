from pathlib import Path
import sys

from database.database import Database
from database.repository import QuestionRepository

from readers.pdf_reader import PDFReader
from readers.docx_reader import DOCXReader
from readers.image_reader import ImageReader


class ImportService:

    def __init__(self):
        self.database = Database()
        self.database.create_tables()

        self.repository = QuestionRepository(
            self.database
        )

        self.readers = {
            ".pdf": PDFReader(),
            ".docx": DOCXReader(),
            ".jpg": ImageReader(),
            ".jpeg": ImageReader(),
            ".png": ImageReader(),
        }

    def get_reader(self, file_path: Path):

        extension = file_path.suffix.lower()

        reader = self.readers.get(extension)

        if reader is None:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        return reader

    def import_file(self, file_path: Path) -> int:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        reader = self.get_reader(file_path)

        print()
        print("Existing questions cleared.")
        print()

        self.database.clear_questions()

        questions = reader.read(file_path)

        saved_count = 0

        for question in questions:

            question_id = (
                self.repository.save_question(
                    question
                )
            )

            saved_count += 1

            print(
                f"[{saved_count}/{len(questions)}] "
                f"Question "
                f"{question.question_number} "
                f"saved with ID {question_id}"
            )

        return saved_count


if __name__ == "__main__":

    if len(sys.argv) < 2:

        print(
            "Usage:"
        )

        print(
            "python import_service.py <file>"
        )

        print()

        print(
            "Supported formats:"
        )

        print(
            "PDF, DOCX, JPG, JPEG, PNG"
        )

        sys.exit(1)

    file_path = Path(
        sys.argv[1]
    )

    service = ImportService()

    total_saved = service.import_file(
        file_path
    )

    print()
    print("=" * 60)
    print("IMPORT COMPLETED")
    print("=" * 60)

    print(
        f"Total questions saved: "
        f"{total_saved}"
    )