from App.database import db
from .user import User
from datetime import datetime

class Staff(User):
    __tablename__ = 'staff'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    role = db.Column(db.String(20), nullable=False)
    shifts = db.relationship('Shift', backref='staff', lazy=True)  

    __mapper_args__ = {
        'polymorphic_identity': 'staff',
    }

    def __init__(self, username, password, role):
        super().__init__(username, password)
        self.role = role

    def assign_shift(self, shift):
        self.shifts.append(shift)

    def time_in(self, shift, time: datetime):
        from .attendance import Attendance
        return Attendance(self, shift, clock_in_time=time)

    def time_out(self, attendance, time: datetime):
        attendance.record_clock_out(time)
        return attendance

    def view_roster(self):
        return self.shifts

    def __repr__(self):
        return f"Staff(id={self.id}, role={self.role})"


