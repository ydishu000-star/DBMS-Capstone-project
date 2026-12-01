from math import exp

def calculate_match_score(student, job):
    score = 0

    # CGPA matching: 30 points
    cgpa = float(student.get("cgpa") or 0)
    minimum = float(job.get("minimum_cgpa") or 0)

    if cgpa >= minimum:
        score += 30
    elif minimum > 0:
        score += max(0, 30 * cgpa / minimum)

    # Backlog matching: 20 points
    backlogs = int(student.get("active_backlogs") or 0)
    allowed = int(job.get("maximum_backlogs") or 0)

    if backlogs <= allowed:
        score += 20

    # Skills matching: 40 points
    student_skills = {
        s.strip().lower()
        for s in student.get("skills", [])
    }
    required_skills = {
        s.strip().lower()
        for s in job.get("required_skills", [])
    }

    if required_skills:
        score += 40 * len(student_skills & required_skills) / len(required_skills)
    else:
        score += 40

    # Graduation year matching: 10 points
    if student.get("graduation_year") == job.get("graduation_year"):
        score += 10

    return round(min(score, 100), 2)


def recommend_jobs(student, jobs):
    recommendations = []

    for job in jobs:
        match = calculate_match_score(student, job)

        recommendations.append({
            "job": job,
            "match_score": match
        })

    return sorted(
        recommendations,
        key=lambda x: x["match_score"],
        reverse=True
    )


def analyze_skill_gap(student_skills, required_skills):
    student = {s.lower() for s in student_skills}
    required = {s.lower() for s in required_skills}

    return {
        "matched_skills": sorted(student & required),
        "missing_skills": sorted(required - student),
        "extra_skills": sorted(student - required)
    }


def calculate_placement_statistics(students):
    total = len(students)
    placed = sum(1 for s in students if s.get("placement_status") == "Selected")

    return {
        "total_students": total,
        "placed_students": placed,
        "unplaced_students": total - placed,
        "placement_percentage": round(
            (placed / total) * 100, 2
        ) if total else 0
    }


def rank_students(students):
    return sorted(
        students,
        key=lambda s: (
            float(s.get("cgpa") or 0),
            -int(s.get("active_backlogs") or 0)
        ),
        reverse=True
    )
