import os
EXTENSIONS = (".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png")
SKIP = {"windows", "program files", "program files (x86)", "programdata",
        "$recycle.bin", "system volume information", "appdata",
        "node_modules", ".git"}


def scan_files(drive):
    """Return the paths of all PDF, DOCX and TXT files under drive."""
    if len(drive) == 2 and drive[1] == ":":   # "D:" -> "D:\"
        drive += os.sep
    paths = []
    for folder, subfolders, files in os.walk(drive):   # unreadable folders are skipped
        subfolders[:] = [d for d in subfolders if d.lower() not in SKIP]
        for name in files:
            if name.lower().endswith(EXTENSIONS) and not name.startswith("~$"):
                paths.append(os.path.join(folder, name))
    return paths


if __name__ == "__main__":
    found = scan_files(input("Folder or drive: "))
    print(len(found), "files")
    print("\n".join(found[:20]))
