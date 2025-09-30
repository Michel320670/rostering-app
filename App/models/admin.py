from App.database import db
from .user import User 
from .staff import Staff
from .shift import Shift
from .attendance import Attendance
from .report import Report
from typing import List

class Admin(User):
    __tablename__ = 'admin'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'admin',
    }

    def __init__(self, username, password):
        super().__init__(username, password)

    def schedule_shift(self, staff: Staff, shift: "Shift"):
        staff.assign_shift(shift)
        shift.assign_staff(staff)

    def view_report(self, week: int, attendances: List["Attendance"]):
        report = Report(week)
        report.generate(attendances)
        return report
