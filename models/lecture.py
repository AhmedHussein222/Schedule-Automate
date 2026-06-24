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