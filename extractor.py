import os

from docx import Document
from pypdf import PdfReader


def read_document(path):
    """Return the text of a PDF, DOCX or TXT file, or "" if it cannot be read."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".txt":
            with open(path, encoding="utf-8", errors="ignore") as f:
                return f.read()
        if ext == ".docx":
            doc = Document(path)
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.extend(cell.text for cell in row.cells)
            return "\n".join(parts)
        if ext == ".pdf":
            text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
            if text.strip():
                return text
            from ocr import read_scanned_pdf   # Saif's file
            return read_scanned_pdf(path)
    except Exception as error:
        print(f"Could not read {path}: {error}")
    return ""


if __name__ == "__main__":
    print(read_document(input("File path: "))[:1000])
