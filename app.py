from flask import Flask, render_template, request, redirect, session
from models import db, Student, Company, Admin

app = Flask(__name__)
app.secret_key = ""

# DB config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()

# Home
@app.route('/')
def home():
    return redirect('/login')


# Student Register
@app.route('/student_register', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        prn = request.form['prn']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        # Check if already exists
        existing = Student.query.filter_by(prn=prn).first()
        if existing:
            return "Student already exists"

        new_student = Student(
            prn=prn,
            name=name,
            email=email,
            password=password
        )

        db.session.add(new_student)
        db.session.commit()

        return redirect('/login')

    return render_template('student_register.html')


# Company Register
@app.route('/company_register', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        new_company = Company(
            name=name,
            email=email,
            password=password,
            approval_status="Pending"
        )

        db.session.add(new_company)
        db.session.commit()

        return "Registered! Wait for admin approval."

    return render_template('register_company.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Admin
        admin = Admin.query.filter_by(username=email, password=password).first()
        if admin:
            session['user_type'] = 'admin'
            session['user_id'] = admin.admin_id
            return redirect('/admin_dashboard')

        # Student
        student = Student.query.filter_by(email=email, password=password).first()
        if student:
            session['user_type'] = 'student'
            session['user_id'] = student.prn
            return redirect('/student_dashboard')

        # Compamy
        company = Company.query.filter_by(email=email, password=password).first()
        if company:
            if company.approval_status != "Approved":
                return "Your company is not approved yet"

            session['user_type'] = 'company'
            session['user_id'] = company.company_id
            return redirect('/company_dashboard')

        return "Invalid credentials"

    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# Dashboard
@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('user_type') != 'admin':
        return redirect('/login')
    return "Admin Dashboard"


@app.route('/student_dashboard')
def student_dashboard():
    if session.get('user_type') != 'student':
        return redirect('/login')
    return "Student Dashboard"


@app.route('/company_dashboard')
def company_dashboard():
    if session.get('user_type') != 'company':
        return redirect('/login')
    return "Company Dashboard"


if __name__ == '__main__':
    app.run(debug=True)