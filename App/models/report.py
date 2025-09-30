from App.database import db
from .attendance import Attendance
from typing import List

class Report:
    def __init__(self, week_number: int):
        self.week_number = week_number
        self.total_hours = 0.0
        self.details: List[str] = []

    def generate(self, attendances: List[Attendance]):
        self.total_hours = 0.0
        self.details = []
        for att in attendances:
            hours = att.hours_worked()
            self.total_hours += hours
            self.details.append(f"{att.staff.username}: {hours:.2f}h")
        return self

    def display(self) -> str:
        return f"Week {self.week_number} Report:\n" + "\n".join(self.details) + \
               f"\nTotal Hours: {self.total_hours:.2f}"

    def __repr__(self):
        return self.display()