from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from core.waits import get_wait
from scheduler.grid_engine import generate_checkbox_ids


def select_lecture_time(driver, lecture):

    wait = get_wait(driver)

    ids = generate_checkbox_ids(
        lecture.day,
        lecture.start,
        lecture.end
    )

    for checkbox_id in ids:

        checkbox = wait.until(
            EC.element_to_be_clickable((By.ID, checkbox_id))
        )

        driver.execute_script(
            "arguments[0].click();",
            checkbox
        )