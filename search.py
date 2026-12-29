"""Keyword search and file opening (Sufyan)."""
import os
import subprocess
import sys

import database  # Saif's file: we use database.find_text(keyword)

# Only these file types may be opened from the search results
SUPPORTED = (".jpg", ".jpeg", ".png", ".pdf", ".txt", ".docx")


def make_preview(text, keyword, width=40):
    """Cut out a short piece of text around the first match."""
    clean = " ".join(text.split())  # remove extra spaces and new lines
    wanted = " ".join(keyword.split()).casefold()  # casefold ignores capitals
    position = max(clean.casefold().find(wanted), 0)
    start = max(position - width, 0)
    end = position + len(wanted) + width
    before = "..." if start > 0 else ""
    after = "..." if end < len(clean) else ""
    return before + clean[start:end] + after


def search(keyword, drive=None):
    """Return a list of results. If drive is given, show only files inside it."""
    keyword = keyword.strip()
    if not keyword:
        return []

    results = []
    for path, text in database.find_text(keyword):
        if drive:
            folder = os.path.normcase(os.path.join(drive, ""))  # ends with a slash
            if not os.path.normcase(path).startswith(folder):
                continue
        if not os.path.exists(path):  # skip files deleted after indexing
            continue
        results.append({
            "name": os.path.basename(path),
            "path": path,
            "preview": make_preview(text, keyword),
        })
    return results


def open_file(path):
    """Open the file with the default program. Returns True if it worked."""
    if not os.path.isfile(path) or not path.lower().endswith(SUPPORTED):
        return False
    try:
        if sys.platform == "win32":
            os.startfile(path)
        else:
            command = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([command, path])
        return True
    except OSError:
        return False
