# core/browser.py

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def create_driver():
    options = Options()
    options.binary_location = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

    # ⭐ حاول الاتصال بمتصفح مفتوح
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

    try:
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        print("🟢 Connected to existing Brave window")
        return driver

    except Exception:
        print("🟡 No existing browser, opening new one")

        # fallback → افتح متصفح جديد
        options = Options()
        options.binary_location = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        input("🔵 Press Enter after logging in to the system...")
        return driver
create_driver()
