from pathlib import Path

import pymupdf


def render_pdf_pages(pdf_path: Path, output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)

    page_count = 0

    with pymupdf.open(pdf_path) as document:

        for page_number, page in enumerate(document, start=1):

            print(f"Rendering page {page_number}")

            # PDF sayfasını yüksek çözünürlükte görüntüye çevir
            matrix = pymupdf.Matrix(2, 2)

            pixmap = page.get_pixmap(
                matrix=matrix,
                alpha=False
            )

            output_path = (
                output_dir
                / f"page_{page_number:02d}.png"
            )

            pixmap.save(str(output_path))

            print(f"  Saved: {output_path.name}")

            page_count += 1

    return page_count


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent

    pdf_files = sorted(project_root.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            "No PDF file found in project folder."
        )

    pdf_path = pdf_files[0]

    output_dir = project_root / "extracted_images"

    print("=" * 60)
    print("PDF PAGE RENDERING")
    print("=" * 60)

    print(f"Using PDF: {pdf_path.name}")
    print(f"Output folder: {output_dir}")
    print()

    total_pages = render_pdf_pages(
        pdf_path,
        output_dir
    )

    print()
    print("=" * 60)
    print("PDF PAGE RENDERING COMPLETED")
    print("=" * 60)
    print(f"Total pages rendered: {total_pages}")