from selenium.webdriver.support.ui import WebDriverWait

import config


def get_wait(driver):

    return WebDriverWait(
        driver,
        config.WAIT_TIME
    )