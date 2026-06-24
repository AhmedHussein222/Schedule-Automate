import tkinter as tk
from tkinter import filedialog, scrolledtext
import threading
import time

class SchedulerApp:
    file_path= ""
    def __init__(self, root):
        self.root = root
        self.root.title("SIS Scheduler Automation")
        self.root.geometry("700x500")

        # التحكم في التوقف
        self.pause_event = threading.Event()
        self.stop_event = threading.Event()
        self.pause_event.set()  # يبدأ شغال

        self.file_path = ""

        # ===== UI =====
        self.label = tk.Label(root, text="SIS Scheduler Automation", font=("Arial", 14))
        self.label.pack(pady=10)

        self.btn_file = tk.Button(root, text="اختيار ملف", command=self.load_file)
        self.btn_file.pack(pady=5)

        self.file_label = tk.Label(root, text="لم يتم اختيار ملف")
        self.file_label.pack()

        # أزرار التحكم
        frame = tk.Frame(root)
        frame.pack(pady=10)

        self.btn_start = tk.Button(frame, text="Start", command=self.start)
        self.btn_start.grid(row=0, column=0, padx=5)

        self.btn_pause = tk.Button(frame, text="Pause", command=self.pause)
        self.btn_pause.grid(row=0, column=1, padx=5)

        self.btn_resume = tk.Button(frame, text="Resume", command=self.resume)
        self.btn_resume.grid(row=0, column=2, padx=5)

        self.btn_stop = tk.Button(frame, text="Stop", command=self.stop)
        self.btn_stop.grid(row=0, column=3, padx=5)

        # log box
        self.log_box = scrolledtext.ScrolledText(root, width=80, height=20)
        self.log_box.pack(pady=10)

    # ===== وظائف =====

    def load_file(self):
        self.file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls"), ("CSV files", "*.csv")]
        )
        self.file_label.config(text=self.file_path)
        print(self.file_path)

    def log(self, msg):
        self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)

    def start(self):
        self.stop_event.clear()
        self.pause_event.set()

        thread = threading.Thread(target=self.run_automation)
        thread.start()

        self.log("Automation Started...")

    def pause(self):
        self.pause_event.clear()
        self.log("Paused")

    def resume(self):
        self.pause_event.set()
        self.log("Resumed")

    def stop(self):
        self.stop_event.set()
        self.pause_event.set()
        self.log("Stopped")

    # ===== هنا الأتمتة =====
    def run_automation(self):
        for i in range(1, 101):

            if self.stop_event.is_set():
                self.log("Process fully stopped.")
                break

            self.pause_event.wait()  # لو paused هتوقف هنا

            # 🔥 هنا تحط كود SIS الحقيقي بتاعك
            self.log(f"Processing item {i}")

            time.sleep(0.5)  # simulate work

        self.log("Done")

# تشغيل البرنامج
root = tk.Tk()
app = SchedulerApp(root)
root.mainloop()