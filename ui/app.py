import tkinter as tk
from tkinter import filedialog, messagebox
import threading

from main_controller import run_scheduler


class SchedulerUI:
    def __init__(self, root):
        self.root = root
        root.title("SIS Scheduler")
        root.geometry("400x300")

        self.file_path = tk.StringVar()
        self.mode = tk.StringVar(value="register")

        tk.Label(root, text="Excel File").pack()
        tk.Entry(root, textvariable=self.file_path, width=40).pack()
        tk.Button(root, text="Browse", command=self.browse).pack(pady=5)

        tk.Label(root, text="Operation").pack(pady=5)

        tk.Radiobutton(root, text="Register", variable=self.mode, value="register").pack()
        tk.Radiobutton(root, text="Delete", variable=self.mode, value="delete").pack()
        tk.Radiobutton(root, text="Update", variable=self.mode, value="update").pack()

        tk.Button(root, text="Start", bg="green", fg="white", command=self.start).pack(pady=20)

    def browse(self):
        file = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        self.file_path.set(file)

    def start(self):
        if not self.file_path.get():
            messagebox.showerror("Error", "Please select Excel file")
            return

        threading.Thread(
            target=run_scheduler,
            args=(self.file_path.get(), self.mode.get()),
            daemon=True
        ).start()

        messagebox.showinfo("Running", "Process started")


if __name__ == "__main__":
    root = tk.Tk()
    SchedulerUI(root)
    root.mainloop()