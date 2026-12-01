from placement_intelligence import (
    recommend_jobs,
    analyze_skill_gap,
    calculate_placement_statistics,
    rank_students
)

student = {
    "cgpa": 8.5,
    "active_backlogs": 0,
    "graduation_year": 2027,
    "skills": ["Python", "Java", "SQL", "React"]
}

jobs = [
    {
        "job_title": "Python Developer",
        "minimum_cgpa": 7.0,
        "maximum_backlogs": 0,
        "graduation_year": 2027,
        "required_skills": ["Python", "SQL", "Flask"]
    },
    {
        "job_title": "Frontend Developer",
        "minimum_cgpa": 8.0,
        "maximum_backlogs": 1,
        "graduation_year": 2027,
        "required_skills": ["HTML", "CSS", "React", "JavaScript"]
    }
]

students = [
    {"student_name": "Student A", "cgpa": 8.5, "active_backlogs": 0},
    {"student_name": "Student B", "cgpa": 7.8, "active_backlogs": 1},
    {"student_name": "Student C", "cgpa": 9.2, "active_backlogs": 0}
]

print("\n===== JOB RECOMMENDATIONS =====")
for item in recommend_jobs(student, jobs):
    print(item["job"]["job_title"], ":", item["match_score"], "%")

print("\n===== SKILL GAP =====")
print(analyze_skill_gap(
    student["skills"],
    ["Python", "SQL", "Flask", "Docker"]
))

print("\n===== STUDENT RANKING =====")
for s in rank_students(students):
    print(s["student_name"], s["cgpa"])

print("\n===== PLACEMENT STATISTICS =====")
print(calculate_placement_statistics([
    {"placement_status": "Selected"},
    {"placement_status": "Not Selected"},
    {"placement_status": "Selected"}
]))

print("\nALL ALGORITHM TESTS COMPLETED!")
