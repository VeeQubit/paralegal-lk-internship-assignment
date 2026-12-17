"""Extract text from text-based and scanned PDF documents."""
import os
import shutil
from pathlib import Path
from io import BytesIO

import pdfplumber
import pymupdf
import pytesseract

from PIL import Image, ImageEnhance, ImageFilter


def configure_tesseract() -> None:
    """Locate and configure the Tesseract OCR executable."""

    # Allow an explicitly configured executable path.
    configured_path = os.getenv("TESSERACT_CMD")

    if configured_path and Path(configured_path).is_file():
        pytesseract.pytesseract.tesseract_cmd = configured_path
        return

    # Try discovering Tesseract through the system PATH.
    discovered_path = shutil.which("tesseract")

    if discovered_path:
        pytesseract.pytesseract.tesseract_cmd = discovered_path
        return

    # Standard Windows installation location.
    windows_path = Path(
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    if windows_path.is_file():
        pytesseract.pytesseract.tesseract_cmd = str(windows_path)


configure_tesseract()


def extract_native_text(pdf_path: str) -> str:
    """Extract embedded text using pdfplumber."""

    text_content = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text_content.append(page_text)

    return "\n\n".join(text_content)


def extract_text_using_ocr(pdf_path: str) -> str:
    """Extract text from scanned PDF pages using Tesseract OCR."""

    text_content = []

    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2.5, 2.5),
                alpha=False
            )

            image = Image.open(
                BytesIO(pix.tobytes("png"))
            )

            # Image preprocessing
            image = image.convert("L")
            image = ImageEnhance.Contrast(image).enhance(1.5)
            image = image.filter(ImageFilter.SHARPEN)

            # OCR
            page_text = pytesseract.image_to_string(
                image,
                lang="eng",
                config="--psm 6 --oem 3"
            )

            if page_text.strip():
                text_content.append(page_text)

    return "\n\n".join(text_content)


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF.

    Uses native extraction first and OCR when
    insufficient native text is available.
    """

    try:
        text = extract_native_text(pdf_path)

        if len(text.strip()) < 100:
            print(f"Using OCR for: {pdf_path}")
            text = extract_text_using_ocr(pdf_path)

        return text

    except Exception as error:
        raise RuntimeError(
            f"Failed to process PDF {pdf_path}: {error}"
        ) from error
