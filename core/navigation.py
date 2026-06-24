from selenium.webdriver.common.by import By

from selenium.webdriver.support import expected_conditions as EC

import config

from core.waits import get_wait

from core.logger import logger


def open_schedule_page(driver):

    wait = get_wait(driver)

    logger.info("Opening Schedule Page")

    driver.get(config.SCHEDULE_URL)
    
    driver.get("https://sismed.merit.edu.eg/UI/Modular/ModGroupSchedule.aspx")
    print(driver.current_url,"current url")
    wait.until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    logger.info("Schedule Page Loaded")