from flask import Flask, request, redirect, url_for, session, render_template_string
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date

app = Flask(__name__)
app.secret_key = "change-this-secret-before-deployment"

def db_connect():
    return mysql.connector.connect(
        host="localhost", user="root", password="1234",
        database="placementmanagement"
    )

def query(sql, values=(), one=False, commit=False):
    db = db_connect()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute(sql, values)
        result = cur.fetchone() if one else cur.fetchall()
        if commit:
            db.commit()
        return result
    finally:
        cur.close()
        db.close()

def execute(sql, values=()):
    db = db_connect()
    cur = db.cursor()
    try:
        cur.execute(sql, values)
        db.commit()
        return cur.lastrowid
    finally:
        cur.close()
        db.close()

def student_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("student_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

def page(title, body):
    nav = ""
    if session.get("admin_id"):
        nav = """
        <a href="/admin">Dashboard</a>
        <a href="/admin/companies">Companies</a>
        <a href="/admin/jobs">Jobs</a>
        <a href="/admin/applications">Applications</a>
        <a href="/admin/interviews">Interviews</a>
        <a href="/admin/results">Results</a>
        <a href="/admin/skills">Skills</a>
        <a href="/admin/reports">Reports</a>
        <a href="/logout">Logout</a>
        """
    elif session.get("student_id"):
        nav = """
        <a href="/dashboard">Dashboard</a>
        <a href="/jobs">Find Jobs</a>
        <a href="/my-applications">My Applications</a>
        <a href="/my-interviews">Interviews</a>
        <a href="/my-skills">My Skills</a>
        <a href="/logout">Logout</a>
        """
    else:
        nav = '<a href="/login">Student Login</a><a href="/register">Register</a><a href="/admin/login">Admin Login</a>'

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
    <title>{{ title }} | Placement Portal</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    *{box-sizing:border-box}
    body{margin:0;background:#f3f6fc;font-family:Arial,sans-serif;color:#202b40}
    header{background:#172554;color:white;padding:22px 5%;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
    header h2{margin:0}
    nav{display:flex;gap:15px;flex-wrap:wrap}
    nav a{color:white;text-decoration:none;font-size:14px}
    nav a:hover{text-decoration:underline}
    main{max-width:1150px;margin:30px auto;padding:0 18px}
    .card{background:white;border-radius:12px;padding:22px;margin-bottom:20px;box-shadow:0 3px 15px #17255412}
    h1{color:#172554}h2{color:#243b68}
    input,select,textarea{width:100%;padding:11px;margin:7px 0 15px;border:1px solid #ccd5e2;border-radius:7px;font-size:14px}
    label{font-weight:bold;font-size:14px}
    button,.btn{background:#2563eb;color:white;border:0;border-radius:7px;padding:11px 17px;cursor:pointer;text-decoration:none;display:inline-block}
    button:hover,.btn:hover{background:#1d4ed8}
    .danger{background:#dc2626}
    table{width:100%;border-collapse:collapse;background:white}
    th,td{padding:12px;border-bottom:1px solid #e5eaf2;text-align:left;font-size:14px}
    th{background:#eef3ff}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:15px}
    .stat{font-size:28px;font-weight:bold;color:#2563eb;margin:8px 0}
    .muted{color:#64748b}
    .message{padding:12px;background:#e0f2fe;border-radius:7px;margin-bottom:15px}
    .error{background:#fee2e2}
    .inline{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
    .inline input,.inline select{flex:1;min-width:130px}
    .check{width:auto;margin-right:8px}
    @media(max-width:600px){header{align-items:flex-start}nav{gap:10px}table{font-size:12px}}
    </style>
    </head>
    <body>
    <header><h2>🎓 Placement Portal</h2><nav>{{ nav|safe }}</nav></header>
    <main><h1>{{ title }}</h1>{{ body|safe }}</main>
    </body></html>
    """, title=title, nav=nav, body=body)

def message_box(msg, error=False):
    if not msg:
        return ""
    cls = "message error" if error else "message"
    return f'<div class="{cls}">{msg}</div>'

@app.route("/")
def home():
    return page("Student Placement Management System", """
    <div class="card">
    <h2>Welcome to the Student Placement Portal</h2>
    <p>Manage student profiles, company recruitment, job applications and placement activities.</p>
    <a class="btn" href="/register">Student Registration</a>
    <a class="btn" href="/login">Student Login</a>
    <a class="btn" href="/admin/login">Admin Portal</a>
    </div>
    """)

@app.route("/register", methods=["GET","POST"])
def register():
    msg = ""
    departments = query("SELECT * FROM departments ORDER BY department_name")
    if request.method == "POST":
        try:
            d = request.form
            sid = execute("""
                INSERT INTO students
                (roll_number,student_name,email,phone,gender,date_of_birth,
                 department_id,graduation_year,semester,cgpa,active_backlogs)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                d["roll_number"],d["student_name"],d["email"],
                d.get("phone") or None,d.get("gender") or None,
                d.get("date_of_birth") or None,int(d["department_id"]),
                int(d["graduation_year"]),
                int(d["semester"]) if d.get("semester") else None,
                float(d["cgpa"]),int(d.get("active_backlogs",0))
            ))
            execute("INSERT INTO student_accounts(student_id,password_hash) VALUES(%s,%s)",
                    (sid,generate_password_hash(d["password"])))
            msg = "Registration successful. You can now login."
        except Exception as e:
            msg = "Registration failed: " + str(e)

    options = "".join(f'<option value="{x["department_id"]}">{x["department_name"]}</option>' for x in departments)
    body = message_box(msg) + f"""
    <div class="card"><form method="POST">
    <label>Roll Number</label><input name="roll_number" required>
    <label>Full Name</label><input name="student_name" required>
    <label>Email</label><input type="email" name="email" required>
    <label>Phone</label><input name="phone">
    <label>Gender</label><select name="gender"><option value="">Select</option><option>Male</option><option>Female</option><option>Other</option></select>
    <label>Date of Birth</label><input type="date" name="date_of_birth">
    <label>Department</label><select name="department_id" required>{options}</select>
    <label>Graduation Year</label><input type="number" name="graduation_year" min="2020" max="2100" required>
    <label>Semester</label><input type="number" name="semester" min="1" max="12">
    <label>CGPA</label><input type="number" name="cgpa" min="0" max="10" step=".01" required>
    <label>Active Backlogs</label><input type="number" name="active_backlogs" min="0" value="0" required>
    <label>Password</label><input type="password" name="password" minlength="8" required>
    <button>Register</button></form></div>"""
    return page("Student Registration",body)

@app.route("/login", methods=["GET","POST"])
def login():
    msg = ""
    if request.method == "POST":
        s = query("""
            SELECT s.student_id,s.student_name,a.password_hash
            FROM students s JOIN student_accounts a ON s.student_id=a.student_id
            WHERE s.email=%s
        """,(request.form["email"],),one=True)
        if s and check_password_hash(s["password_hash"],request.form["password"]):
            session.clear()
            session["student_id"] = s["student_id"]
            session["student_name"] = s["student_name"]
            return redirect("/dashboard")
        msg = "Invalid email or password."
    return page("Student Login",message_box(msg,True)+"""
    <div class="card"><form method="POST">
    <label>Email</label><input type="email" name="email" required>
    <label>Password</label><input type="password" name="password" required>
    <button>Login</button></form></div>""")

@app.route("/dashboard")
@student_required
def dashboard():
    sid = session["student_id"]
    s = query("""
        SELECT s.*,d.department_name FROM students s
        JOIN departments d ON s.department_id=d.department_id
        WHERE s.student_id=%s
    """,(sid,),one=True)
    apps = query("SELECT COUNT(*) n FROM applications WHERE student_id=%s",(sid,),one=True)["n"]
    body = f"""
    <div class="grid">
    <div class="card"><h3>My Applications</h3><div class="stat">{apps}</div></div>
    <div class="card"><h3>CGPA</h3><div class="stat">{s['cgpa']}</div></div>
    <div class="card"><h3>Graduation</h3><div class="stat">{s['graduation_year']}</div></div>
    </div>
    <div class="card"><h2>Welcome, {s['student_name']}</h2>
    <p><b>Roll Number:</b> {s['roll_number']}</p>
    <p><b>Email:</b> {s['email']}</p><p><b>Department:</b> {s['department_name']}</p>
    <p><b>Active Backlogs:</b> {s['active_backlogs']}</p>
    <a class="btn" href="/jobs">Explore Jobs</a>
    <a class="btn" href="/my-applications">Track Applications</a></div>
    """
    return page("Student Dashboard",body)

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    msg = ""
    if request.method == "POST":
        a = query("SELECT * FROM admin_accounts WHERE username=%s",
                  (request.form["username"],),one=True)
        if a and check_password_hash(a["password_hash"],request.form["password"]):
            session.clear()
            session["admin_id"] = a["admin_id"]
            session["admin_username"] = a["username"]
            return redirect("/admin")
        msg = "Invalid admin credentials."
    return page("Admin Login",message_box(msg,True)+"""
    <div class="card"><form method="POST">
    <label>Username</label><input name="username" required>
    <label>Password</label><input type="password" name="password" required>
    <button>Admin Login</button></form></div>""")

@app.route("/admin")
@admin_required
def admin():
    students = query("SELECT COUNT(*) n FROM students",one=True)["n"]
    companies = query("SELECT COUNT(*) n FROM companies",one=True)["n"]
    jobs = query("SELECT COUNT(*) n FROM job_postings",one=True)["n"]
    applications = query("SELECT COUNT(*) n FROM applications",one=True)["n"]
    placed = query("SELECT COUNT(*) n FROM placement_results WHERE final_status='Selected'",one=True)["n"]
    return page("Admin Dashboard",f"""
    <div class="grid">
    <div class="card">Total Students<div class="stat">{students}</div></div>
    <div class="card">Companies<div class="stat">{companies}</div></div>
    <div class="card">Job Postings<div class="stat">{jobs}</div></div>
    <div class="card">Applications<div class="stat">{applications}</div></div>
    <div class="card">Selected Students<div class="stat">{placed}</div></div>
    </div><div class="card"><h2>Placement Administration</h2>
    <p>Use the navigation menu to manage recruitment activities, interviews, results and reports.</p></div>
    """)

@app.route("/admin/companies", methods=["GET","POST"])
@admin_required
def companies():
    msg = ""
    if request.method == "POST":
        try:
            execute("""INSERT INTO companies(company_name,industry,website,contact_email,location)
            VALUES(%s,%s,%s,%s,%s)""",(
                request.form["company_name"],request.form.get("industry") or None,
                request.form.get("website") or None,request.form.get("contact_email") or None,
                request.form.get("location") or None))
            msg = "Company added successfully."
        except Exception as e:
            msg = str(e)
    rows = query("SELECT * FROM companies ORDER BY company_id DESC")
    body = message_box(msg)+"""
    <div class="card"><h2>Add Company</h2><form method="POST">
    <label>Company Name</label><input name="company_name" required>
    <label>Industry</label><input name="industry">
    <label>Website</label><input name="website">
    <label>Contact Email</label><input type="email" name="contact_email">
    <label>Location</label><input name="location">
    <button>Add Company</button></form></div><div class="card"><h2>Companies</h2><table><tr><th>Name</th><th>Industry</th><th>Location</th><th>Email</th></tr>"""
    for x in rows:
        body += f"<tr><td>{x['company_name']}</td><td>{x['industry'] or ''}</td><td>{x['location'] or ''}</td><td>{x['contact_email'] or ''}</td></tr>"
    body += "</table></div>"
    return page("Company Management",body)

@app.route("/admin/jobs", methods=["GET","POST"])
@admin_required
def admin_jobs():
    msg = ""
    companies = query("SELECT * FROM companies ORDER BY company_name")
    departments = query("SELECT * FROM departments ORDER BY department_name")
    if request.method == "POST":
        try:
            d = request.form
            jid = execute("""
                INSERT INTO job_postings
                (company_id,job_title,job_description,job_location,employment_type,
                 package_lpa,minimum_cgpa,maximum_backlogs,application_deadline,job_status)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,'Open')
            """,(
                int(d["company_id"]),d["job_title"],d.get("job_description") or None,
                d.get("job_location") or None,d["employment_type"],
                float(d["package_lpa"]) if d.get("package_lpa") else None,
                float(d["minimum_cgpa"]),int(d["maximum_backlogs"]),
                d.get("application_deadline") or None))
            for dep in request.form.getlist("departments"):
                execute("INSERT INTO job_eligible_departments(job_id,department_id) VALUES(%s,%s)",(jid,int(dep)))
            msg = "Job posted successfully."
        except Exception as e:
            msg = "Job posting error: " + str(e)
    company_options = "".join(f'<option value="{c["company_id"]}">{c["company_name"]}</option>' for c in companies)
    dep_options = "".join(f'<label><input class="check" type="checkbox" name="departments" value="{d["department_id"]}">{d["department_name"]}</label><br>' for d in departments)
    rows = query("""SELECT j.*,c.company_name FROM job_postings j
                    JOIN companies c ON c.company_id=j.company_id ORDER BY j.job_id DESC""")
    body = message_box(msg)+f"""
    <div class="card"><h2>Post a Job</h2><form method="POST">
    <label>Company</label><select name="company_id" required>{company_options}</select>
    <label>Job Title</label><input name="job_title" required>
    <label>Description</label><textarea name="job_description"></textarea>
    <label>Location</label><input name="job_location">
    <label>Employment Type</label><select name="employment_type"><option>Full-time</option><option>Internship</option><option>Part-time</option></select>
    <label>Package (LPA)</label><input type="number" step=".01" name="package_lpa">
    <label>Minimum CGPA</label><input type="number" step=".01" min="0" max="10" name="minimum_cgpa" value="0" required>
    <label>Maximum Backlogs</label><input type="number" min="0" name="maximum_backlogs" value="0" required>
    <label>Application Deadline</label><input type="date" name="application_deadline">
    <label>Eligible Departments (leave blank for all departments)</label>{dep_options}
    <br><button>Publish Job</button></form></div><div class="card"><h2>All Jobs</h2><table><tr><th>Job</th><th>Company</th><th>Package</th><th>CGPA</th><th>Status</th></tr>"""
    for j in rows:
        body += f"<tr><td>{j['job_title']}</td><td>{j['company_name']}</td><td>{j['package_lpa'] or 'N/A'}</td><td>{j['minimum_cgpa']}</td><td>{j['job_status']}</td></tr>"
    body += "</table></div>"
    return page("Job Posting Management",body)

@app.route("/jobs")
@student_required
def jobs():
    sid = session["student_id"]
    s = query("SELECT * FROM students WHERE student_id=%s",(sid,),one=True)
    rows = query("""
        SELECT j.*,c.company_name FROM job_postings j
        JOIN companies c ON c.company_id=j.company_id
        WHERE j.job_status='Open'
        AND (j.application_deadline IS NULL OR j.application_deadline >= CURDATE())
        AND j.minimum_cgpa <= %s AND j.maximum_backlogs >= %s
        AND (NOT EXISTS (SELECT 1 FROM job_eligible_departments e WHERE e.job_id=j.job_id)
             OR EXISTS (SELECT 1 FROM job_eligible_departments e WHERE e.job_id=j.job_id AND e.department_id=%s))
        ORDER BY j.posted_at DESC
    """,(s["cgpa"],s["active_backlogs"],s["department_id"]))
    body = ""
    for j in rows:
        body += f"""<div class="card"><h2>{j['job_title']}</h2><p><b>{j['company_name']}</b></p>
        <p>{j['job_description'] or ''}</p><p>Package: {j['package_lpa'] or 'Not specified'} LPA | Location: {j['job_location'] or 'Not specified'}</p>
        <p>Type: {j['employment_type']} | Minimum CGPA: {j['minimum_cgpa']} | Deadline: {j['application_deadline'] or 'Not specified'}</p>
        <form method="POST" action="/apply/{j['job_id']}"><button>Apply Now</button></form></div>"""
    if not rows:
        body = '<div class="card">No eligible open jobs are currently available.</div>'
    return page("Available Jobs",body)

@app.route("/apply/<int:job_id>",methods=["POST"])
@student_required
def apply(job_id):
    sid = session["student_id"]
    try:
        j = query("SELECT * FROM job_postings WHERE job_id=%s AND job_status='Open'",(job_id,),one=True)
        s = query("SELECT * FROM students WHERE student_id=%s",(sid,),one=True)
        if not j or s["cgpa"] < j["minimum_cgpa"] or s["active_backlogs"] > j["maximum_backlogs"]:
            return page("Application",'<div class="card">You are not eligible for this job.</div>')
        if j["application_deadline"] and j["application_deadline"] < date.today():
            return page("Application",'<div class="card">Application deadline has passed.</div>')
        eligible = query("SELECT department_id FROM job_eligible_departments WHERE job_id=%s",(job_id,))
        if eligible and s["department_id"] not in [x["department_id"] for x in eligible]:
            return page("Application",'<div class="card">Your department is not eligible.</div>')
        execute("INSERT INTO applications(student_id,job_id) VALUES(%s,%s)",(sid,job_id))
        return page("Application",'<div class="card">Application submitted successfully!</div><a class="btn" href="/my-applications">View Applications</a>')
    except Exception as e:
        return page("Application",message_box("Application could not be submitted. You may have already applied. "+str(e),True))

@app.route("/my-applications")
@student_required
def my_applications():
    rows = query("""SELECT a.*,j.job_title,c.company_name FROM applications a
    JOIN job_postings j ON a.job_id=j.job_id JOIN companies c ON c.company_id=j.company_id
    WHERE a.student_id=%s ORDER BY a.applied_at DESC""",(session["student_id"],))
    body = '<div class="card"><table><tr><th>Job</th><th>Company</th><th>Date</th><th>Status</th></tr>'
    for x in rows:
        body += f"<tr><td>{x['job_title']}</td><td>{x['company_name']}</td><td>{x['applied_at']}</td><td>{x['application_status']}</td></tr>"
    body += "</table></div>"
    return page("My Applications",body)

@app.route("/admin/applications",methods=["GET","POST"])
@admin_required
def admin_applications():
    if request.method == "POST":
        execute("UPDATE applications SET application_status=%s WHERE application_id=%s",
                (request.form["status"],int(request.form["application_id"])))
    rows = query("""SELECT a.*,s.student_name,s.roll_number,j.job_title,c.company_name
    FROM applications a JOIN students s ON a.student_id=s.student_id
    JOIN job_postings j ON a.job_id=j.job_id JOIN companies c ON j.company_id=c.company_id
    ORDER BY a.applied_at DESC""")
    body = '<div class="card"><table><tr><th>Student</th><th>Job</th><th>Company</th><th>Status</th><th>Update</th></tr>'
    for x in rows:
        body += f"""<tr><td>{x['student_name']} ({x['roll_number']})</td><td>{x['job_title']}</td><td>{x['company_name']}</td><td>{x['application_status']}</td><td>
        <form class="inline" method="POST"><input type="hidden" name="application_id" value="{x['application_id']}">
        <select name="status"><option>Applied</option><option>Shortlisted</option><option>Rejected</option><option>Selected</option><option>Withdrawn</option></select><button>Save</button></form></td></tr>"""
    body += "</table></div>"
    return page("Manage Applications",body)

@app.route("/admin/interviews",methods=["GET","POST"])
@admin_required
def admin_interviews():
    msg = ""
    if request.method == "POST":
        try:
            execute("""INSERT INTO interviews(application_id,interview_round,interview_type,
            scheduled_at,interview_mode,venue_or_link)
            VALUES(%s,%s,%s,%s,%s,%s)""",(
                int(request.form["application_id"]),int(request.form["interview_round"]),
                request.form["interview_type"],request.form["scheduled_at"],
                request.form["interview_mode"],request.form.get("venue_or_link") or None))
            msg = "Interview scheduled."
        except Exception as e:
            msg = str(e)
    apps = query("""SELECT a.application_id,s.student_name,j.job_title FROM applications a
    JOIN students s ON s.student_id=a.student_id JOIN job_postings j ON j.job_id=a.job_id
    WHERE a.application_status IN ('Applied','Shortlisted','Selected') ORDER BY a.application_id DESC""")
    options = "".join(f'<option value="{a["application_id"]}">#{a["application_id"]} - {a["student_name"]} - {a["job_title"]}</option>' for a in apps)
    rows = query("""SELECT i.*,s.student_name,j.job_title FROM interviews i
    JOIN applications a ON a.application_id=i.application_id
    JOIN students s ON s.student_id=a.student_id JOIN job_postings j ON j.job_id=a.job_id
    ORDER BY i.scheduled_at DESC""")
    body = message_box(msg)+f"""<div class="card"><h2>Schedule Interview</h2><form method="POST">
    <label>Application</label><select name="application_id" required>{options}</select>
    <label>Round</label><input type="number" name="interview_round" min="1" required>
    <label>Interview Type</label><select name="interview_type"><option>Aptitude</option><option>Technical</option><option>HR</option><option>Group Discussion</option><option>Other</option></select>
    <label>Date and Time</label><input type="datetime-local" name="scheduled_at" required>
    <label>Mode</label><select name="interview_mode"><option>Online</option><option>Offline</option></select>
    <label>Venue or Meeting Link</label><input name="venue_or_link">
    <button>Schedule</button></form></div><div class="card"><h2>Scheduled Interviews</h2><table><tr><th>Student</th><th>Job</th><th>Round</th><th>Type</th><th>Date</th><th>Status</th></tr>"""
    for x in rows:
        body += f"<tr><td>{x['student_name']}</td><td>{x['job_title']}</td><td>{x['interview_round']}</td><td>{x['interview_type']}</td><td>{x['scheduled_at']}</td><td>{x['interview_status']}</td></tr>"
    body += "</table></div>"
    return page("Interview Management",body)

@app.route("/my-interviews")
@student_required
def my_interviews():
    rows = query("""SELECT i.*,j.job_title,c.company_name FROM interviews i
    JOIN applications a ON a.application_id=i.application_id
    JOIN job_postings j ON j.job_id=a.job_id JOIN companies c ON c.company_id=j.company_id
    WHERE a.student_id=%s ORDER BY i.scheduled_at""",(session["student_id"],))
    body = '<div class="card"><table><tr><th>Job</th><th>Company</th><th>Round</th><th>Type</th><th>Date</th><th>Mode</th><th>Venue/Link</th></tr>'
    for x in rows:
        body += f"<tr><td>{x['job_title']}</td><td>{x['company_name']}</td><td>{x['interview_round']}</td><td>{x['interview_type']}</td><td>{x['scheduled_at']}</td><td>{x['interview_mode']}</td><td>{x['venue_or_link'] or ''}</td></tr>"
    body += "</table></div>"
    return page("My Interviews",body)

@app.route("/my-skills",methods=["GET","POST"])
@student_required
def my_skills():
    msg = ""
    if request.method == "POST":
        try:
            name = request.form["skill_name"].strip()
            skill = query("SELECT skill_id FROM skills WHERE skill_name=%s",(name,),one=True)
            if not skill:
                skill_id = execute("INSERT INTO skills(skill_name) VALUES(%s)",(name,))
            else:
                skill_id = skill["skill_id"]
            execute("""INSERT INTO student_skills(student_id,skill_id,proficiency)
            VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE proficiency=VALUES(proficiency)""",
            (session["student_id"],skill_id,request.form["proficiency"]))
            msg = "Skill saved."
        except Exception as e:
            msg = str(e)
    rows = query("""SELECT s.skill_name,ss.proficiency FROM student_skills ss
    JOIN skills s ON s.skill_id=ss.skill_id WHERE ss.student_id=%s""",(session["student_id"],))
    body = message_box(msg)+"""<div class="card"><form method="POST">
    <label>Skill Name</label><input name="skill_name" placeholder="Python, Java, SQL..." required>
    <label>Proficiency</label><select name="proficiency"><option>Beginner</option><option>Intermediate</option><option>Advanced</option></select>
    <button>Save Skill</button></form></div><div class="card"><h2>My Skills</h2>"""
    for x in rows:
        body += f"<p>{x['skill_name']} — {x['proficiency']}</p>"
    body += "</div>"
    return page("My Skills",body)

@app.route("/admin/skills",methods=["GET","POST"])
@admin_required
def admin_skills():
    if request.method == "POST":
        try:
            execute("INSERT INTO skills(skill_name) VALUES(%s)",(request.form["skill_name"],))
        except Exception:
            pass
    rows = query("SELECT * FROM skills ORDER BY skill_name")
    body = """<div class="card"><form method="POST"><label>Add Skill</label>
    <input name="skill_name" required><button>Add</button></form></div><div class="card">"""
    for x in rows:
        body += f"<p>{x['skill_name']}</p>"
    body += "</div>"
    return page("Skills Management",body)

@app.route("/admin/results",methods=["GET","POST"])
@admin_required
def results():
    msg = ""
    if request.method == "POST":
        try:
            aid = int(request.form["application_id"])
            status = request.form["final_status"]
            execute("""INSERT INTO placement_results
            (application_id,final_status,offered_package_lpa,offer_date,joining_date,remarks)
            VALUES(%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE final_status=VALUES(final_status),
            offered_package_lpa=VALUES(offered_package_lpa),offer_date=VALUES(offer_date),
            joining_date=VALUES(joining_date),remarks=VALUES(remarks)""",(
                aid,status,float(request.form["offered_package_lpa"]) if request.form.get("offered_package_lpa") else None,
                request.form.get("offer_date") or None,request.form.get("joining_date") or None,
                request.form.get("remarks") or None))
            execute("UPDATE applications SET application_status=%s WHERE application_id=%s",
                    ("Selected" if status=="Selected" else "Rejected",aid))
            msg = "Placement result saved."
        except Exception as e:
            msg = str(e)
    apps = query("""SELECT a.application_id,s.student_name,j.job_title FROM applications a
    JOIN students s ON s.student_id=a.student_id JOIN job_postings j ON j.job_id=a.job_id
    ORDER BY a.application_id DESC""")
    options = "".join(f'<option value="{a["application_id"]}">#{a["application_id"]} {a["student_name"]} - {a["job_title"]}</option>' for a in apps)
    rows = query("""SELECT r.*,s.student_name,j.job_title FROM placement_results r
    JOIN applications a ON a.application_id=r.application_id
    JOIN students s ON s.student_id=a.student_id JOIN job_postings j ON j.job_id=a.job_id
    ORDER BY r.result_id DESC""")
    body = message_box(msg)+f"""<div class="card"><h2>Record Placement Result</h2><form method="POST">
    <label>Application</label><select name="application_id" required>{options}</select>
    <label>Final Status</label><select name="final_status"><option>Selected</option><option>Not Selected</option><option>Offer Declined</option></select>
    <label>Offered Package (LPA)</label><input type="number" step=".01" name="offered_package_lpa">
    <label>Offer Date</label><input type="date" name="offer_date">
    <label>Joining Date</label><input type="date" name="joining_date">
    <label>Remarks</label><input name="remarks"><button>Save Result</button></form></div>
    <div class="card"><h2>Placement Results</h2><table><tr><th>Student</th><th>Job</th><th>Status</th><th>Package</th></tr>"""
    for x in rows:
        body += f"<tr><td>{x['student_name']}</td><td>{x['job_title']}</td><td>{x['final_status']}</td><td>{x['offered_package_lpa'] or ''}</td></tr>"
    body += "</table></div>"
    return page("Placement Results",body)

@app.route("/admin/reports")
@admin_required
def reports():
    total = query("SELECT COUNT(*) n FROM students",one=True)["n"]
    placed = query("SELECT COUNT(DISTINCT a.student_id) n FROM placement_results r JOIN applications a ON a.application_id=r.application_id WHERE r.final_status='Selected'",one=True)["n"]
    pct = round(placed*100/total,2) if total else 0
    packages = query("SELECT MAX(offered_package_lpa) highest,AVG(offered_package_lpa) average FROM placement_results WHERE final_status='Selected'",one=True)
    rows = query("""SELECT d.department_name,COUNT(DISTINCT s.student_id) students,
    COUNT(DISTINCT CASE WHEN r.final_status='Selected' THEN s.student_id END) placed
    FROM departments d LEFT JOIN students s ON s.department_id=d.department_id
    LEFT JOIN applications a ON a.student_id=s.student_id
    LEFT JOIN placement_results r ON r.application_id=a.application_id
    GROUP BY d.department_id,d.department_name""")
    body = f"""<div class="grid">
    <div class="card">Total Students<div class="stat">{total}</div></div>
    <div class="card">Placed Students<div class="stat">{placed}</div></div>
    <div class="card">Placement Rate<div class="stat">{pct}%</div></div>
    <div class="card">Highest Package<div class="stat">{packages['highest'] or 0} LPA</div></div>
    <div class="card">Average Package<div class="stat">{round(float(packages['average']),2) if packages['average'] else 0} LPA</div></div>
    </div><div class="card"><h2>Department Report</h2><table><tr><th>Department</th><th>Students</th><th>Placed</th></tr>"""
    for x in rows:
        body += f"<tr><td>{x['department_name']}</td><td>{x['students']}</td><td>{x['placed']}</td></tr>"
    body += "</table></div>"
    return page("Placement Reports & Statistics",body)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")



@app.route("/recommended-jobs")
@student_required
def recommended_jobs_page():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="placementmanagement"
    )

    try:
        cursor = connection.cursor(dictionary=True)

        student_id = session.get("student_id")

        cursor.execute("""
            SELECT student_id, department_id, cgpa, active_backlogs
            FROM students
            WHERE student_id = %s
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            return "Student record not found", 404

        cursor.execute("""
            SELECT
                j.job_id,
                j.job_title,
                j.job_description,
                j.job_location,
                j.employment_type,
                j.package_lpa,
                j.minimum_cgpa,
                j.maximum_backlogs,
                j.application_deadline,
                c.company_name
            FROM job_postings j
            JOIN companies c ON c.company_id = j.company_id
            JOIN job_eligible_departments e
                ON e.job_id = j.job_id
            WHERE e.department_id = %s
              AND j.job_status = 'Open'
              AND j.minimum_cgpa <= %s
              AND j.maximum_backlogs >= %s
              AND (
                  j.application_deadline IS NULL
                  OR j.application_deadline >= CURDATE()
              )
            ORDER BY j.package_lpa DESC
        """, (
            student["department_id"],
            student["cgpa"],
            student["active_backlogs"]
        ))

        jobs = cursor.fetchall()

        for job in jobs:
            cgpa = float(student["cgpa"] or 0)
            minimum = float(job["minimum_cgpa"] or 0)
            allowed = int(job["maximum_backlogs"] or 0)
            actual = int(student["active_backlogs"] or 0)

            cgpa_score = 60 if minimum == 0 else min(60, 60 * cgpa / minimum)
            backlog_score = 40 * (allowed + 1 - actual) / (allowed + 1)

            job["match_score"] = round(
                min(100, cgpa_score + backlog_score), 1
            )

        jobs.sort(key=lambda x: x["match_score"], reverse=True)

        html = """
        <!DOCTYPE html>
        <html>
        <head>
        <title>Recommended Jobs</title>
        <style>
        body{font-family:Arial;background:#101827;color:#fff;padding:30px}
        h1{color:#60a5fa}
        .job{background:#1e293b;padding:22px;margin:18px 0;
             border-radius:14px;border:1px solid #334155}
        .score{color:#4ade80;font-size:22px;font-weight:bold}
        .muted{color:#cbd5e1}
        a{color:#60a5fa}
        </style>
        </head>
        <body>
        <h1>Smart Job Recommendations</h1>
        <p class="muted">Jobs ranked using your department, CGPA and backlog eligibility.</p>
        {% if jobs %}
          {% for j in jobs %}
          <div class="job">
            <h2>{{ j.job_title }}</h2>
            <h3>{{ j.company_name }}</h3>
            <p class="score">{{ j.match_score }}% Eligibility Score</p>
            <p>{{ j.job_description or "No description provided." }}</p>
            <p class="muted">Location: {{ j.job_location or "Not specified" }}</p>
            <p class="muted">Package: {{ j.package_lpa or "Not specified" }} LPA</p>
            <p class="muted">Minimum CGPA: {{ j.minimum_cgpa }} |
               Maximum backlogs: {{ j.maximum_backlogs }}</p>
            <p class="muted">Deadline: {{ j.application_deadline or "Not specified" }}</p>
            <a href="/apply/{{ j.job_id }}">Apply for this job</a>
          </div>
          {% endfor %}
        {% else %}
          <p>No eligible open jobs found right now.</p>
        {% endif %}
        <p><a href="/dashboard">Back to Student Dashboard</a></p>
        </body>
        </html>
        """

        return render_template_string(html, jobs=jobs)

    finally:
        connection.close()




# ===== PREMIUM_PLACEMENT_THEME =====
from flask import make_response

@app.after_request
def premium_placement_theme(response):
    if response.content_type and "text/html" in response.content_type:
        css = """
<style id="premium-placement-theme">
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
 --bg:#080d1b;
 --surface:#111a2e;
 --surface2:#17233b;
 --accent:#6366f1;
 --accent2:#38bdf8;
 --text:#edf2ff;
 --muted:#9baac5;
 --border:rgba(148,163,184,.16);
}

* { box-sizing:border-box; }

body {
 font-family:Inter,Arial,sans-serif !important;
 background:radial-gradient(ellipse at top left,#17264b 0%,#080d1b 48%) fixed !important;
 color:var(--text) !important;
 line-height:1.6;
}

h1,h2,h3,h4 {
 color:#f8fafc !important;
 letter-spacing:-.5px;
 font-weight:750 !important;
}

p,label,small { color:var(--muted); }

a {
 color:#7dd3fc;
 text-decoration:none;
 transition:.2s ease;
}

a:hover { color:#a5b4fc; }

nav,header,aside {
 background:rgba(12,20,39,.94) !important;
 border-color:var(--border) !important;
}

button,.btn,input[type=submit] {
 background:linear-gradient(120deg,#4f46e5,#2563eb) !important;
 color:white !important;
 border:0 !important;
 border-radius:10px !important;
 padding:11px 19px !important;
 font-weight:650 !important;
 cursor:pointer;
 transition:transform .2s,box-shadow .2s;
}

button:hover,.btn:hover,input[type=submit]:hover {
 transform:translateY(-2px);
 box-shadow:0 8px 25px rgba(79,70,229,.3);
}

input,select,textarea {
 background:#0b1427 !important;
 color:#f1f5f9 !important;
 border:1px solid #33415f !important;
 border-radius:9px !important;
 padding:11px !important;
 max-width:100%;
}

input:focus,select:focus,textarea:focus {
 outline:none !important;
 border-color:#818cf8 !important;
 box-shadow:0 0 0 3px rgba(99,102,241,.16);
}

.card,.job,.stat,.stat-card,.dashboard-card,.panel,
[class*="card"],[class*="stat"] {
 background:linear-gradient(145deg,#17233b,#101a2e) !important;
 color:#edf2ff !important;
 border:1px solid var(--border) !important;
 border-radius:16px !important;
 box-shadow:0 12px 30px rgba(0,0,0,.18);
 transition:transform .2s,border-color .2s;
}

.card:hover,.job:hover,[class*="card"]:hover {
 border-color:rgba(129,140,248,.5) !important;
 transform:translateY(-3px);
}

table {
 width:100%;
 border-collapse:collapse;
 background:#111a2e !important;
 border-radius:12px;
 overflow:hidden;
}

th {
 background:#202e4c !important;
 color:#c7d2fe !important;
 text-align:left;
}

td,th {
 padding:13px !important;
 border-bottom:1px solid var(--border) !important;
 color:#e2e8f0;
}

tr:hover td { background:#1b2943; }

hr { border-color:var(--border); }

img { max-width:100%; height:auto; }

@media(max-width:768px) {
 body { padding:12px !important; }
 table { display:block; overflow-x:auto; }
 h1 { font-size:26px !important; }
 .card,.job { padding:15px !important; }
}
</style>
"""
        html = response.get_data(as_text=True)
        if "</head>" in html.lower():
            import re
            html = re.sub(
                r"</head>",
                lambda match: css + match.group(0),
                html,
                count=1,
                flags=re.IGNORECASE
            )
            response.set_data(html)
    return response
# ===== END PREMIUM_PLACEMENT_THEME =====




# ===== DATABASE PLACEMENT OPTIMIZATION ENGINE =====

@app.route("/admin/placement-optimization")
@admin_required
def placement_optimization_dashboard():
    from advanced_algorithms import resume_job_similarity

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="placementmanagement"
    )

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT student_id, roll_number, student_name,
                   department_id, cgpa, active_backlogs
            FROM students
        """)
        students = cursor.fetchall()

        cursor.execute("""
            SELECT j.job_id, j.job_title, j.job_description,
                   j.minimum_cgpa, j.maximum_backlogs,
                   j.package_lpa, j.job_location,
                   c.company_name, e.department_id
            FROM job_postings j
            JOIN companies c ON c.company_id = j.company_id
            JOIN job_eligible_departments e ON e.job_id = j.job_id
            WHERE j.job_status = 'Open'
              AND (j.application_deadline IS NULL
                   OR j.application_deadline >= CURDATE())
        """)
        jobs = cursor.fetchall()

        cursor.execute("""
            SELECT ss.student_id, GROUP_CONCAT(s.skill_name SEPARATOR ' ')
            AS student_skills
            FROM student_skills ss
            JOIN skills s ON s.skill_id = ss.skill_id
            GROUP BY ss.student_id
        """)
        skill_rows = cursor.fetchall()

        skill_map = {
            row["student_id"]: row["student_skills"] or ""
            for row in skill_rows
        }

        results = []

        for student in students:
            student_skills = skill_map.get(student["student_id"], "")

            for job in jobs:
                if student["department_id"] != job["department_id"]:
                    continue

                cgpa = float(student["cgpa"] or 0)
                minimum = float(job["minimum_cgpa"] or 0)
                backlogs = int(student["active_backlogs"] or 0)
                allowed = int(job["maximum_backlogs"] or 0)

                if cgpa < minimum or backlogs > allowed:
                    continue

                cgpa_score = 30 if minimum == 0 else min(
                    30, (cgpa / minimum) * 30
                )

                backlog_score = 20 * (
                    (allowed + 1 - backlogs) / (allowed + 1)
                )

                similarity = resume_job_similarity(
                    student_skills,
                    job["job_description"] or job["job_title"] or ""
                )

                total_score = round(
                    cgpa_score + backlog_score + similarity * 0.5,
                    2
                )

                results.append({
                    "student": student["student_name"],
                    "roll": student["roll_number"],
                    "job": job["job_title"],
                    "company": job["company_name"],
                    "cgpa": cgpa,
                    "similarity": similarity,
                    "score": total_score,
                    "package": job["package_lpa"]
                })

        results.sort(key=lambda x: x["score"], reverse=True)

        html = """
        <!DOCTYPE html>
        <html>
        <head>
        <title>Placement Optimization Engine</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
        body{margin:0;background:#080d1b;color:#e5e7eb;
        font-family:Arial;padding:30px}
        h1{color:#a5b4fc}
        .panel{background:#111c31;border:1px solid #334155;
        border-radius:14px;padding:20px;margin-bottom:20px}
        table{width:100%;border-collapse:collapse}
        th,td{padding:13px;text-align:left;border-bottom:1px solid #334155}
        th{color:#a5b4fc;background:#1e293b}
        .score{color:#4ade80;font-weight:bold}
        .muted{color:#94a3b8}
        a{color:#7dd3fc}
        .tablewrap{overflow-x:auto}
        </style>
        </head>
        <body>
        <h1>Placement Optimization Engine</h1>
        <p class="muted">Database-driven candidate-job compatibility analysis</p>

        <div class="panel">
          <h2>System Overview</h2>
          <p>Students analyzed: {{ student_count }}</p>
          <p>Open eligible job records: {{ job_count }}</p>
          <p>Eligible student-job combinations: {{ results|length }}</p>
        </div>

        <div class="panel">
          <h2>Ranked Candidate Recommendations</h2>
          <div class="tablewrap">
          <table>
          <tr>
            <th>Rank</th><th>Student</th><th>Roll No.</th>
            <th>Job</th><th>Company</th><th>CGPA</th>
            <th>Skill Similarity</th><th>Compatibility</th>
          </tr>
          {% for r in results[:100] %}
          <tr>
            <td>{{ loop.index }}</td>
            <td>{{ r.student }}</td>
            <td>{{ r.roll }}</td>
            <td>{{ r.job }}</td>
            <td>{{ r.company }}</td>
            <td>{{ r.cgpa }}</td>
            <td>{{ r.similarity }}%</td>
            <td class="score">{{ r.score }}%</td>
          </tr>
          {% endfor %}
          </table>
          </div>
          {% if not results %}
          <p>No eligible student-job combinations found.</p>
          {% endif %}
        </div>

        <p><a href="/admin">Back to Admin Dashboard</a></p>
        </body>
        </html>
        """

        return render_template_string(
            html,
            results=results,
            student_count=len(students),
            job_count=len(jobs)
        )

    finally:
        connection.close()

# ===== END PLACEMENT OPTIMIZATION ENGINE =====



# ===== LOAD_ADVANCED_DESIGN_SYSTEM =====
@app.after_request
def load_advanced_design_system(response):
    if response.content_type and "text/html" in response.content_type:
        html = response.get_data(as_text=True)
        loader = """
<script>
(function(){
  if(document.getElementById('advanced-design-system')) return;
  var link=document.createElement('link');
  link.id='advanced-design-system';
  link.rel='stylesheet';
  link.href='/static/css/premium.css?v=20261201';
  document.head.appendChild(link);
})();
</script>
"""
        if "</body>" in html.lower():
            import re
            html = re.sub(
                r"</body>",
                lambda match: loader + match.group(0),
                html,
                count=1,
                flags=re.IGNORECASE
            )
            response.set_data(html)
    return response
# ===== END ADVANCED DESIGN SYSTEM =====


if __name__ == "__main__":
    try:
        db = db_connect()
        db.close()
        print("Database connection successful.")
        print("Starting Student Placement Management System...")
        app.run(debug=True)
    except Exception as e:
        print("Startup error:",e)
