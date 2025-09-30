import click, pytest, sys
from flask.cli import with_appcontext, AppGroup

from App.database import db, get_migrate
from App.models import User, Admin, Staff, Shift, Attendance, Report
from App.main import create_app
from App.controllers import ( create_user, get_all_users_json, get_all_users, initialize )


# This commands file allow you to create convenient CLI commands for testing controllers

app = create_app()
migrate = get_migrate(app)

# This command creates and initializes the database
@app.cli.command("init", help="Creates and initializes the database")
def init():
    initialize()
    admin1 = Admin(username="admin", password="adminpass")

    staff1 = Staff(username="staff", password="staffpass", role="employee")
    staff2 = Staff(username="john", password="johnpass", role="employee")
    staff3 = Staff(username="boby", password="bobypass", role="manager")

    shift1 = Shift(shift_id=1, date="2024-10-01", start_time="09:00", end_time="17:00")
    shift2 = Shift(shift_id=2, date="2024-10-02", start_time="10:00", end_time="18:00")
    shift3 = Shift(shift_id=3, date="2024-10-03", start_time="08:00", end_time="16:00")

    db.session.add_all([admin1, staff1, staff2, staff3, shift1, shift2, shift3])
    db.session.commit()

    print('database intialized')


@app.cli.command("create_shift" , help="Create a new shift")
@click.argument("shift_id", default=4, type=int)
@click.argument("date", default="2024-10-01")
@click.argument("start_time", default="09:00")
@click.argument("end_time", default="17:00")
def create_shift(shift_id, date, start_time, end_time):
    if Shift.query.filter_by(shift_id=shift_id).first():
        print(f"Shift with ID '{shift_id}' already exists.")
        return
    shift = Shift(shift_id=shift_id, date=date, start_time=start_time, end_time=end_time)
    db.session.add(shift)
    db.session.commit()
    print(f"Shift {shift_id} created for date {date} from {start_time} to {end_time}.")


@app.cli.command("schedule_shift" , help="Assign a shift to a staff member")
@click.argument("staff_username", default="staff")
@click.argument("shift_id", default=1, type=int)
def schedule_shift(staff_username, shift_id):
    staff = Staff.query.filter_by(username=staff_username).first()
    shift = Shift.query.filter_by(shift_id=shift_id).first()
    if not staff:
        print(f"Staff with username '{staff_username}' not found.")
        return
    if not shift:
        print(f"Shift with ID '{shift_id}' not found.")
        return
    admin = Admin.query.first()  # Assuming the first admin is scheduling the shift
    admin.schedule_shift(staff, shift)
    db.session.commit()
    print(f"Shift {shift_id} scheduled for staff {staff_username}.")


@app.cli.command("view_roster" , help="View all shifts and their assigned staff")
def view_roster():
    shifts = Shift.query.all()
    for shift in shifts:
        staff_name = shift.staff.username if shift.staff else "Unassigned"
        print(f"Shift ID: {shift.shift_id}, Date: {shift.date}, Start: {shift.start_time}, End: {shift.end_time}, Staff: {staff_name}")


@app.cli.command("time_in" , help="Record clock-in time for a staff member")
@click.argument("staff_username", default="staff")
@click.argument("shift_id", default=1, type=int)
def time_in(staff_username, shift_id):
    from datetime import datetime
    staff = Staff.query.filter_by(username=staff_username).first()
    shift = Shift.query.filter_by(shift_id=shift_id).first()
    if not staff:
        print(f"Staff with username '{staff_username}' not found.")
        return
    if not shift:
        print(f"Shift with ID '{shift_id}' not found.")
        return

    active_attendance = Attendance.query.filter_by(
        staff_id=staff.id,
        clock_out_time=None
    ).first()

    if active_attendance:
        print(f"Staff '{staff_username}' is already clocked in for shift ID '{active_attendance.shift_id}'. Please clock out before clocking in for another shift.")
        return


    attendance = staff.clock_in(shift, datetime.now())
    db.session.add(attendance)
    db.session.commit()
    print(f"Staff {staff_username} clocked in for shift {shift_id} at {attendance.clock_in_time}.")


@app.cli.command("time_out", help="Record clock-out time for a staff member")
@click.argument("staff_username", default="staff")
@click.argument("shift_id", default=1, type=int)
def time_out(staff_username, shift_id):
    from datetime import datetime
    staff = Staff.query.filter_by(username=staff_username).first()
    shift = Shift.query.filter_by(shift_id=shift_id).first()
    if not staff:
        print(f"Staff with username '{staff_username}' not found.")
        return
    if not shift:
        print(f"Shift with ID '{shift_id}' not found.")
        return

    attendance = Attendance.query.filter_by(
        staff_id=staff.id,
        shift_id=shift.id,
        clock_out_time=None
    ).first()

    if not attendance:
        print(f"No active clock-in record found for staff '{staff_username}' on shift ID '{shift_id}'.")
        return

    attendance.record_clock_out(datetime.now())
    db.session.commit()
    print(f"Staff {staff.username} clocked out for shift {shift_id} at {attendance.clock_out_time}.")


@app.cli.command("view_report", help="Generate and view attendance report for a specific week")
@click.argument("week", default=1, type=int)
def view_report(week):
    attendances = Attendance.query.all()
    admin = Admin.query.first()  # Assuming the first admin is viewing the report
    report = admin.view_report(week, attendances)
    print(report)


'''
User Commands
'''

# Commands can be organized using groups

# create a group, it would be the first argument of the comand
# eg : flask user <command>
user_cli = AppGroup('user', help='User object commands') 

# Then define the command and any parameters and annotate it with the group (@)
@user_cli.command("create", help="Creates a user")
@click.argument("username", default="rob")
@click.argument("password", default="robpass")
def create_user_command(username, password):
    create_user(username, password)
    print(f'{username} created!')

# this command will be : flask user create bob bobpass

@user_cli.command("list", help="Lists users in the database")
@click.argument("format", default="string")
def list_user_command(format):
    if format == 'string':
        print(get_all_users())
    else:
        print(get_all_users_json())

app.cli.add_command(user_cli) # add the group to the cli

'''
Test Commands
'''

test = AppGroup('test', help='Testing commands') 

@test.command("user", help="Run User tests")
@click.argument("type", default="all")
def user_tests_command(type):
    if type == "unit":
        sys.exit(pytest.main(["-k", "UserUnitTests"]))
    elif type == "int":
        sys.exit(pytest.main(["-k", "UserIntegrationTests"]))
    else:
        sys.exit(pytest.main(["-k", "App"]))
    

app.cli.add_command(test)