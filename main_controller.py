from core.browser import create_driver
from core.login import login
from core.navigation import open_schedule_page
from scheduler.excel_reader import load_excel
from scheduler.form_handler import fill_course, submit_lecture


def run_scheduler(excel_path, mode):
    driver = create_driver()
    login(driver)
    open_schedule_page(driver)

    lectures = load_excel(excel_path)

    for lecture in lectures:
        if mode == "register":
            fill_course(driver, lecture)
            submit_lecture(driver)

        elif mode == "delete":
            delete_lecture(driver, lecture)

        elif mode == "update":
            update_lecture(driver, lecture)

    driver.quit()