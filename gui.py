"""Window and drive selection (Abdul Rehman)."""
import os
import queue
import string
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from database import needs_indexing, save_file
from extractor import read_document
from ocr import read_image
from scanner import scan_files
from search import open_file, search


def get_drives():
    """Find drives such as C:\\ and D:\\ on Windows."""
    return [f"{letter}:\\" for letter in string.ascii_uppercase
            if os.path.exists(f"{letter}:\\")]


def index_drive(drive, report):
    """Ask the scanner for files, then read and save new or changed ones."""
    failed = 0
    for path in scan_files(drive):
        report(path)
        try:
            if needs_indexing(path):
                if path.lower().endswith((".jpg", ".jpeg", ".png")):
                    text = read_image(path)
                else:
                    text = read_document(path)
                save_file(path, text)
        except Exception:
            failed += 1  # one bad file must not stop the search
    return failed


class App:
    def __init__(self, root):
        self.root = root
        self.messages = queue.Queue()  # background thread -> window
        root.title("Content-Based File Search")
        root.geometry("900x500")

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Drive:").pack(side="left")
        drives = get_drives()
        self.drive = ttk.Combobox(top, values=drives, width=6, state="readonly")
        if drives:
            self.drive.current(0)
        self.drive.pack(side="left", padx=5)
        ttk.Label(top, text="Keyword:").pack(side="left")
        self.keyword = ttk.Entry(top)
        self.keyword.pack(side="left", fill="x", expand=True, padx=5)
        self.keyword.bind("<Return>", lambda event: self.start())
        self.button = ttk.Button(top, text="Search", command=self.start)
        self.button.pack(side="left")

        self.status = ttk.Label(root, text="Ready", padding=10)
        self.status.pack(side="bottom", fill="x")

        self.tree = ttk.Treeview(root, columns=("name", "path", "preview"), show="headings")
        self.tree.heading("name", text="File name")
        self.tree.heading("path", text="Location")
        self.tree.heading("preview", text="Matching text")
        self.tree.column("name", width=150)
        self.tree.column("path", width=350)
        self.tree.column("preview", width=350)
        self.tree.pack(fill="both", expand=True, padx=10)
        self.tree.bind("<Double-1>", self.open_selected)

    def start(self):
        drive = self.drive.get()
        keyword = self.keyword.get().strip()
        if str(self.button["state"]) == "disabled":
            return  # a search is already running
        if not drive or not keyword:
            messagebox.showwarning("Missing input", "Select a drive and type a keyword.")
            return
        self.tree.delete(*self.tree.get_children())
        self.button["state"] = "disabled"
        threading.Thread(target=self.work, args=(drive, keyword), daemon=True).start()
        self.check_messages()

    def work(self, drive, keyword):
        """Runs in the background so the window does not freeze."""
        try:
            failed = index_drive(drive, lambda path: self.messages.put(("progress", path)))
            self.messages.put(("done", (search(keyword, drive), failed)))
        except Exception as error:
            self.messages.put(("error", str(error)))

    def check_messages(self):
        while not self.messages.empty():
            kind, data = self.messages.get()
            if kind == "progress":
                self.status["text"] = "Checking: " + data[:110]
                continue
            self.button["state"] = "normal"
            if kind == "error":
                self.status["text"] = "Search failed."
                messagebox.showerror("Error", data)
            else:
                results, failed = data
                for item in results:
                    self.tree.insert("", "end",
                                     values=(item["name"], item["path"], item["preview"]))
                self.status["text"] = f"{len(results)} file(s) found, {failed} could not be read."
            return
        self.root.after(100, self.check_messages)

    def open_selected(self, event):
        selected = self.tree.selection()
        if selected and not open_file(self.tree.set(selected[0], "path")):
            messagebox.showerror("Error", "Could not open the file.")


def run():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    run()
