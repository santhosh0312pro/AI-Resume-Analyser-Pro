import streamlit as st
import PyPDF2
import pandas as pd
import re
import io

from main import get_departments, get_job_roles, get_required_skills
from custom_jd import extract_job_description_skills

from ai_matching import (
    calculate_semantic_similarity,
    analyze_skill_match
)

from database import (
    save_resume_record,
    upload_resume_to_storage
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyser Pro",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# RECRUITER LOGIN PROTECTION
# --------------------------------------------------

if "recruiter_id" not in st.session_state:

    st.warning(
        "Please login as a recruiter to access the Resume Analyser."
    )

    st.stop()


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background: #182334;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263b55;
}
.report-card {
    background: linear-gradient(135deg, #172b46, #182334);
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #315477;
    margin-bottom: 15px;
}
.small-note {
    color: #aabbd0;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def extract_pdf_text(uploaded_file):

    reader = PyPDF2.PdfReader(
        io.BytesIO(uploaded_file.getvalue())
    )

    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text


def find_candidate_name(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    for line in lines[:8]:

        if (
            len(line) <= 55
            and not re.search(
                r'@|http|resume|curriculum|phone',
                line,
                re.I
            )
            and re.fullmatch(
                r"[A-Za-z][A-Za-z .'-]+",
                line
            )
        ):
            return line

    return "Name not detected"


def extract_contact_details(text):

    email = re.search(
        r'[\w.+-]+@[\w-]+\.[\w.-]+',
        text
    )

    phone = re.search(
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
        text
    )

    linkedin = re.search(
        r'(?:https?://)?(?:www\.)?linkedin\.com/[^\s]+',
        text,
        re.I
    )

    return {
        "Email": email.group(0) if email else "Not detected",
        "Phone": phone.group(0) if phone else "Not detected",
        "LinkedIn": linkedin.group(0) if linkedin else "Not detected"
    }


def extract_sections(text):

    headings = [
        "education",
        "work experience",
        "professional experience",
        "experience",
        "projects",
        "technical skills",
        "skills",
        "certifications",
        "achievements",
        "internships",
        "summary",
        "career objective"
    ]

    sections = {}
    lines = text.splitlines()

    current_section = None

    for line in lines:

        clean = line.strip()

        if not clean:
            continue

        normalized = re.sub(
            r'[^a-z ]',
            '',
            clean.lower()
        ).strip()

        matched_heading = next(
            (
                heading
                for heading in headings
                if normalized == heading
            ),
            None
        )

        if matched_heading:

            current_section = matched_heading
            sections[current_section] = []

        elif current_section:

            sections[current_section].append(clean)

    return sections


def analyse_resume(uploaded_file, required_skills):

    text = extract_pdf_text(uploaded_file)

    if not text.strip():

        raise ValueError(
            "No readable text found. This may be a scanned PDF."
        )

    normalized_text = text.lower()

    matched = []
    missing = []

    for skill in required_skills:

        pattern = (
            r'(?<![a-z0-9])'
            + re.escape(skill.lower())
            + r'(?![a-z0-9])'
        )

        if re.search(pattern, normalized_text):
            matched.append(skill)

        else:
            missing.append(skill)

    total = len(required_skills)

    score = (
        len(matched) / total * 100
        if total else 0
    )

    contact = extract_contact_details(text)

    sections = extract_sections(text)

    candidate_name = find_candidate_name(text)

    # Basic completeness checks

    checks = {

        "Email present": contact["Email"] != "Not detected",

        "Phone present": contact["Phone"] != "Not detected",

        "Education section": "education" in sections,

        "Experience section": (
            "experience" in sections
            or "work experience" in sections
            or "professional experience" in sections
            or "internships" in sections
        ),

        "Projects section": "projects" in sections,

        "Skills section": (
            "skills" in sections
            or "technical skills" in sections
        ),

        "Certifications section": "certifications" in sections
    }

    completed = sum(checks.values())

    completeness = completed / len(checks) * 100

    ai_result = analyze_skill_match(
        text,
        required_skills
    )

    return {

        "name": candidate_name,
        "filename": uploaded_file.name,
        "score": score,
        "matched": matched,
        "missing": missing,

        "ai_score": ai_result["match_percentage"],
        "ai_matched": ai_result["matched_skills"],
        "ai_missing": ai_result["missing_skills"],
        "ai_skill_details": ai_result["skill_details"],

        "contact": contact,
        "sections": sections,
        "checks": checks,
        "completeness": completeness,
        "text": text
    }


def make_report(result, department, job_role):

    report = f"""
AI RESUME ANALYSER PRO
========================================

CANDIDATE INFORMATION
Name: {result['name']}
File: {result['filename']}
Email: {result['contact']['Email']}
Phone: {result['contact']['Phone']}
LinkedIn: {result['contact']['LinkedIn']}

JOB DETAILS
Department: {department}
Target Role: {job_role}

ANALYSIS RESULTS
Skill Match Score: {result['score']:.1f}%
Resume Completeness: {result['completeness']:.1f}%

MATCHED SKILLS
{', '.join(result['matched']) or 'None'}

MISSING SKILLS
{', '.join(result['missing']) or 'None'}

RESUME SECTION CHECKLIST
"""

    for name, status in result["checks"].items():

        report += (
            f"\n{name}: "
            f"{'Present' if status else 'Not detected'}"
        )

    report += (
        "\n\nIMPORTANT: This is an automated preliminary analysis. "
    )

    report += (
        "It does not guarantee ATS compatibility or hiring suitability."
    )

    return report


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📄 AI Resume Analyser Pro")

st.markdown("""
### Intelligent Resume Screening & Candidate Evaluation

Analyse multiple resumes, identify skills, compare candidates
and generate detailed reports.
""")

st.divider()


# --------------------------------------------------
# JOB SELECTION
# --------------------------------------------------

st.header("🎯 Job Configuration")

col1, col2 = st.columns(2)

departments = get_departments()

with col1:

    department = st.selectbox(
        "Select Department",
        departments
    )

job_roles = get_job_roles(department)

with col2:

    job_role = st.selectbox(
        "Select Target Job Role",
        job_roles
    )

required_skills = get_required_skills(
    department,
    job_role
)

st.markdown("### 📝 Choose Job Requirement Method")

job_mode = st.radio(
    "How would you like to configure the job?",
    [
        "Predefined Department & Job Role",
        "Custom Job Description"
    ],
    horizontal=True
)

if "applied_skills" not in st.session_state:

    st.session_state.applied_skills = []


if job_mode == "Custom Job Description":

    custom_job_description = st.text_area(
        "Paste Your Custom Job Description",
        placeholder="Example: We are looking for a Python Developer with SQL, Machine Learning, Pandas and Git skills...",
        height=180
    )

    if st.button(
        "🚀 Apply Job Description",
        use_container_width=True
    ):

        if custom_job_description.strip():

            detected_skills = extract_job_description_skills(
                custom_job_description
            )

            if detected_skills:

                st.session_state.applied_skills = detected_skills

                st.success(
                    f"{len(detected_skills)} required skills detected!"
                )

                st.write("**Detected Skills:**")

                st.write(", ".join(detected_skills))

            else:

                st.session_state.applied_skills = []

                st.warning("No recognised skills detected.")

        else:

            st.session_state.applied_skills = []

            st.warning("Please enter a Job Description.")

    active_required_skills = st.session_state.applied_skills

else:

    active_required_skills = required_skills


with st.expander("View Required Skills"):

    st.write(", ".join(active_required_skills))


st.divider()


# --------------------------------------------------
# MULTIPLE RESUME UPLOAD
# --------------------------------------------------

st.header("📂 Upload Candidate Resumes")

uploaded_files = st.file_uploader(
    "Select one or multiple resume PDF files",
    type=["pdf"],
    accept_multiple_files=True
)


if uploaded_files:

    st.success(
        f"{len(uploaded_files)} resume(s) uploaded successfully!"
    )

    st.caption(
        "You can select multiple PDF files together."
    )

    analyse_button = st.button(
        "🚀 Analyse All Resumes",
        type="primary",
        use_container_width=True
    )

    if analyse_button:

        results = []

        progress = st.progress(0)

        for index, uploaded_file in enumerate(uploaded_files):

            try:

                # Analyse resume

                result = analyse_resume(
                    uploaded_file,
                    active_required_skills
                )

                # Upload PDF to Supabase Storage

                storage_path = upload_resume_to_storage(
                    uploaded_file,
                    st.session_state["recruiter_id"]
                )

                # Save resume details and storage path

                save_resume_record(
                    result["name"],
                    result["filename"],
                    job_role,
                    result["score"],
                    st.session_state["recruiter_id"],
                    storage_path=storage_path
                )

                results.append(result)

            except Exception as error:

                st.error(
                    f"{uploaded_file.name}: {error}"
                )

            progress.progress(
                (index + 1) / len(uploaded_files)
            )

        st.session_state["resume_results"] = results

        st.session_state["job_department"] = department

        st.session_state["job_role"] = job_role

        st.success(
            f"Analysis completed for {len(results)} readable resume(s)!"
        )


# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------

if st.session_state.get("resume_results"):

    results = st.session_state["resume_results"]

    department = st.session_state["job_department"]

    job_role = st.session_state["job_role"]

    st.divider()

    st.header("📊 Resume Analysis Dashboard")

    average_score = (
        sum(r["score"] for r in results) / len(results)
    )

    best_score = max(r["score"] for r in results)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Candidates",
        len(results)
    )

    col2.metric(
        "Average Skill Match",
        f"{average_score:.1f}%"
    )

    col3.metric(
        "Highest Skill Match",
        f"{best_score:.1f}%"
    )

    col4.metric(
        "Target Job Role",
        job_role
    )

    st.caption(
        "Scores represent keyword-based skill matching, not a validated hiring prediction."
    )

    st.divider()

    # Candidate comparison

    st.subheader("🏆 Candidate Comparison")

    ranking = sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

    comparison = pd.DataFrame([

        {
            "Rank": index + 1,
            "Candidate": result["name"],
            "Resume": result["filename"],
            "Skill Match": f"{result['score']:.1f}%",
            "Resume Completeness": f"{result['completeness']:.1f}%"
        }

        for index, result in enumerate(ranking)

    ])

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("📈 Candidate Skill Match Chart")

    chart_data = pd.DataFrame({

        "Candidate": [
            f"Candidate {i + 1} - {r['name']}"
            for i, r in enumerate(ranking)
        ],

        "Skill Match (%)": [
            float(r["score"])
            for r in ranking
        ]

    })

    st.bar_chart(
        chart_data,
        x="Candidate",
        y="Skill Match (%)",
        color="#20C997",
        horizontal=True
    )

    st.divider()

    # Individual detailed reports

    st.header("📑 Individual Candidate Reports")

    for index, result in enumerate(ranking):

        with st.expander(
            f"👤 {result['name']} | {result['score']:.1f}% Match | {result['filename']}",
            expanded=(index == 0)
        ):

            left, right = st.columns(2)

            with left:

                st.markdown("### 👤 Personal Details")

                st.write("**Name:**", result["name"])

                st.write(
                    "**Email:**",
                    result["contact"]["Email"]
                )

                st.write(
                    "**Phone:**",
                    result["contact"]["Phone"]
                )

                st.write(
                    "**LinkedIn:**",
                    result["contact"]["LinkedIn"]
                )

            with right:

                st.markdown("### 📊 Resume Scores")

                st.metric(
                    "Skill Match",
                    f"{result['score']:.1f}%"
                )

                st.metric(
                    "Resume Completeness",
                    f"{result['completeness']:.1f}%"
                )

            st.divider()

            # Skills

            st.markdown("### ✅ Matched Skills")

            if result["matched"]:

                st.success(
                    ", ".join(result["matched"])
                )

            else:

                st.info("No matched skills detected.")

            st.markdown("### ❌ Missing Skills")

            if result["missing"]:

                st.warning(
                    ", ".join(result["missing"])
                )

            else:

                st.success("All required skills detected!")

            st.markdown("### 💪 Candidate Strengths")

            strengths = []

            if result["matched"]:

                strengths.append(
                    "Demonstrates the following required skills: "
                    + ", ".join(result["matched"])
                )

            if result["checks"]["Education section"]:

                strengths.append(
                    "Education section detected."
                )

            if result["checks"]["Projects section"]:

                strengths.append(
                    "Projects section detected."
                )

            if result["checks"]["Certifications section"]:

                strengths.append(
                    "Certifications section detected."
                )

            for strength in strengths or [
                "No specific strengths detected automatically."
            ]:

                st.write("•", strength)

            st.markdown("### ⚠️ Areas for Improvement")

            improvements = []

            if result["missing"]:

                improvements.append(
                    "Consider developing these missing skills: "
                    + ", ".join(result["missing"])
                )

            for name, status in result["checks"].items():

                if not status:

                    improvements.append(
                        f"{name} was not detected."
                    )

            for item in improvements or [
                "No missing checklist items detected."
            ]:

                st.write("•", item)

            st.markdown("### 📋 Resume Section Checklist")

            checklist = pd.DataFrame([

                {
                    "Section": name,
                    "Status": (
                        "✅ Present"
                        if status
                        else "❌ Not detected"
                    )
                }

                for name, status in result["checks"].items()

            ])

            st.dataframe(
                checklist,
                use_container_width=True,
                hide_index=True
            )

            # Extracted sections

            st.markdown("### 📚 Extracted Resume Information")

            if result["sections"]:

                for section, content in result["sections"].items():

                    with st.expander(section.title()):

                        st.write(
                            "\n".join(content)
                            if content
                            else "No details extracted."
                        )

            else:

                st.info(
                    "Recognised resume section headings were not found."
                )

            # Individual download

            report = make_report(
                result,
                department,
                job_role
            )

            st.download_button(
                "📥 Download Candidate Report",
                data=report,
                file_name=(
                    result["filename"].rsplit(".", 1)[0]
                    + "_analysis.txt"
                ),
                mime="text/plain",
                key=f"download_{index}"
            )

    st.divider()

    # Overall CSV export

    st.header("📥 Export Candidate Comparison")

    csv_data = comparison.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Candidate Comparison (CSV)",
        data=csv_data,
        file_name="candidate_comparison.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Resume Analyser Pro | Preliminary automated screening "
    "| Always verify extracted information manually."
)