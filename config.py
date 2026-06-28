# config.py

import os
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("USERNAME", "ahmed.hussein")
PASSWORD = os.getenv("PASSWORD", "")

BASE_URL = os.getenv("BASE_URL", "https://sismed.merit.edu.eg").rstrip("/")
BRAVE_PATH = os.getenv("BRAVE_PATH") or r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

LOGIN_URL = f"{BASE_URL}/Default.aspx"
SCHEDULE_URL = f"{BASE_URL}/UI/Modular/ModGroupSchedule.aspx"

WAIT_TIME = 30

HEADLESS = False