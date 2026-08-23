from pathlib import Path

import pymupdf


def find_pdf() -> Path:
    project_root = Path(__file__).resolve().parent

    pdf_files = sorted(project_root.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF file found.")

    return pdf_files[0]


def main():
    pdf_path = find_pdf()

    print(f"PDF: {pdf_path.name}")

    with pymupdf.open(pdf_path) as document:

        output_file = Path("pdf_raw_text.txt")

        with output_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            for page_number, page in enumerate(
                document,
                start=1
            ):

                file.write(
                    f"\n{'=' * 80}\n"
                )

                file.write(
                    f"PAGE {page_number}\n"
                )

                file.write(
                    f"{'=' * 80}\n\n"
                )

                text = page.get_text("text")

                file.write(text)

                file.write("\n\n")

    print(
        f"Raw PDF text saved to: {output_file.resolve()}"
    )


if __name__ == "__main__":
    main()