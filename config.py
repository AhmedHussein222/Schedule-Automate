# config.py

import os
from dotenv import load_dotenv

load_dotenv()

USERNAME = "ahmed.hussein"
PASSWORD = os.getenv("PASSWORD")

BASE_URL = os.getenv("BASE_URL")

BRAVE_PATH = os.getenv("BRAVE_PATH")

LOGIN_URL = BASE_URL + "/Default.aspx"
SCHEDULE_URL = BASE_URL + "/UI/Modular/ModGroupSchedule.aspx"

WAIT_TIME = 30

HEADLESS = False