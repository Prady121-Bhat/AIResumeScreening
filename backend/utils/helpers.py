"""
Security and file validation utilities.
"""
import os
import re
import uuid
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage

ALLOWED_EXTENSIONS = {"pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def allowed_file(filename: str) -> bool:
    """Check if file extension is in the allowed set."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def safe_filename(filename: str) -> str:
    """
    Generate a secure, unique filename.
    Strips path traversal characters and appends a UUID prefix.
    """
    name = secure_filename(filename)
    unique_prefix = uuid.uuid4().hex[:8]
    return f"{unique_prefix}_{name}"


def validate_upload(file: FileStorage) -> tuple[bool, str]:
    """
    Validate an uploaded file for security.

    Returns:
        (is_valid, error_message)
    """
    if not file or not file.filename:
        return False, "No file provided"

    if not allowed_file(file.filename):
        return False, "Only PDF files are accepted"

    # Check magic bytes — PDF starts with %PDF
    header = file.read(4)
    file.seek(0)  # reset stream
    if header != b"%PDF":
        return False, "File does not appear to be a valid PDF"

    return True, ""


def sanitize_text(text: str) -> str:
    """Remove null bytes and control characters from text."""
    # Remove null bytes
    text = text.replace("\x00", "")
    # Remove other control characters except newline/tab
    text = re.sub(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return text


def ensure_upload_dir(upload_folder: str) -> None:
    """Create upload directory if it doesn't exist."""
    os.makedirs(upload_folder, exist_ok=True)
