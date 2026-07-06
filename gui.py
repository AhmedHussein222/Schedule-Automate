import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from main_controller import run_scheduler


app = None


def should_continue_after_run(answer):
    if answer is None:
        return False

    normalized = str(answer).strip().lower()
    positive = {"y", "yes", "نعم", "ن", "true", "1"}
    negative = {"n", "no", "لا", "ل", "false", "0", ""}

    if normalized in positive:
        return True
    if normalized in negative:
        return False
    return False


class SchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SIS Scheduler Automation")
        self.root.geometry("900x620")
        self.root.minsize(820, 560)
        self.root.configure(bg="#f4f7fb")

        self.file_path = ""
        self.running = False
        self.thread = None

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f4f7fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", background="#f4f7fb", foreground="#111827", font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", background="#f4f7fb", foreground="#6b7280", font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#ffffff", foreground="#374151", font=("Segoe UI", 10, "bold"))
        style.configure("Hint.TLabel", background="#ffffff", foreground="#6b7280", font=("Segoe UI", 9))
        style.configure("Status.TLabel", background="#ffffff", foreground="#2563eb", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#1d4ed8"), ("pressed", "#1e40af")])
        style.configure("Danger.TButton", background="#ef4444", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Danger.TButton", background=[("active", "#dc2626"), ("pressed", "#b91c1c")])
        style.configure("Warning.TButton", background="#f97316", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Warning.TButton", background=[("active", "#ea580c"), ("pressed", "#c2410c")])

    def _build_ui(self):
        header = ttk.Frame(self.root, padding=(24, 20, 24, 10))
        header.pack(fill="x")
        ttk.Label(header, text="SIS Scheduler Automation", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="اختر ملف Excel ثم اضغط البداية لتنفيذ الجدول", style="Subtitle.TLabel").pack(anchor="w", pady=(4, 0))

        content = ttk.Frame(self.root, padding=(24, 0, 24, 24))
        content.pack(fill="both", expand=True)

        card = ttk.Frame(content, padding=18, style="Card.TFrame")
        card.pack(fill="x")

        ttk.Label(card, text="اختيار الملف", style="Section.TLabel").pack(anchor="w")
        ttk.Label(card, text="يمكنك اختيار ملف جديد في كل مرة تضغط فيها على البداية", style="Hint.TLabel").pack(anchor="w", pady=(4, 8))

        picker_row = ttk.Frame(card)
        picker_row.pack(fill="x")
        self.file_var = tk.StringVar(value="لم يتم اختيار ملف")
        self.file_entry = ttk.Entry(picker_row, textvariable=self.file_var, width=60, state="readonly")
        self.file_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.btn_file = ttk.Button(picker_row, text="استعراض", command=self.select_file, style="Accent.TButton")
        self.btn_file.pack(side="right")

        controls = ttk.Frame(card, padding=(0, 14, 0, 0))
        controls.pack(fill="x")
        self.btn_start = ttk.Button(controls, text="ابدأ", command=self.start_processing, style="Accent.TButton")
        self.btn_start.grid(row=0, column=0, padx=(0, 8))
        self.btn_stop = ttk.Button(controls, text="إيقاف", command=self.stop_processing, style="Warning.TButton")
        self.btn_stop.grid(row=0, column=1, padx=8)
        self.btn_stop.config(state="disabled")
        self.btn_end = ttk.Button(controls, text="إنهاء", command=self.end_application, style="Danger.TButton")
        self.btn_end.grid(row=0, column=2, padx=8)

        log_card = ttk.Frame(content, padding=18, style="Card.TFrame")
        log_card.pack(fill="both", expand=True, pady=(16, 0))
        ttk.Label(log_card, text="سجل العمليات", style="Section.TLabel").pack(anchor="w")
        self.status_label = ttk.Label(log_card, text="جاهز للبدء", style="Status.TLabel")
        self.status_label.pack(anchor="w", pady=(6, 6))

        self.log_box = scrolledtext.ScrolledText(log_card, wrap=tk.WORD, height=18, font=("Consolas", 10))
        self.log_box.pack(fill="both", expand=True)
        self.log_box.configure(bg="#f8fafc", borderwidth=1, relief="solid", padx=8, pady=8)
        self.log_box.tag_configure("info", foreground="#2563eb")
        self.log_box.tag_configure("warn", foreground="#d97706")
        self.log_box.tag_configure("error", foreground="#dc2626")
        self.log_box.tag_configure("success", foreground="#059669")

        self.log("النظام جاهز", "success")

    def _append_log(self, msg, kind="info"):
        self.log_box.insert(tk.END, msg + "\n", kind)
        self.log_box.see(tk.END)

    def log(self, msg, kind="info"):
        self.root.after(0, self._append_log, msg, kind)

    def set_status(self, msg):
        self.root.after(0, lambda: self.status_label.config(text=msg))

    def select_file(self):
        selected = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if selected:
            self.file_path = selected
            self.file_var.set(selected)
            self.log(f"تم اختيار الملف: {selected}", "success")
            self.set_status("تم اختيار الملف")
        else:
            self.log("لم يتم اختيار ملف", "warn")
        return selected

    def start_processing(self):
        if self.running:
            self.log("جاري تنفيذ عملية سابقة، يرجى الانتظار", "warn")
            return

        selected_file = self.select_file()
        if not selected_file:
            return

        self.running = True
        self.stop_flag.clear()
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.btn_end.configure(state="normal")
        self.set_status("جارٍ التنفيذ")
        self.log(f"بدء تنفيذ الجدول من: {selected_file}", "info")

        self.thread = threading.Thread(target=self._run_scheduler_worker, args=(selected_file,), daemon=True)
        self.thread.start()

    def stop_processing(self):
        """Stop the current running process"""
        if not self.running:
            return
        
        self.log("جاري إيقاف العملية...", "warn")
        self.set_status("جاري الإيقاف...")
        self.stop_flag.set()
        self.btn_stop.configure(state="disabled")

    def _run_scheduler_worker(self, selected_file):
        try:
            run_scheduler(
                selected_file,
                "register",
                stop_event=self.stop_flag,
                progress_callback=lambda message: self.root.after(0, self.log, message, "info"),
            )
            self.root.after(0, self._handle_run_finished, True, None)
        except Exception as exc:
            self.root.after(0, self._handle_run_finished, False, str(exc))

    def _handle_run_finished(self, success, error_message):
        self.running = False
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.btn_end.configure(state="normal")

        if success:
            self.set_status("انتهت العملية بنجاح")
            self.log("انتهت العملية بنجاح", "success")
            self.log("يمكنك الضغط على البداية لجدول جديد أو على الإنهاء للخروج", "info")
            if messagebox.askyesno("متابعة", "هل تريد بدء جدول آخر؟"):
                self.start_processing()
            else:
                self.log("تم إنهاء النافذة من المستخدم", "warn")
        else:
            stopped = self.stop_flag.is_set()
            if stopped:
                self.set_status("تم إيقاف العملية")
                self.log("تم إيقاف العملية من المستخدم", "warn")
            else:
                self.set_status("فشلت العملية")
                self.log(f"فشلت العملية: {error_message}", "error")
                if messagebox.askyesno("إعادة المحاولة", "هل تريد المحاولة مرة أخرى؟"):
                    self.start_processing()
                else:
                    self.log("تم إنهاء النافذة من المستخدم", "warn")

    def end_application(self):
        self.log("تم إنهاء البرنامج", "warn")
        self.root.destroy()


def create_app(root=None):
    global app
    if root is None:
        root = tk.Tk()
    app = SchedulerApp(root)
    return app


if __name__ == "__main__":
    root = tk.Tk()
    create_app(root)
    root.mainloop()