# Sri Lankan Court Judgment Extractor

A deterministic Python-based extraction system that identifies the judicial bench and author judge(s) from Sri Lankan court judgment PDFs.

## Features

- Processes all PDF files from the data directory.
- Extracts embedded PDF text using pdfplumber.
- Uses Tesseract OCR for scanned PDFs.
- Identifies bench judges from Before, Present, and Coram headings.
- Identifies author judges using agreement statements.
- Generates one JSON output file per PDF.

## Requirements

- Python 3.14+
- uv
- Tesseract OCR installed and available in the system PATH.

## Installation

Install dependencies:

```bash
uv sync
```

## Execution

Place PDF files inside the data directory and run:

```bash
uv run python main.py
```

Generated JSON files will be saved in the output directory.

## Project Structure

```text
├── data/
├── output/
├── extractor.py
├── parser.py
├── output_handler.py
├── main.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Approach

### 1. PDF Text Extraction

The system first attempts to extract embedded text using pdfplumber.

If insufficient text is extracted, PyMuPDF renders the PDF pages as images and Tesseract OCR extracts the text.

Image preprocessing includes grayscale conversion, contrast enhancement, and sharpening.

### 2. Bench Judge Extraction

The parser searches for judicial headings such as Before, Present, and Coram.

It identifies judge names associated with judicial titles such as J., C.J., and Chief Justice.

Duplicate judge names are removed while preserving their original order.

### 3. Author Judge Extraction

The system searches the final portion of the judgment for agreement statements such as "I agree" and "I concur".

Judges identified in these statements are treated as agreeing judges. The remaining bench judges are considered the author judges.

If no agreement statements are detected, the first listed bench judge is selected as the author judge. This is a fallback assumption for ambiguous judgments.

### 4. JSON Generation

Each PDF generates a separate JSON file containing:

- source_file
- bench
- author_judge

## Assumptions and Limitations

- Extraction depends on the formatting and structure of the source PDFs.
- OCR accuracy depends on the quality of scanned documents.
- OCR may introduce spelling or formatting errors in judge names.
- When agreement statements are unavailable, the first listed bench judge is assumed to be the author. This is a heuristic and does not independently establish authorship.
- The system uses deterministic rules and does not rely on large language models.
