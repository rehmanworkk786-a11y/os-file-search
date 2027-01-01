"""Reads text from images and scanned PDFs (OCR)."""
import io
import os
import shutil

import pymupdf  # reads PDFs
import pytesseract
from PIL import Image, ImageOps

# On Windows, Python often cannot find Tesseract by itself.
WINDOWS_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if shutil.which("tesseract") is None and os.path.exists(WINDOWS_PATH):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_PATH


def _image_to_text(image):
    """Clean the image a little, then run OCR on it."""
    image = ImageOps.exif_transpose(image)  # fix sideways phone photos
    image = image.convert("L")              # black and white reads better
    if image.width < 1000:                  # small text reads better when bigger
        image = image.resize((image.width * 2, image.height * 2))
    return pytesseract.image_to_string(image).strip()


def read_image(path):
    """Return the text inside an image, or "" if the file cannot be read."""
    try:
        with Image.open(path) as image:
            return _image_to_text(image)
    except pytesseract.TesseractNotFoundError:
        raise  # Tesseract is not installed: we must see this error
    except Exception as error:
        print(f"Skipped image {path}: {error}")
        return ""


def read_scanned_pdf(path):
    """Turn every PDF page into a picture and read its text."""
    try:
        pages = []
        with pymupdf.open(path) as pdf:
            for page in pdf:
                picture = page.get_pixmap(dpi=200)
                with Image.open(io.BytesIO(picture.tobytes("png"))) as image:
                    pages.append(_image_to_text(image))
        return "\n".join(pages).strip()
    except pytesseract.TesseractNotFoundError:
        raise
    except Exception as error:
        print(f"Skipped PDF {path}: {error}")
        return ""
