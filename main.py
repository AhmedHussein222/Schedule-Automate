from scheduler.form_handler import fill_course, submit_lecture
from selenium.webdriver.common import by
from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page
from scheduler.excel_reader import load_excel
from scheduler.grid_handler import select_lecture_time
from gui import app

def main():

    # app.mainloop()
    # print(app.file_path)
    # input("Press Enter to quit...")

    # إنشاء المتصفح
    driver = create_driver()

    try:

        # تسجيل الدخول
        login(driver)

        # فتح صفحة الجدول
        open_schedule_page(driver)

        # قراءة ملف Excel
        lectures = load_excel("data/Schedule.xlsx")
        for idx, lecture in enumerate(lectures, start=1):
            try:
                print(f" lectures length: {len(lectures)}")
                print(lectures)
                select_lecture_time(driver, lecture)
                driver.find_element(by.By.ID, "ctl00_cntphmaster_btnRefresh" ).click()
                input("Press Enter to select lecture time")
                fill_course(driver, lecture)
                print("course filled") #########################################################################################
                input("Press Enter to submit schedule")
                driver.find_element(by.By.ID, "ctl00_cntphmaster_SubmitSchedule" ).click()
                input("Press Enter to next lecture")

            except Exception as e:
                print(f"❌ Lecture {idx} failed:", e)
                continue   # ⭐ يكمل على اللي بعدها
        print("🎉 All lectures processed")

    finally:

        input("Press Enter to quit...")




if __name__ == "__main__":
    main()