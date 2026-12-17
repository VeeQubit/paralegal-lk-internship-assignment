"""Main entry point for the judgment extraction system."""

from pathlib import Path

from extractor import extract_text_from_pdf
from parser import extract_bench_judges, extract_author_judges
from output_handler import save_judgment_result


DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")


def main() -> None:
    """Process all PDF judgments and generate JSON outputs."""

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in the data directory.")
        return

    print(f"Found {len(pdf_files)} PDF file(s).")

    for pdf_path in pdf_files:
        print(f"\nProcessing: {pdf_path.name}")

        try:
            text = extract_text_from_pdf(str(pdf_path))

            bench = extract_bench_judges(text)
            author_judge = extract_author_judges(text)

            output_path = save_judgment_result(
                source_file=pdf_path.name,
                bench=bench,
                author_judge=author_judge,
                output_dir=str(OUTPUT_DIR)
            )

            print(f"Bench judges: {len(bench)}")
            print(f"Author judge(s): {author_judge}")
            print(f"Saved: {output_path}")

        except Exception as error:
            print(f"Error processing {pdf_path.name}: {error}")


if __name__ == "__main__":
    main()
