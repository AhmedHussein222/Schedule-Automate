from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from webdriver_manager.chrome import ChromeDriverManager

import config


def create_driver():
    import config

    options = Options()

    options.binary_location = config.BRAVE_PATH

    options.add_argument("--start-maximized")

    options.add_argument("--disable-notifications")

    options.add_argument("--disable-popup-blocking")

    if config.HEADLESS:

        options.add_argument("--headless=new")

    driver = webdriver.Chrome(
        service=Service(
            ChromeDriverManager().install()
        ),
        options=options,
    )

    driver.implicitly_wait(3)

    return driver