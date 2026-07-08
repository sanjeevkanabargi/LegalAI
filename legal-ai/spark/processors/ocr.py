"""OCR utilities for document processing using Tesseract."""

import os
from typing import Optional


def extract_text_from_image(image_path: str) -> str:
    """Extract text from images using Tesseract OCR.

    Args:
        image_path: Path to the image file

    Returns:
        Extracted text from the image
    """
    try:
        import pytesseract
        from PIL import Image

        # Open image
        image = Image.open(image_path)

        # Extract text
        text = pytesseract.image_to_string(image)

        return text
    except ImportError:
        # Tesseract not installed, return empty
        return ""
    except Exception:
        return ""


def extract_text_from_pdf_page(pdf_path: str, page_num: int = 0) -> str:
    """Extract text from a PDF page, using OCR if needed.

    Args:
        pdf_path: Path to the PDF file
        page_num: Page number to extract (0-indexed)

    Returns:
        Extracted text from the PDF page
    """
    try:
        import fitz  # PyMuPDF
        import pytesseract

        # Open PDF
        doc = fitz.open(pdf_path)
        page = doc.load_page(page_num)

        # Try to extract text directly
        text = page.get_text()

        # If no text, use OCR on rendered page
        if not text.strip():
            pix = page.get_pixmap()
            img = pix.to_pilImage()
            text = pytesseract.image_to_string(img)

        doc.close()
        return text
    except ImportError:
        return ""
    except Exception:
        return ""


def is_scanned_pdf(pdf_path: str) -> bool:
    """Check if a PDF is scanned (image-based) or has selectable text.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        True if the PDF appears to be scanned
    """
    try:
        import fitz

        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
            if len(text) > 100:  # Found enough text
                doc.close()
                return False

        doc.close()
        return len(text.strip()) == 0
    except Exception:
        return True


def preprocess_image_for_ocr(image_path: str) -> str:
    """Preprocess image for better OCR accuracy.

    Args:
        image_path: Path to the image file

    Returns:
        Path to preprocessed image (or original if preprocessing unavailable)
    """
    try:
        from PIL import Image, ImageOps

        image = Image.open(image_path)

        # Convert to grayscale
        image = ImageOps.grayscale(image)

        # Enhance contrast
        image = ImageOps.autocontrast(image)

        # Save preprocessed image
        preprocessed_path = f"{image_path}_preprocessed"
        image.save(preprocessed_path)

        return preprocessed_path
    except Exception:
        return image_path


def ocr_available() -> bool:
    """Check if OCR dependencies are available."""
    try:
        import pytesseract  # noqa: F401
        import fitz  # noqa: F401

        return True
    except ImportError:
        return False