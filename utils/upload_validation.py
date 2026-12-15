"""Small, dependency-free helpers for validating PDF uploads."""

MAX_PDF_BYTES = 10 * 1024 * 1024


def is_pdf_upload(filename, stream):
    """Return True for a named .pdf file whose first bytes contain the PDF signature.

    File signatures are a lightweight guard, not a full content security scan.
    """
    if not filename or not filename.lower().endswith(".pdf"):
        return False

    position = stream.tell()
    try:
        header = stream.read(5)
        return header == b"%PDF-"
    finally:
        stream.seek(position)
