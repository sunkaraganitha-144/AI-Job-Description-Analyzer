"""Utilities for extracting text from uploaded PDF resumes."""

from io import BytesIO

from pypdf import PdfReader


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Return readable text from a PDF supplied as bytes."""
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as error:
        raise ValueError(
            "The PDF could not be read. Please upload a valid, unencrypted PDF."
        ) from error

    extracted_text = "\n".join(pages).strip()
    if not extracted_text:
        raise ValueError(
            "No text was found in this PDF. If it is a scanned document, "
            "run OCR on it first and upload the searchable PDF."
        )

    return extracted_text
