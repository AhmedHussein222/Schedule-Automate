from selenium.webdriver.common.by import By

from selenium.webdriver.support import expected_conditions as EC

import config 

from core.logger import logger

from core.waits import get_wait


def login(driver):

    wait = get_wait(driver)

    logger.info("Opening Login Page")

    driver.get(config.LOGIN_URL)

    wait.until(
        EC.visibility_of_element_located(
            (By.ID, "txtUsername")
        )
    ).send_keys(config.USERNAME)

    driver.find_element(
        By.ID,
        "txtPassword"
    ).send_keys(config.PASSWORD)
    driver.find_element(
        By.ID,
        "btnEnter"
    ).click()

    logger.info("Waiting account selector")

    wait.until(
        EC.element_to_be_clickable(
            (By.ID, "popAccountSelect_btnSelectAccount")
        )
    ).click()

    logger.info("Login Success")
    
    driver.find_element( By.ID, "ctl00_lnkAr" ).click()