from pathlib import Path

path = Path("app.py")
source = path.read_text(encoding="utf-8")

if "/recommended-jobs" in source:
    print("Recommended Jobs route already exists. No duplicate added.")
    raise SystemExit(0)

if "def student_required" not in source:
    print("ERROR: student_required decorator not found in app.py")
    raise SystemExit(1)

marker = 'if __name__ == "__main__":'
if marker not in source:
    print("ERROR: Could not find app startup section in app.py")
    raise SystemExit(1)

route = r'''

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

'''

source = source.replace(marker, route + "\n" + marker, 1)
path.write_text(source, encoding="utf-8")
print("Recommended Jobs page added successfully!")
