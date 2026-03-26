from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Student
class Student(db.Model):
    prn = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(100))
    year = db.Column(db.Integer)
    branch = db.Column(db.String(50))
    cgpa = db.Column(db.Float)
    address = db.Column(db.String(200))
    contact = db.Column(db.String(15))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    resume = db.Column(db.String(200))

    github = db.Column(db.String(100))
    linkedin = db.Column(db.String(100))
    instagram = db.Column(db.String(100))
    youtube = db.Column(db.String(100))

    applications = db.relationship('Application', backref='student', lazy=True)


# Company
class Company(db.Model):
    company_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    year_established = db.Column(db.Integer)
    tax_id = db.Column(db.String(50))
    address = db.Column(db.String(200))
    contact = db.Column(db.String(15))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    website = db.Column(db.String(100))
    linkedin = db.Column(db.String(100))
    approval_status = db.Column(db.String(20), default="Pending")

    drives = db.relationship('PlacementDrive', backref='company', lazy=True)


# Placement Drive
class PlacementDrive(db.Model):
    drive_id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'))

    job_title = db.Column(db.String(100))
    job_description = db.Column(db.Text)
    eligibility_criteria = db.Column(db.String(100))
    min_cgpa = db.Column(db.Float)
    salary = db.Column(db.String(50))
    location = db.Column(db.String(100))
    deadline = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Pending")

    applications = db.relationship('Application', backref='drive', lazy=True)


# Applications
class Application(db.Model):
    application_id = db.Column(db.Integer, primary_key=True)

    student_prn = db.Column(db.String(20), db.ForeignKey('student.prn'))
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.drive_id'))

    application_date = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Applied")


# Admin
class Admin(db.Model):
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))