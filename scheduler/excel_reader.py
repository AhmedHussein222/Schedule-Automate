import pandas as pd

from models.lecture import DeleteLecture, Lecture


def load_excel(file_path: str) -> list[Lecture]:

    """
    قراءة ملف Excel وتحويل كل صف إلى Lecture Object
    """

    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()
    lectures = []

    def get_val(series, key, default=""):
        if key in series.index:
            return series[key]
        return default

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


def load_delete_lectures(file_path: str) -> list[DeleteLecture]:
    """
    قراءة ملف Excel وتحويل كل صف إلى DeleteLecture Object
    """

    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()
    lectures = []

    def get_val(series, key, default=""):
        if key in series.index:
            return series[key]
        return default

    for _, row in df.iterrows():
        lecture = DeleteLecture(
            day=str(get_val(row, "اليوم", "")).strip(),
            start=normalize_time(get_val(row, "من", "")),
            end=normalize_time(get_val(row, "إلى", "")),
            course=str(get_val(row, "المقرر", "")).strip(),
            instructor=str(get_val(row, "عضو هيئة التدريس", "")).strip(),
            faculty=str(get_val(row, "الكلية", "")).strip(),
            hall=str(get_val(row, "القاعة", "")).strip(),
            teaching_method=str(get_val(row, "طرق التدريس", "")).strip(),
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