from pathlib import Path
import re
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent
PDF_PATH = PROJECT_ROOT / "Ultimate_IQ_Tests_Philip_Carter__Ken_Russell-part-2.pdf"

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


def find_option_positions(page):
    words = page.get_text("words")
    positions = {}

    for word in words:
        x0, y0, x1, y1, text = word[:5]
        text = text.strip().upper()

        if text not in {"A", "B", "C", "D", "E", "F"}:
            continue

        if x0 < 0:
            continue

        positions.setdefault(text, []).append({
            "x0": x0,
            "y0": y0,
            "x1": x1,
            "y1": y1,
        })

    return positions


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


def inspect_page(page, page_number, first_question, last_question):
    question_positions = find_question_positions(
        page,
        first_question,
        last_question
    )

    option_positions = find_option_positions(page)

    print()
    print(f"PAGE {page_number}")
    print(
        f"Questions found: "
        f"{sorted(question_positions.keys())}"
    )

    for question_number in sorted(question_positions.keys()):

        question_y = question_positions[question_number]["y0"]

        options = []

        for label, positions in option_positions.items():

            valid_positions = [
                position
                for position in positions
                if position["y0"] > question_y
            ]

            if valid_positions:
                nearest = min(
                    valid_positions,
                    key=lambda position: position["y0"]
                )

                options.append(
                    (
                        label,
                        round(nearest["x0"], 1),
                        round(nearest["y0"], 1)
                    )
                )

        options.sort(key=lambda item: item[2])

        print(
            f"Question {question_number}: "
            f"{[option[0] for option in options]}"
        )


def main():

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    print("=" * 70)
    print("OPTION POSITION INSPECTION")
    print("=" * 70)

    with pymupdf.open(PDF_PATH) as document:

        for page_number, question_range in PAGE_QUESTION_RANGES.items():

            first_question, last_question = question_range

            page = document[page_number - 1]

            inspect_page(
                page,
                page_number,
                first_question,
                last_question
            )

    print()
    print("=" * 70)
    print("OPTION INSPECTION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()