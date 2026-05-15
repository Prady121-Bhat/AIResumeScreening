"""
PDF text extraction service.
Uses pdfplumber for reliable text extraction from uploaded PDF resumes.
"""
import io
import pdfplumber
from werkzeug.datastructures import FileStorage


def extract_resume_text(file: FileStorage) -> str:
    """
    Extract raw text from a PDF file object.

    Args:
        file: Werkzeug FileStorage object (from Flask request.files)

    Returns:
        Extracted text as a string (original case preserved).
    """
    text_parts = []

    # Read file bytes so we can seek — pdfplumber needs a seekable stream
    file_bytes = file.read()
    file_stream = io.BytesIO(file_bytes)

    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text_parts.append(extracted)

    return "\n".join(text_parts)
