"""PDF text extraction using PyMuPDF (fitz)."""
from __future__ import annotations

import fitz  # PyMuPDF


def extract_text(pdf_path: str, max_pages: int = 60) -> str:
    """Return concatenated text from all pages of the PDF.

    Raises ValueError if no text could be extracted (e.g. scanned image PDF),
    so the pipeline can surface a friendly error.
    """
    doc = fitz.open(pdf_path)
    try:
        pages = []
        page_count = min(len(doc), max_pages)
        for i in range(page_count):
            text = doc.load_page(i).get_text("text") or ""
            if text.strip():
                pages.append(f"--- Page {i + 1} ---\n{text.strip()}")
        full = "\n\n".join(pages).strip()
        if not full:
            raise ValueError(
                "No selectable text found in the PDF. It may be a scanned image; "
                "text extraction is not supported for this file."
            )
        return full
    finally:
        doc.close()
