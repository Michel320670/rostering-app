from App.database import db
from datetime import datetime

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)  
    shift_id = db.Column(db.Integer, db.ForeignKey('shift.id'), nullable=False)  
    clock_in_time = db.Column(db.DateTime, nullable=True)
    clock_out_time = db.Column(db.DateTime, nullable=True)


    staff = db.relationship('Staff', backref='attendances')

    def __init__(self, staff, shift, clock_in_time: datetime):
        self.staff_id = staff.id
        self.shift_id = shift.id
        self.clock_in_time = clock_in_time

    def record_clock_out(self, time: datetime):
        self.clock_out_time = time

    def hours_worked(self):
        """Calculate the total hours worked."""
        if self.clock_in_time and self.clock_out_time:
            delta = self.clock_out_time - self.clock_in_time
            return delta.total_seconds() / 3600  # Convert seconds to hours
        return 0

    def __repr__(self):
        return f"Attendance(id={self.id}, staff_id={self.staff_id}, shift_id={self.shift_id}, clock_in={self.clock_in_time}, clock_out={self.clock_out_time})"