"""
FILE: rag/chunker.py
PURPOSE: RAG step 2 - CHUNK. Cuts long page text into small overlapping pieces.

Why chunk? An embedding represents the meaning of one piece of text. A whole page
mixes many ideas, so small chunks give more precise search results. Neighbouring
chunks overlap a little so a sentence cut at the border is not lost.
"""
import re

CHUNK_SIZE = 1000  # target characters per chunk
OVERLAP = 150      # characters shared between two neighbouring chunks


def _clean(text):
    text = re.sub(r"[ \t]+", " ", text)       # many spaces -> one space
    text = re.sub(r"\n{3,}", "\n\n", text)    # many blank lines -> one blank line
    return text.strip()


def chunk_text(text, size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text into chunks of about `size` characters. Returns a list of strings."""
    text = _clean(text)
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Try to cut at a sentence end or line break in the second half of the window
            half = start + size // 2
            cut = max(text.rfind(". ", half, end), text.rfind("\n", half, end))
            if cut == -1:
                cut = text.rfind(" ", half, end)  # otherwise cut at a space
            if cut != -1:
                end = cut + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        # Step forward but keep `overlap` characters; always make progress
        start = max(end - overlap, start + 1)
    return chunks
