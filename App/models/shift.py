from App.database import db

class Shift(db.Model):
    __tablename__ = 'shift'
    id = db.Column(db.Integer, primary_key=True)
    shift_id = db.Column(db.Integer, nullable=False, unique=True)
    date = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.String(20), nullable=False)
    end_time = db.Column(db.String(20), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=True)  

    def assign_staff(self, staff):
        """Assign a staff member to this shift."""
        self.staff_id = staff.id

    def __repr__(self):
        return f"Shift(id={self.id}, shift_id={self.shift_id}, date={self.date})"