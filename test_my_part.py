"""Run this to check OCR and the database work on your laptop."""
import os

from PIL import Image, ImageDraw, ImageFont

import database
from ocr import read_image, read_scanned_pdf

database.DB_PATH = "test_index.db"  # do not touch the real index

image = Image.new("RGB", (900, 200), "white")
try:
    font = ImageFont.truetype("arial.ttf", 60)
except OSError:
    font = ImageFont.load_default(60)
ImageDraw.Draw(image).text((40, 60), "Name: Saif Ali", fill="black", font=font)
image.save("test_card.png")
image.save("test_scan.pdf")

text = read_image("test_card.png")
print("Image text:", text)
print("PDF text:  ", read_scanned_pdf("test_scan.pdf"))

print("New file?      ", database.needs_indexing("test_card.png"))
database.save_file("test_card.png", text)
print("Still new?     ", database.needs_indexing("test_card.png"))
found = database.find_text("saif ali")
print("Search result: ", [path for path, _ in found])

for name in ("test_card.png", "test_scan.pdf", "test_index.db"):
    os.remove(name)
