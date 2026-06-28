from dataclasses import dataclass

@dataclass
class Lecture:
    course: str
    day: str
    start: str
    end: str
    instructor: str
    faculty: str
    faculty_building: str
    hall_type: str
    hall: str
    teaching_method: str

@dataclass
class DeleteLecture:
    day: str
    start: str
    end: str
    course: str = ""
    instructor: str = ""
    faculty: str = ""
    hall: str = ""
    teaching_method: str = ""
