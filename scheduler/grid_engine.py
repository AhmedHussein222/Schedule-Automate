DAY_MAP = {
    "السبت": "Saturday",
    "الاحد": "Sunday",
    "الأحد": "Sunday",
    "الاثنين": "Monday",
    "الإثنين": "Monday",
    "الثلاثاء": "Tuesday",
    "الاربعاء": "Wedensday",
    "الأربعاء": "Wedensday",
    "الخميس": "Thursday",
    "الجمعة": "Friday",
}


TIME_ROWS = {
    "08:00": 2,
    "08:30": 3,
    "09:00": 4,
    "09:30": 5,
    "10:00": 6,
    "10:30": 7,
    "11:00": 8,
    "11:30": 9,
    "12:00": 10,
    "12:30": 11,
    "13:00": 12,
    "13:30": 13,
    "14:00": 14,
    "14:30": 15,
    "15:00": 16,
    "15:30": 17,
    "16:00": 18,
    "16:30": 19,
    "17:00": 20,
    "17:30": 21,
}
def generate_checkbox_ids(day: str, start: str, end: str) -> list[str]:

    day = DAY_MAP[day]

    start_row = TIME_ROWS[start]
    end_row = TIME_ROWS[end]

    ids = []

    for row in range(start_row, end_row):
        ids.append(
            f"ctl00_cntphmaster_grdScheduleCourses_ctl{row:02d}_{day}"
        )

    return ids