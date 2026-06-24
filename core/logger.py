import logging
import os

LOG_DIR = "logs"

os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("SIS")

logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler = logging.FileHandler(
    "logs/scheduler.log",
    encoding="utf-8"
)

file_handler.setFormatter(formatter)

console = logging.StreamHandler()

console.setFormatter(formatter)

logger.addHandler(file_handler)

logger.addHandler(console)