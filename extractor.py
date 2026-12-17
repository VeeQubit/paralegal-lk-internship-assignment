"""Extract text from text-based and scanned PDF documents."""

import pdfplumber
import pymupdf
import pytesseract

from PIL import Image, ImageEnhance, ImageFilter
from io import BytesIO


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
