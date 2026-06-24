import pandas as pd

from models.lecture import Lecture


def load_excel(file_path: str) -> list[Lecture]:

    """
    قراءة ملف Excel وتحويل كل صف إلى Lecture Object
    """

    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()
    lectures = []

    for _, row in df.iterrows():

        lecture = Lecture(
            course=str(row["المقرر"]).strip(),
            day=str(row["اليوم"]).strip(),
            start=normalize_time(row["من"]),
            end=normalize_time(row["إلى"]),
            instructor=str(row["عضو هيئة التدريس"]).strip(),
            faculty=str(row["الكلية"]).strip(),
            faculty_building=str(row["المبنى"]).strip(),
            hall_type=str(row["نوع القاعة"]).strip(),
            hall=str(row["القاعة"]).strip(),
            teaching_method=str(row["طرق التدريس"]).strip(),
        )

        lectures.append(lecture)

    return lectures

def normalize_time(value) -> str:
    """
    تحويل أي قيمة وقت إلى HH:MM
    """

    if hasattr(value, "strftime"):
        return value.strftime("%H:%M")

    value = str(value).strip()

    if len(value) >= 5:
        return value[:5]

    return value