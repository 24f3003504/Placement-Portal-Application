from flask import Flask, render_template, request, redirect, session
from models import db, Student, Company, Admin , PlacementDrive , Application

app = Flask(__name__)
app.secret_key = "sakshi@330"

# DB config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()

    #Admin Login
    admin_made=Admin.query.filter_by(username="Sakshi").first()

    if not admin_made:
        admin = Admin(username="Sakshi", password="sakshi@330")
        db.session.add(admin)
        db.session.commit()

# Force browser to never cache pages
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

# Home
@app.route('/')
def home():
    return redirect('/login')

#Admin
@app.route('/admin_dashboard')
def admin_dashboard():
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_jobs = PlacementDrive.query.count()
    total_applications = Application.query.count()

    recent_companies = Company.query.order_by(Company.company_id.desc()).limit(5).all()
    recent_jobs = PlacementDrive.query.order_by(PlacementDrive.drive_id.desc()).limit(5).all()
    recent_applications = Application.query.order_by(Application.application_id.desc()).limit(5).all()

    return render_template('admin/admin_dashboard.html',
                           total_students=total_students,
                           total_companies=total_companies,
                           total_jobs=total_jobs,
                           total_applications=total_applications,
                           recent_companies=recent_companies,
                           recent_jobs=recent_jobs,
                           recent_applications=recent_applications)

#Admin - Company 
@app.route('/admin/companies')
def view_companies():
    companies = Company.query.all()
    return render_template('admin/admin_companies.html', companies=companies)

@app.route('/admin/company/approve/<int:id>', methods=["POST"])
def approve_company(id):
    company = Company.query.get(id)
    company.approval_status = "Approved"
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/company/reject/<int:id>', methods=["POST"])
def reject_company(id):
    company = Company.query.get(id)
    company.approval_status = "Rejected"
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/company/blacklist/<int:id>', methods=["POST"])
def blacklist_company(id):
    company = Company.query.get(id)
    company.is_active = False
    company.approval_status="Blacklisted"
    db.session.commit()
    return redirect('/admin/companies')

#Admin - Company - PlacementDrives
@app.route('/admin/jobs')
def view_jobs():
    jobs = PlacementDrive.query.all()
    return render_template('admin/admin_jobs.html', jobs=jobs)

@app.route('/admin/job/approve/<int:id>')
def approve_job(id):
    job = PlacementDrive.query.get(id)
    job.approval_status = "Approved"
    db.session.commit()
    return redirect('/admin/jobs')

@app.route('/admin/job/reject/<int:id>')
def reject_job(id):
    job = PlacementDrive.query.get(id)
    job.approval_status = "Rejected"
    db.session.commit()
    return redirect('/admin/jobs')

#Admin - Student
@app.route('/admin/students', methods=['GET', 'POST'])
def view_students():
    search = request.form.get('search')

    if search:
        students = Student.query.filter(
            (Student.name.like(f"%{search}%")) |
            (Student.email.like(f"%{search}%")) |
            (Student.contact.like(f"%{search}%"))
        ).all()
    else:
        students = Student.query.all()

    return render_template('admin/admin_students.html', students=students)

@app.route('/admin/student/blacklist/<int:id>', methods=['POST'])
def blacklist_student(id):
    student = Student.query.get(id)
    student.is_active = False
    db.session.commit()
    return redirect('/admin/students')

@app.route('/admin/student/unblacklist/<int:id>', methods=['POST'])
def unblacklist_student(id):
    student = Student.query.get(id)
    student.is_active = True
    db.session.commit()
    return redirect('/admin/students')

#Admin - Student - Application
@app.route('/admin/applications')
def view_applications():
    applications = Application.query.all()
    return render_template('admin/admin_applications.html', applications=applications)

# Student Register
@app.route('/student_register', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        prn = request.form['prn']
        name = request.form['name']
        year = request.form.get('year')
        branch = request.form.get('branch')
        address = request.form.get('address')
        contact = request.form.get('contact')
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if already exists
        existing = Student.query.filter_by(prn=prn).first()
        if existing:
            return "Student already exists"

        new_student = Student(
            prn=prn,
            name=name,
            year=year,
            branch=branch,
            address=address,
            contact=contact,
            email=email,
            password=password
        )

        db.session.add(new_student)
        db.session.commit()

        return redirect('/login')

    return render_template('student/student_register.html')


# Company Register
@app.route('/company_register', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name = request.form['name']
        year_established = request.form['year_established']
        tax_id = request.form['tax_id']
        address = request.form['address']
        contact = request.form['contact']
        email = request.form['email']
        password = request.form['password']

        new_company = Company(
            name=name,
            year_established=year_established,
            tax_id=tax_id,
            address=address,
            contact=contact,
            email=email,
            password=password,
            approval_status="Pending"
        )

        db.session.add(new_company)
        db.session.commit()

        return "Registered! Wait for admin approval."

    return redirect('/login')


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