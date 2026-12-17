
"""Extract text from PDF documents."""

import pdfplumber


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from all pages of a text-based PDF.

    Args:
        pdf_path: Path to the PDF document.

    Returns:
        Extracted text as a single string.
    """
    text_content = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    text_content.append(page_text)

    except Exception as error:
        raise RuntimeError(
            f"Failed to extract text from {pdf_path}: {error}"
        ) from error

    return "\n\n".join(text_content)
