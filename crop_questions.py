from pathlib import Path
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent
PDF_PATH = PROJECT_ROOT / "Ultimate_IQ_Tests_Philip_Carter__Ken_Russell-part-2.pdf"
OUTPUT_DIR = PROJECT_ROOT / "extracted_images" / "questions"

PAGE_QUESTION_RANGES = {
    1: (1, 1),
    2: (2, 6),
    3: (7, 9),
    4: (10, 13),
    5: (14, 16),
    6: (17, 20),
    7: (21, 23),
    8: (24, 32),
    9: (33, 36),
    10: (37, 38),
}


def find_question_positions(page, first_question, last_question):
    words = page.get_text("words")
    positions = {}

    for word in words:
        x0, y0, x1, y1, text = word[:5]
        text = text.strip()

        if not text.isdigit():
            continue

        number = int(text)

        if not (first_question <= number <= last_question):
            continue

        if x0 > 100:
            continue

        if number not in positions:
            positions[number] = {
                "x0": x0,
                "y0": y0,
                "x1": x1,
                "y1": y1,
            }

    return positions


def crop_page_questions(page, page_number, first_question, last_question):
    positions = find_question_positions(
        page,
        first_question,
        last_question
    )

    if not positions:
        print(
            f"WARNING: No question numbers found on page {page_number}"
        )
        return 0

    print(
        f"Found question numbers: {sorted(positions.keys())}"
    )

    page_width = page.rect.width
    page_height = page.rect.height

    found_questions = sorted(
        positions.items(),
        key=lambda item: item[1]["y0"]
    )

    saved_count = 0

    for index, (question_number, position) in enumerate(found_questions):

        start_y = position["y0"] - 8

        if index + 1 < len(found_questions):
            next_position = found_questions[index + 1][1]
            end_y = next_position["y0"] - 8
        else:
            end_y = page_height - 10

        start_y = max(0, start_y)
        end_y = min(page_height, end_y)

        if end_y <= start_y:
            print(
                f"WARNING: Invalid crop for question {question_number}"
            )
            continue

        rect = pymupdf.Rect(
            0,
            start_y,
            page_width,
            end_y
        )

        matrix = pymupdf.Matrix(2.5, 2.5)

        pixmap = page.get_pixmap(
            matrix=matrix,
            clip=rect,
            alpha=False
        )

        output_file = (
            OUTPUT_DIR /
            f"question_{question_number:02d}.png"
        )

        pixmap.save(output_file)

        print(
            f"Saved: {output_file.name}"
        )

        saved_count += 1

    return saved_count


def main():

    print("=" * 70)
    print("QUESTION IMAGE CROPPING")
    print("=" * 70)

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found:\n{PDF_PATH}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print(f"PDF: {PDF_PATH.name}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    with pymupdf.open(PDF_PATH) as document:

        total_saved = 0

        for page_number, question_range in PAGE_QUESTION_RANGES.items():

            first_question, last_question = question_range

            print(
                f"Processing page {page_number} "
                f"(questions {first_question}-{last_question})"
            )

            page = document[page_number - 1]

            saved = crop_page_questions(
                page,
                page_number,
                first_question,
                last_question
            )

            total_saved += saved

            print()

    print("=" * 70)
    print("QUESTION CROPPING COMPLETED")
    print("=" * 70)
    print(f"Total question images: {total_saved}")
    print(f"Output folder: {OUTPUT_DIR}")
    print("=" * 70)


if __name__ == "__main__":
    main()