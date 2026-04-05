import os
from datetime import date
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, session, send_from_directory, flash
from flask_login import LoginManager,login_user,logout_user, login_required, current_user
from models import db, Student, Company, Admin , PlacementDrive , Application

app = Flask(__name__)
app.secret_key = "sakshi@330"

#File Upload
app.config['UPLOAD_FOLDER'] = 'static/resumes'
app.config['MAX_CONTENT_LENGTH'] = 10*1024*1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# DB config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()

    #Admin Login
    admin_made=Admin.query.filter_by(username="sakshi@admin.com").first()

    if not admin_made:
        admin = Admin(username="sakshi@admin.com", password="sakshi@330")
        db.session.add(admin)
        db.session.commit()

#Flask Login 
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    role, uid = user_id.split('_') 
    
    if role == 'admin':
        return Admin.query.get(int(uid))
    elif role == 'student':
        return Student.query.get(int(uid))
    elif role == 'company':
        return Company.query.get(int(uid))
    return None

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
@login_required
def admin_dashboard():

    if current_user.role != 'admin':
        return "Unauthorized", 403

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
@app.route('/admin/companies', methods=['GET', 'POST'])
@login_required
def view_companies():
    search = request.form.get('search')

    if search:
        companies = Company.query.filter(
            (Company.name.like(f"%{search}%")) |
            (Company.email.like(f"%{search}%"))
        ).all()
    else:
        companies = Company.query.all()

    return render_template('admin/admin_companies.html', companies=companies)

@app.route('/admin/company/approve/<int:id>', methods=["POST"])
@login_required
def approve_company(id):
    company = Company.query.get(id)
    company.approval_status = "Approved"
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/company/reject/<int:id>', methods=["POST"])
@login_required
def reject_company(id):
    company = Company.query.get(id)
    company.approval_status = "Rejected"
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/company/blacklist/<int:id>', methods=["POST"])
@login_required
def blacklist_company(id):
    company = Company.query.get(id)
    company.is_active = False
    company.approval_status="Blacklisted"
    db.session.commit()
    return redirect('/admin/companies')

#Admin - Company - PlacementDrives
@app.route('/admin/jobs')
@login_required
def view_jobs():
    jobs = PlacementDrive.query.all()
    return render_template('admin/admin_jobs.html', jobs=jobs)

@app.route('/admin/job/approve/<int:id>')
@login_required
def approve_job(id):
    job = PlacementDrive.query.get(id)
    job.status = "Approved"
    db.session.commit()
    return redirect('/admin/jobs')

@app.route('/admin/job/reject/<int:id>')
@login_required
def reject_job(id):
    job = PlacementDrive.query.get(id)
    job.status = "Rejected"
    db.session.commit()
    return redirect('/admin/jobs')

#Admin - Student
@app.route('/admin/students', methods=['GET', 'POST'])
@login_required
def view_students():
    search = request.form.get('search')

    if search:
        students = Student.query.filter(
            (Student.name.like(f"%{search}%")) |
            (Student.prn.like(f"%{search}%")) |
            (Student.contact.like(f"%{search}%"))
        ).all()
    else:
        students = Student.query.all()

    return render_template('admin/admin_students.html', students=students)

@app.route('/admin/student/blacklist/<int:id>', methods=['POST'])
@login_required
def blacklist_student(id):
    student = Student.query.get(id)
    student.is_active = False
    db.session.commit()
    return redirect('/admin/students')

@app.route('/admin/student/unblacklist/<int:id>', methods=['POST'])
@login_required
def unblacklist_student(id):
    student = Student.query.get(id)
    student.is_active = True
    db.session.commit()
    return redirect('/admin/students')

#Admin - Student - Application
@app.route('/admin/applications')
@login_required
def view_applications():
    applications = Application.query.all()
    return render_template('admin/admin_applications.html', applications=applications)

