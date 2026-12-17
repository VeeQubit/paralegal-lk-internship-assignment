
# Sri Lankan Court Judgment Extractor

A deterministic Python-based extraction system that identifies the judicial bench and author judge(s) from Sri Lankan court judgment PDFs without using Large Language Models (LLMs) or Generative AI.

## Features

- Automatically processes all PDF files in the `data/` directory.
- Extracts embedded PDF text using pdfplumber.
- Uses Tesseract OCR for scanned PDF documents.
- Identifies bench judges from Before, Present, and Coram headings.
- Extracts judge names from final signature sections when available.
- Identifies author judges using judicial agreement statements.
- Generates one JSON output file per PDF.
- Preserves judge ordering and removes duplicate names.

## Requirements

- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/)
- Tesseract OCR

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/VeeQubit/paralegal-lk-internship-assignment.git
```

Navigate to the project directory:

```bash
cd paralegal-lk-internship-assignment
```

### 2. Install Python dependencies

```bash
uv sync
```

This installs the project dependencies using the `uv.lock` file.

### 3. Install Tesseract OCR

Tesseract is an external OCR application and must be installed separately.

On Windows, install Tesseract OCR and ensure its executable is available through the system PATH.

The application also checks the standard Windows installation location:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

Alternatively, configure the executable path using the `TESSERACT_CMD` environment variable.

For PowerShell:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Execution

Place the PDF judgment files inside the `data/` directory.

Run the application:

```bash
uv run python main.py
```

The application automatically:

1. Detects all PDF files in the `data/` directory.
2. Extracts text using native PDF extraction or OCR.
3. Identifies bench judges and author judge(s).
4. Generates the corresponding JSON output files.

Generated JSON files are saved in the `output/` directory.

## Project Structure

```text
paralegal-lk-internship-assignment/
│
├── data/
│   ├── sample-judgment-1.pdf
│   ├── sample-judgment-2.pdf
│   ├── sample-judgment-3.pdf
│   └── sample-judgment-4.pdf
│
├── output/
│   ├── sample-judgment-1.json
│   ├── sample-judgment-2.json
│   ├── sample-judgment-3.json
│   └── sample-judgment-4.json
│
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

Image preprocessing includes:

- Grayscale conversion
- Contrast enhancement
- Image sharpening

Tesseract is configured using an explicitly provided environment variable, system PATH discovery, or the standard Windows installation location.

### 2. Bench Judge Extraction

The parser searches for judicial headings such as Before, Present, and Coram.

It identifies judge names associated with judicial titles such as J., C.J., and Chief Justice.

Duplicate judge names are removed while preserving their original order.

When the final signature section contains the same number of judges as the initially extracted bench, the signature names are preferred.

### 3. Author Judge Extraction

The system searches the final portion of the judgment for agreement statements such as "I agree" and "I concur".

Judges identified in these statements are treated as agreeing judges. The remaining bench judges are considered the author judges.

When no agreement statements are detected, the first listed bench judge is selected as the author judge. This is a fallback assumption for ambiguous judgments.

### 4. JSON Generation

Each PDF generates a separate JSON file containing:

- `source_file`: Original PDF filename.
- `bench`: List of judges forming the judicial bench.
- `author_judge`: List of identified author judge(s).

## Assumptions and Limitations

- Extraction depends on the formatting and structure of the source PDFs.
- OCR accuracy depends on the quality of scanned documents.
- OCR may introduce spelling or formatting errors in judge names.
- Signature-based bench replacement relies on matching the number of extracted judges; matching counts alone do not establish identity.
- Agreement statements are used to distinguish author judges from agreeing judges.
- When agreement statements are unavailable, the first listed bench judge is assumed to be the author. This is a heuristic and does not independently establish authorship.
- The system uses deterministic rule-based extraction and does not rely on Large Language Models (LLMs) or Generative AI.
