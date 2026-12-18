# Sri Lankan Court Judgment Extractor

A deterministic Python-based system developed to extract judicial bench members and author judge(s) from Sri Lankan Supreme Court judgment PDFs. The solution uses rule-based text processing and OCR techniques without relying on Large Language Models (LLMs) or Generative AI.

## Features

- Automatically discovers and processes PDF files from the `data/` directory.
- Extracts embedded PDF text using pdfplumber.
- Automatically switches to Tesseract OCR when insufficient embedded text is available.
- Uses PyMuPDF to render scanned PDF pages for OCR processing.
- Applies image preprocessing to improve OCR readability.
- Identifies bench judges using `Before`, `Present`, and `Coram` headings.
- Extracts judge names from judicial signature sections when available.
- Identifies author judge(s) using judicial agreement statements.
- Generates a separate JSON output file for each processed PDF.
- Preserves judge ordering and removes duplicate judge entries.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Main programming language |
| uv | Python dependency and environment management |
| pdfplumber | Native PDF text extraction |
| PyMuPDF | PDF page rendering for scanned documents |
| Tesseract OCR | Text recognition from scanned PDF pages |
| pytesseract | Python interface for Tesseract OCR |
| Pillow | Image preprocessing |
| JSON | Structured extraction output |

## Development Environment

The project was developed and executed using:

- Python 3.14
- Windows
- PowerShell
- uv
- Tesseract OCR 5.5.3

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VeeQubit/paralegal-lk-internship-assignment.git
```

Navigate to the project directory:

```bash
cd paralegal-lk-internship-assignment
```

### 2. Install Python Dependencies

Install the project dependencies using uv:

```bash
uv sync
```

The dependencies are managed through `pyproject.toml` and locked using `uv.lock`.

### 3. Configure Tesseract OCR

Tesseract OCR is required for processing scanned PDF documents. It must be installed separately from the Python dependencies.

The application supports the following ways of locating the Tesseract executable:

- An explicitly configured `TESSERACT_CMD` environment variable.
- Automatic discovery through the system PATH.
- The standard Windows installation location.

Standard Windows location:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed in a different location, configure it in PowerShell:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Running the Application

Place the judgment PDF files inside the `data/` directory.

Run the application using:

```bash
uv run python main.py
```

The application automatically:

1. Discovers all PDF files in the `data/` directory.
2. Attempts native text extraction using pdfplumber.
3. Uses Tesseract OCR when insufficient native text is extracted.
4. Identifies the judicial bench members.
5. Determines the author judge(s) using the implemented extraction rules.
6. Generates the corresponding JSON output files in the `output/` directory.

No individual PDF filenames need to be specified when running the application, and the generated JSON results do not require manual editing.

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

The extraction process uses a two-stage approach.

**Native PDF Text Extraction**

The system initially uses pdfplumber to extract embedded text from PDF documents.

**OCR-Based Extraction**

When the extracted native text contains fewer than 100 characters, the system automatically switches to OCR.

The OCR process uses:

- PyMuPDF to render PDF pages as images.
- Pillow to preprocess the rendered images.
- Tesseract OCR to recognize and extract text.

Image preprocessing includes:

- Conversion to grayscale.
- Contrast enhancement.
- Image sharpening.

This approach allows the application to process both text-based and scanned judgment documents.

### 2. Bench Judge Extraction

The parser identifies judicial bench members by searching for common judicial headings:

- Before
- Present
- Coram

It extracts names associated with judicial titles, including:

- J.
- C.J.
- Chief Justice

The extracted names are cleaned and duplicate entries are removed while preserving their original order.

**Signature-Based Name Extraction**

The implementation also examines judicial signature sections.

When the number of valid signature names matches the number of initially extracted bench judges, the signature names are preferred for the final bench output.

This helps improve judge-name extraction when OCR introduces spelling or formatting differences in the initial bench section.

### 3. Author Judge Identification

The system identifies author judge(s) by examining judicial agreement statements in the final portion of the judgment.

It searches for statements such as:

- I agree.
- I concur.

Judges identified in these agreement statements are treated as agreeing judges.

The remaining bench judge(s) are selected as the author judge(s).

When no agreement statements are detected, the implementation selects the first listed bench judge as a fallback.

This fallback is a deterministic assumption used for judgments where the author cannot be distinguished through the available agreement statements.

### 4. JSON Output Generation

Each processed PDF generates a corresponding JSON file in the `output/` directory.

The output contains three fields:

- `source_file`: Original PDF filename.
- `bench`: List of extracted judicial bench members.
- `author_judge`: List of identified author judge(s).

Example output structure:

```json
{
    "source_file": "sample-judgment-1.pdf",
    "bench": [
        "H. A. G. DE SILVA",
        "AMERASINGHE",
        "DHEERARATNE"
    ],
    "author_judge": [
        "AMERASINGHE"
    ]
}
```

## Execution Results

The implementation was executed against all four supplied judgment PDFs.

| Judgment | Extracted bench members | Identified author judge |
|---|---:|---|
| sample-judgment-1.pdf | 3 | AMERASINGHE |
| sample-judgment-2.pdf | 5 | J.A.N. de Silva |
| sample-judgment-3.pdf | 3 | G. P. S. de Silva |
| sample-judgment-4.pdf | 7 | Jayantha Jayasuriya, PC |

Judgment 3 was processed using the OCR fallback because insufficient embedded text was available.

Four corresponding JSON output files were generated successfully.

## Assumptions and Limitations

- Extraction depends on the formatting and structure of the source judgment PDFs.
- OCR accuracy depends on scanned document quality and may introduce spelling or formatting differences.
- Signature-based bench replacement uses matching judge counts as a validation condition; matching counts alone do not guarantee that the names correspond to the correct bench members.
- Agreement statements are used to distinguish agreeing judges from author judges.
- When agreement statements are unavailable, the first listed bench judge is selected as a fallback. This does not independently establish authorship.
- Tesseract OCR must be installed separately for scanned PDF processing.
- The extraction process uses deterministic rules and regular expressions. It does not use LLMs or Generative AI.
