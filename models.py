from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


# Admin
class Admin(db.Model, UserMixin):
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))

    def get_id(self):
        return f"admin_{self.admin_id}"
    
    @property
    def role(self):
        return "admin"

# Student
class Student(db.Model, UserMixin):
    prn = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    year = db.Column(db.Integer)
    branch = db.Column(db.String(50))
    cgpa = db.Column(db.Float)
    address = db.Column(db.String(200))
    contact = db.Column(db.Integer)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    skills = db.Column(db.String(200))
    resume_file = db.Column(db.String(100))

    applications = db.relationship('Application', backref='student', lazy=True)

    def get_id(self):
        return f"student_{self.prn}"
    
    @property
    def role(self):
        return "student"


# Company
class Company(db.Model, UserMixin):
    company_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    year_established = db.Column(db.Integer)
    address = db.Column(db.String(200))
    contact = db.Column(db.String(15))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    website = db.Column(db.String(100))
    linkedin = db.Column(db.String(100))
    approval_status = db.Column(db.String(20), default="Pending")
    is_active = db.Column(db.Boolean, default=True)

    drives = db.relationship('PlacementDrive', backref='company', lazy=True)

    def get_id(self):
        return f"company_{self.company_id}"
    
    @property
    def role(self):
        return "company"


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

