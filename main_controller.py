from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page
from scheduler.excel_reader import load_excel, load_delete_lectures
from scheduler.form_handler import fill_course, submit_lecture ,  delete_lecture, update_lecture
from scheduler.grid_handler import select_lecture_time
from selenium.webdriver.common import by


def should_continue(user_input):
    if user_input is None:
        return False

    normalized = str(user_input).strip().lower()
    positive_answers = {"y", "yes", "نعم", "ن", "true", "1"}
    negative_answers = {"n", "no", "لا", "ل", "false", "0", ""}

    if normalized in positive_answers:
        return True
    if normalized in negative_answers:
        return False
    return normalized in positive_answers

def run_scheduler(excel_path, mode, driver, progress_callback=None, approval_callback=None, completion_callback=None):
    # if driver is None:
    #     driver = create_driver()
    #     login(driver)
    #     open_schedule_page(driver)

    if mode == "delete":
        lectures = load_delete_lectures(excel_path)
    else:
        lectures = load_excel(excel_path)

    for index, lecture in enumerate(lectures, start=1):
        if progress_callback:
            progress_callback(f"جاري معالجة {index}/{len(lectures)}: {getattr(lecture, 'course', lecture)}")

        if mode == "register":

            try:
                print(f"Lecture {index}/{len(lectures)}")
                select_lecture_time(driver, lecture)
                driver.find_element(by.By.ID, "ctl00_cntphmaster_btnRefresh").click()
                fill_course(driver, lecture)
                print("course filled")
                if approval_callback:
                    approval_callback(lecture)
                driver.find_element(by.By.ID, "ctl00_cntphmaster_SubmitSchedule").click()
                if progress_callback:
                    progress_callback(f"تم حفظ المحاضرة {index}/{len(lectures)}", needs_approval=False)
                driver.wait.until(
                    lambda d: d.execute_script(
                        "return !Sys.WebForms.PageRequestManager.getInstance().get_isInAsyncPostBack();"
                    )
                )
            except Exception as e:
                print(f"❌ Lecture {index} failed:", e)
                continue


        elif mode == "delete":
            delete_lecture(driver, lecture)

        elif mode == "update":
            update_lecture(driver, lecture)

    if progress_callback:
        progress_callback("انتهت جميع المحاضرات", needs_approval=False)
    if completion_callback:
        completion_callback()

    # driver.quit()