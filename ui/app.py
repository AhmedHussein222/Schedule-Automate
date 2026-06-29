import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page



from main_controller import run_scheduler

app = None
driver = create_driver()
login(driver)
open_schedule_page(driver)

class SchedulerUI:
    def __init__(self, root):
        self.root = root
        root.title("SIS Scheduler")
        root.geometry("700x480")
        root.minsize(640, 420)
        root.configure(bg="#f4f7fb")

        self.file_path = tk.StringVar()
        self.mode = tk.StringVar(value="register")

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", background="#f4f7fb", foreground="#111827", font=("Segoe UI", 18, "bold"))
        style.configure("Accent.TButton", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#1d4ed8"), ("pressed", "#1e40af")])

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=24, style="Card.TFrame")
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="SIS Scheduler", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, text="اختر الملف وحدد نوع العملية", foreground="#6b7280", font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 16))

        ttk.Label(main, text="ملف Excel", foreground="#374151").pack(anchor="w")
        picker = ttk.Frame(main)
        picker.pack(fill="x", pady=(6, 12))
        ttk.Entry(picker, textvariable=self.file_path, width=50).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(picker, text="استعراض", command=self.browse, style="Accent.TButton").pack(side="right")

        ttk.Label(main, text="نوع العملية", foreground="#374151").pack(anchor="w", pady=(6, 6))
        options = ttk.Frame(main)
        options.pack(anchor="w")
        ttk.Radiobutton(options, text="Register", variable=self.mode, value="register").grid(row=0, column=0, padx=(0, 12), pady=4)
        ttk.Radiobutton(options, text="Delete", variable=self.mode, value="delete").grid(row=0, column=1, padx=12, pady=4)
        ttk.Radiobutton(options, text="Update", variable=self.mode, value="update").grid(row=0, column=2, padx=12, pady=4)

        ttk.Button(main, text="بدء التشغيل", command=self.start, style="Accent.TButton").pack(pady=(20, 0))

    def browse(self):
        file = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if file:
            self.file_path.set(file)
            

    def start(self):
        if not self.file_path.get():
            messagebox.showerror("Error", "Please select Excel file")
            return

        threading.Thread(
            target=run_scheduler,
            args=(self.file_path.get(), self.mode.get() , driver),
            daemon=True
        ).start()

        messagebox.showinfo("Running", "Process started")

def create_app(root=None):
    global app
    if root is None:
        root = tk.Tk()
    app = SchedulerUI(root)
    return app
if __name__ == "__main__":
    root = tk.Tk()
    create_app(root)
    root.mainloop()