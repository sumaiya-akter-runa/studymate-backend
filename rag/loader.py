"""
FILE: rag/loader.py
PURPOSE: RAG step 1 - LOAD. Reads a PDF file and pulls out the text of each page.

Note: this only works for PDFs that contain real text. A scanned PDF (a photo of
a page) has no text inside, it would need OCR, which we do not support yet.
"""
from pypdf import PdfReader


def extract_pages(path):
    """
    path    : location of the PDF file on disk
    returns : list of (page_number, text) for pages that have text. Page numbers start at 1.
    raises  : ValueError with a friendly message if the PDF cannot be read
    """
    try:
        reader = PdfReader(path)
        if reader.is_encrypted:
            # Many PDFs are "encrypted" with an empty password; try that first
            if not reader.decrypt(""):
                raise ValueError("This PDF is password protected.")
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.replace("\x00", "")  # PostgreSQL cannot store NUL characters
            if text.strip():
                pages.append((number, text))
        return pages
    except ValueError:
        raise
    except Exception:
        raise ValueError("Could not read this PDF. The file may be damaged.")
