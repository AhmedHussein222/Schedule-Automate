from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page
from scheduler.excel_reader import load_excel, load_delete_lectures
from scheduler.form_handler import fill_course, submit_lecture, delete_lecture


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

def run_scheduler(excel_path, mode, driver, progress_callback=None):
    if driver is None:
        driver = create_driver()
        login(driver)
        open_schedule_page(driver)

    if mode == "delete":
        lectures = load_delete_lectures(excel_path)
    else:
        lectures = load_excel(excel_path)

    for index, lecture in enumerate(lectures, start=1):
        if progress_callback:
            progress_callback(f"جاري معالجة {index}/{len(lectures)}: {getattr(lecture, 'course', lecture)}")

        if mode == "register":
            fill_course(driver, lecture)
            submit_lecture(driver)

        elif mode == "delete":
            delete_lecture(driver, lecture)

        elif mode == "update":
            update_lecture(driver, lecture)

    if progress_callback:
        progress_callback("انتهت جميع المحاضرات")

    # driver.quit()