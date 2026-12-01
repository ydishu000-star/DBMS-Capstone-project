from pathlib import Path
import shutil

path = Path("app.py")
source = path.read_text(encoding="utf-8")

if not Path("advanced_algorithms.py").exists():
    raise SystemExit("advanced_algorithms.py not found. Create it first.")

if "/admin/placement-optimization" in source:
    print("Optimization dashboard route already exists.")
    raise SystemExit(0)

marker = 'if __name__ == "__main__":'

if marker not in source or "def admin_required" not in source:
    raise SystemExit("Could not find admin_required or Flask startup section.")

route = r'''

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

'''

shutil.copy2("app.py", "app_before_optimization_backup.py")
source = source.replace(marker, route + "\n" + marker, 1)
path.write_text(source, encoding="utf-8")
print("Database-driven optimization dashboard installed.")
print("Backup: app_before_optimization_backup.py")
