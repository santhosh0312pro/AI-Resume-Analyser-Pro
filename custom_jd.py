import re


def extract_job_description_skills(job_description):
    """
    Extract relevant skills from a custom job description.
    """

    if not job_description:
        return []

    skill_database = [
        "Python", "Java", "C", "C++", "SQL",
        "HTML", "CSS", "JavaScript", "React",
        "Node.js", "Machine Learning",
        "Deep Learning", "Data Science",
        "Pandas", "NumPy", "Matplotlib",
        "Scikit-learn", "TensorFlow", "PyTorch",
        "Excel", "Power BI", "Tableau",
        "Statistics", "Data Analysis",
        "Git", "GitHub", "AWS", "Azure",
        "Docker", "Linux", "Django",
        "Flask", "FastAPI", "Spring Boot",
        "Communication", "Problem Solving",
        "Teamwork", "Leadership"
    ]

    found_skills = []

    text = job_description.lower()

    for skill in skill_database:

        pattern = r'(?<!\w)' + re.escape(skill.lower()) + r'(?!\w)'

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills