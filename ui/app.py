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

class SchedulerUI:
    def __init__(self, root):
        self.root = root
        root.title("SIS Scheduler")
        root.geometry("700x480")
        root.minsize(640, 420)
        root.configure(bg="#f4f7fb")

        self.file_path = tk.StringVar()
        self.mode = tk.StringVar(value="register")
        self.driver = None
        self.stop_flag = threading.Event()
        self.processing = False

        self._setup_style()
        self._build_ui()
        self.driver = create_driver()
        login(self.driver)
        open_schedule_page(self.driver)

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
        style.configure("Warning.TButton", background="#f97316", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Warning.TButton", background=[("active", "#ea580c"), ("pressed", "#c2410c")])

    def _build_ui(self):
        self.step_event = threading.Event()

        main = ttk.Frame(self.root, padding=24, style="Card.TFrame")
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="SIS Scheduler", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, text="اختر الملف وحدد نوع العملية", foreground="#6b7280", font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 16))

        ttk.Label(main, text="ملف Excel", foreground="#374151").pack(anchor="w")
        picker = ttk.Frame(main)
        picker.pack(fill="x", pady=(6, 12))
        self.file_entry = ttk.Entry(picker, textvariable=self.file_path, width=50)
        self.file_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.browse_button = ttk.Button(picker, text="استعراض", command=self.browse, style="Accent.TButton")
        self.browse_button.pack(side="right")

        ttk.Label(main, text="نوع العملية", foreground="#374151").pack(anchor="w", pady=(6, 6))
        options = ttk.Frame(main)
        options.pack(anchor="w")
        self.radio_buttons = []
        register_radio = ttk.Radiobutton(options, text="Register", variable=self.mode, value="register")
        register_radio.grid(row=0, column=0, padx=(0, 12), pady=4)
        self.radio_buttons.append(register_radio)
        delete_radio = ttk.Radiobutton(options, text="Delete", variable=self.mode, value="delete")
        delete_radio.grid(row=0, column=1, padx=12, pady=4)
        self.radio_buttons.append(delete_radio)
        update_radio = ttk.Radiobutton(options, text="Update", variable=self.mode, value="update")
        update_radio.grid(row=0, column=2, padx=12, pady=4)
        self.radio_buttons.append(update_radio)

        self.status_label = ttk.Label(main, text="", foreground="#334155", font=("Segoe UI", 10))
        self.status_label.pack(anchor="w", pady=(10, 0))

        button_frame = ttk.Frame(main)
        button_frame.pack(fill="x", pady=(20, 0))
        self.start_button = ttk.Button(button_frame, text="بدء التشغيل", command=self.start, style="Accent.TButton")
        self.start_button.pack(side="left", padx=(0, 8))
        self.stop_button = ttk.Button(button_frame, text="إيقاف", command=self.stop_processing, style="Warning.TButton")
        self.stop_button.pack(side="left", padx=8)
        self.stop_button.config(state="disabled")
        self.confirm_button = ttk.Button(button_frame, text="موافق على الحفظ", command=self.confirm_save, style="Accent.TButton")
        self.confirm_button.pack(side="right")
        self.confirm_button.config(state="disabled")

    def browse(self):
        file = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if file:
            self.file_path.set(file)

    def set_controls_state(self, state):
        self.file_entry.config(state=state)
        self.browse_button.config(state=state)
        for radio in self.radio_buttons:
            radio.config(state=state)
        self.start_button.config(state=state)

    def set_status(self, text):
        self.status_label.config(text=text)

    def start(self):
        if not self.file_path.get():
            messagebox.showerror("Error", "Please select Excel file")
            return

        self.set_controls_state("disabled")
        self.confirm_button.config(state="disabled")
        self.processing = True
        self.step_event.clear()
        self.set_status("جارٍ تشغيل المعالجة...")

        threading.Thread(
            target=self._run,
            args=(self.file_path.get(), self.mode.get()),
            daemon=True,
        ).start()

        messagebox.showinfo("Running", "Process started")

    def _run(self, excel_path, mode):
        try:
            if self.driver is None:
                self.driver = create_driver()
                login(self.driver)
                open_schedule_page(self.driver)

            run_scheduler(
                excel_path,
                mode,
                self.driver,
                stop_event=self.stop_flag,
                progress_callback=self.on_progress,
                approval_callback=self.wait_for_approval,
                completion_callback=self.on_complete,
            )
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.root.after(0, self.end_run)

    def on_progress(self, message, needs_approval=False):
        self.root.after(0, self._update_progress, message, needs_approval)

    def _update_progress(self, message, needs_approval):
        self.status_label.config(text=message)
        if needs_approval:
            self.confirm_button.config(state="normal")
        else:
            self.confirm_button.config(state="disabled")

    def wait_for_approval(self, lecture=None):
        self.root.after(0, self._show_approval_prompt, lecture)
        self.step_event.clear()
        self.step_event.wait()
        self.root.after(0, lambda: self.status_label.config(text="تمت الموافقة. جاري حفظ المححاضرة..."))

    def _show_approval_prompt(self, lecture):
        lecture_name = getattr(lecture, "course", None) or getattr(lecture, "name", None) or str(lecture)
        self.status_label.config(text=f"راجع البيانات ثم اضغط 'موافق على الحفظ' لمحاضرة: {lecture_name}")
        self.confirm_button.config(state="normal")

    def stop_processing(self):
        """Stop the current running process"""
        if not self.processing:
            return
        
        self.set_status("جاري إيقاف العملية...")
        self.stop_flag.set()
        self.stop_button.config(state="disabled")

    def confirm_save(self):
        if not hasattr(self, "processing") or not self.processing:
            return
        self.confirm_button.config(state="disabled")
        self.step_event.set()
        self.status_label.config(text="تمت الموافقة. جاري الانتقال للمحاضرة التالية...")

    def end_run(self):
        self.processing = False
        self.set_controls_state("normal")
        self.stop_button.config(state="disabled")
        self.confirm_button.config(state="disabled")
        stopped = self.stop_flag.is_set()
        if stopped:
            self.set_status("تم إيقاف العملية من قبل المستخدم")
        else:
            self.set_status("انتهت جميع المحاضرات.")

    def on_complete(self):
        self.root.after(0, self.end_run)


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