#Company
@app.route('/company_dashboard')
@login_required
def company_dashboard():
    if current_user.role != 'company':
        return "Unauthorized", 403
    
    my_drives = PlacementDrive.query.filter_by(company_id=current_user.company_id).all()

    return render_template('company/company_dashboard.html', company=current_user, drives=my_drives)

# Company - Register
@app.route('/company_register', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name = request.form['name']
        year_established = request.form['year_established']
        address = request.form['address']
        contact = request.form['contact']
        email = request.form['email']
        password = request.form['password']

        existing_company = Company.query.filter_by(email=email).first()
        if existing_company:
            return "Error: A company with this email already exists. Please login.", 400

        new_company = Company(
            name=name,
            year_established=year_established,
            address=address,
            contact=contact,
            email=email,
            password=password,
            approval_status="Pending"
        )

        db.session.add(new_company)
        db.session.commit()

        return "Registered! Wait for admin approval."

    return render_template('company/company_register.html')

#Company - Create Drive
@app.route('/company/create_job', methods=['POST'])
@login_required
def create_job():
    if current_user.role != 'company':
        return "Unauthorized Access", 403

    if current_user.approval_status != "Approved":
        return "Your company is not approved to create placement drives.", 403
    
    job_title = request.form.get('job_title')
    job_description = request.form.get('job_description')
    eligibility_criteria = request.form.get('eligibility_criteria')
    min_cgpa = float(request.form.get('min_cgpa', 0.0))
    salary = request.form.get('salary')
    location = request.form.get('location')
    deadline = request.form.get('deadline')
    
    if min_cgpa < 0.0 or min_cgpa > 10.0:
        return "Error: Minimum CGPA must be between 0 and 10.", 400

    new_drive = PlacementDrive(
        company_id=current_user.company_id,
        job_title=job_title,
        job_description=job_description,
        eligibility_criteria=eligibility_criteria,
        min_cgpa=float(min_cgpa) if min_cgpa else 0.0,
        salary=salary,
        location=location,
        deadline=deadline,
        status="Pending"
    )
    
    db.session.add(new_drive)
    db.session.commit()
    
    return redirect('/company_dashboard')

# Company - View Applications
@app.route('/company/job/<int:drive_id>/applications')
@login_required
def view_job_applications(drive_id):
    if current_user.role != 'company':
        return "Unauthorized", 403
    
    drive = PlacementDrive.query.filter_by(drive_id=drive_id, company_id=current_user.company_id).first()
    if not drive:
        return "Job not found or unauthorized access.", 404
  
    applications = Application.query.filter_by(drive_id=drive_id).all()
    
    return render_template('company/view_applications.html', drive=drive, applications=applications)

# Company - Update Application Status
@app.route('/company/application/<int:app_id>/update', methods=['POST'])
@login_required
def update_application_status(app_id):
    if current_user.role != 'company':
        return "Unauthorized", 403
        
    application = Application.query.get(app_id)
    if not application:
        return "Application not found", 404
        
    if application.drive.company_id != current_user.company_id:
        return "Unauthorized", 403
        
    new_status = request.form.get('status')
    application.status = new_status
    db.session.commit()
    
    return redirect(f'/company/job/{application.drive_id}/applications')

#Company - Job Status
@app.route('/company/job/<int:drive_id>/toggle', methods=['POST'])
@login_required
def toggle_job_status(drive_id):
    if current_user.role != 'company':
        return "Unauthorized", 403
        
    drive = PlacementDrive.query.filter_by(drive_id=drive_id, company_id=current_user.company_id).first()
    if drive:
        if drive.status == "Approved":
            drive.status = "Closed"
        elif drive.status == "Closed":
            drive.status = "Approved"
        db.session.commit()
        
    return redirect('/company_dashboard') 

#Company - Resume View
@app.route('/download/<filename>')
@login_required
def download_resume(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

#Student 
@app.route('/student_dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return "Unauthorized", 403

    search_query = request.args.get('search', '')

    if search_query:
        available_jobs = PlacementDrive.query.join(Company).filter(
            PlacementDrive.status == 'Approved',
            (PlacementDrive.job_title.like(f"%{search_query}%")) |
            (Company.name.like(f"%{search_query}%")) |
            (PlacementDrive.eligibility_criteria.like(f"%{search_query}%"))
        ).all()
    else:
        available_jobs = PlacementDrive.query.filter_by(status='Approved').all()

    my_applications = Application.query.filter_by(student_prn=current_user.prn).all()
    applied_drive_ids = [app.drive_id for app in my_applications]

    return render_template('student/student_dashboard.html', 
                           student=current_user, 
                           available_jobs=available_jobs, 
                           my_applications=my_applications, 
                           applied_drive_ids=applied_drive_ids,
                           search_query=search_query)

# Student Register
@app.route('/student_register', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        prn = request.form['prn']
        name = request.form['name']
        year = request.form.get('year')
        branch = request.form.get('branch')
        skills = request.form.get('skills')
        resume = request.files.get('resume')
        address = request.form.get('address')
        contact = request.form.get('contact')
        email = request.form.get('email')
        password = request.form.get('password')
        resume_file = None
        
        if resume and resume_file != '':
            resume_file = f'{prn}_{secure_filename(resume.filename)}'
            resume.save(os.path.join(app.config['UPLOAD_FOLDER'], resume_file))            

        # Check if already exists
        existing = Student.query.filter_by(prn=prn).first()
        if existing:
            return "Student already exists"

        new_student = Student(
            prn=prn,
            name=name,
            year=year,
            branch=branch,
            skills=skills,
            resume_file=resume_file,
            address=address,
            contact=contact,
            email=email,
            password=password
        )

        db.session.add(new_student)
        db.session.commit()

        return redirect('/login')

    return render_template('student/student_register.html')

#Student - Profile
@app.route('/student/profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    if current_user.role != 'student':
        return "Unauthorized", 403

    if request.method == 'POST':
        # Update
        current_user.cgpa = request.form.get('cgpa')
        current_user.skills = request.form.get('skills')
        current_user.address = request.form.get('address')
        current_user.contact = request.form.get('contact')
        
        # Handle resume update
        resume = request.files.get('resume')
        if resume and resume.filename != '':
            if current_user.resume_file:
                old_file_path = os.path.join(app.config['UPLOAD_FOLDER'], current_user.resume_file)

                if os.path.exists(old_file_path):
                    os.remove(old_file_path)

            resume_filename = f"{current_user.prn}_{secure_filename(resume.filename)}"
            resume.save(os.path.join(app.config['UPLOAD_FOLDER'], resume_filename))
            current_user.resume_file = resume_filename

        db.session.commit()
        return redirect('/student_dashboard')

    return render_template('student/student_profile.html', student=current_user)

# Student - Job
@app.route('/apply/<int:drive_id>', methods=['POST'])
@login_required
def apply_job(drive_id):
    if current_user.role != 'student':
        return "Unauthorized", 403
  
    existing_app = Application.query.filter_by(student_prn=current_user.prn, drive_id=drive_id).first()
    if existing_app:
        return "You have already applied to this job."

    new_app = Application(
        student_prn=current_user.prn,
        drive_id=drive_id,
        application_date=str(date.today()),
        status="Applied"
    )
    db.session.add(new_app)
    db.session.commit()
    
    return redirect('/student_dashboard')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Admin
        admin = Admin.query.filter_by(username=email, password=password).first()
        if admin:
            login_user(admin)
            return redirect('/admin_dashboard')

        # Student
        student = Student.query.filter_by(email=email, password=password).first()
        if student:
            login_user(student)
            return redirect('/student_dashboard')

        # Compamy
        company = Company.query.filter_by(email=email, password=password).first()
        if company:
            if company.approval_status != "Approved":
                return "Your company is not approved yet"

            login_user(company)
            return redirect('/company_dashboard')

        return "Invalid credentials"

    return render_template('login.html')


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')



if __name__ == '__main__':
    app.run(debug=True)