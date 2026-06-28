import os
from tkinter import filedialog, messagebox
import tkinter as tk

from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page
from scheduler.excel_reader import load_excel
from scheduler.form_handler import fill_course, submit_lecture
from scheduler.grid_handler import select_lecture_time
from selenium.webdriver.common import by


def ask_for_excel_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="اختر ملف الجدول",
        filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
    )
    root.destroy()
    return file_path


def ask_to_continue():
    while True:
        choice = input("هل تريد تسجيل جدول آخر؟ (نعم/لا): ").strip()
        if choice.lower() in {"نعم", "yes", "y", "ن", "no", "لا", "n"}:
            return choice.lower() in {"نعم", "yes", "y", "ن"}
        print("الرجاء إدخال نعم أو لا")


def main():
    first_run = True
    driver = create_driver()
    while True:

        excel_path = ask_for_excel_file()
        if not excel_path:
            print("لم يتم اختيار ملف. البرنامج سينتهي.")
            break

        if not os.path.exists(excel_path):
            print(f"الملف غير موجود: {excel_path}")
            if not ask_to_continue():
                break
            continue

        try:
            if first_run:
                login(driver)
                open_schedule_page(driver)
                first_run = False

            
            lectures = load_excel(excel_path)
            for idx, lecture in enumerate(lectures, start=1):
                try:
                    print(f"Lecture {idx}/{len(lectures)}")
                    select_lecture_time(driver, lecture)
                    driver.find_element(by.By.ID, "ctl00_cntphmaster_btnRefresh").click()
                    fill_course(driver, lecture)
                    print("course filled")
                    input("Press Enter to submit schedule")
                    driver.find_element(by.By.ID, "ctl00_cntphmaster_SubmitSchedule").click()
                    input("Press Enter to next lecture")
                except Exception as e:
                    print(f"❌ Lecture {idx} failed:", e)
                    continue

            print("🎉 All lectures processed")
        except Exception as e:
            print("❌ An error occurred:", e)
        finally:
            print("File processed. Closing the browser.")

        if not ask_to_continue():
            break
        # driver.quit()

if __name__ == "__main__":
    main()