import streamlit as st


st.set_page_config(
    page_title="AI Resume Analyser Pro",
    page_icon="📄",
    layout="wide"
)
from database import (
    create_tables,
    get_dashboard_stats,
    get_resume_history,
    register_recruiter,
    authenticate_recruiter
)
create_tables()

# ---------------- PAGE DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 75% 35%, rgba(0,105,255,0.24), transparent 38%),
        radial-gradient(ellipse at 15% 75%, rgba(0,75,180,0.17), transparent 35%),
        linear-gradient(135deg, #020817, #061633 55%, #020817);
    color: #FFFFFF;
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1500px;
}

section[data-testid="stHeader"] {
    background: transparent;
}

.hero {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 35px;
    min-height: 480px;
    padding: 55px 35px;
    border-radius: 18px;
    border: 1px solid rgba(36,145,255,0.25);
    background:
        radial-gradient(circle at 78% 45%, rgba(0,119,255,0.32), transparent 35%),
        linear-gradient(110deg, rgba(2,10,29,0.98), rgba(4,28,68,0.88));
    box-shadow: 0 15px 55px rgba(0,80,255,0.13);
}

.hero-left {
    position: relative;
    z-index: 2;
    flex: 1;
    min-width: 0;
}

.hero-tag {
    display: inline-block;
    padding: 10px 18px;
    border: 1px solid #1479D8;
    border-radius: 30px;
    background: rgba(12,83,160,0.28);
    color: #DCEBFF;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 22px;
}

.hero h1 {
    color: #FFFFFF;
    font-size: clamp(36px, 4.5vw, 65px);
    line-height: 1.12;
    font-weight: 900;
    letter-spacing: -2px;
    margin-bottom: 20px;
}

.hero h1 span,
.hero-subtitle span {
    color: #16A8FF;
}

.hero-subtitle {
    color: #F1F6FF;
    font-size: clamp(22px, 2.6vw, 34px);
    font-weight: 800;
    line-height: 1.3;
    margin-bottom: 18px;
}

.hero p {
    color: #C3D4EC;
    font-size: 17px;
    line-height: 1.65;
    max-width: 540px;
}

.hero-visual {
    position: relative;
    flex: 0 0 42%;
    min-height: 340px;
    display: flex;
    align-items: center;
    justify-content: center;
    background:
        radial-gradient(circle, rgba(0,136,255,0.25), transparent 65%);
}

.resume-card {
    position: relative;
    z-index: 2;
    width: 235px;
    padding: 27px 23px;
    border-radius: 15px;
    background: linear-gradient(145deg, #F4F8FF, #BDD9FF);
    color: #10264B;
    transform: rotate(-7deg);
    box-shadow: 0 0 40px rgba(0,157,255,0.48);
}

.resume-card h3 {
    color: #10264B;
    text-align: center;
    font-size: 25px;
    margin-bottom: 20px;
}

.resume-card p {
    color: #16345F;
    font-size: 14px;
    font-weight: 700;
    margin: 12px 0;
}

.resume-line {
    height: 8px;
    border-radius: 8px;
    background: #8DB7EE;
    margin: 10px 0;
}

.ai-chip {
    position: absolute;
    z-index: 3;
    right: 0;
    top: 5%;
    width: 100px;
    height: 100px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 3px solid #10A9FF;
    border-radius: 18px;
    background: #062A62;
    color: #23D4FF;
    font-size: 38px;
    font-weight: 900;
    box-shadow: 0 0 35px #007BFF;
}

.hero-orbit {
    position: absolute;
    width: 90%;
    height: 130px;
    border: 4px solid #09B9FF;
    border-radius: 50%;
    transform: rotate(-12deg);
    box-shadow: 0 0 20px #008CFF;
}

.feature-card {
    background: rgba(12,35,72,0.78);
    border: 1px solid #20518D;
    border-radius: 15px;
    padding: 25px;
    min-height: 190px;
    box-shadow: 0 8px 25px rgba(0,80,180,0.12);
}

.feature-card h3 {
    color: #42B8FF;
}

.feature-card p {
    color: #C1D5F0;
}

.section-title {
    color: white;
    font-size: 30px;
    font-weight: 800;
    text-align: center;
    margin-top: 55px;
}

.stButton > button {
    background: linear-gradient(100deg, #087BFA, #00A9FF);
    color: white;
    border: 1px solid #168EFF;
    border-radius: 30px;
    padding: 13px 25px;
    font-weight: 700;
    min-height: 48px;
    box-shadow: 0 0 18px rgba(0,132,255,0.3);
}

.stButton > button:hover {
    background: #086CC2;
    color: white;
    border-color: #45B9FF;
    box-shadow: 0 0 25px rgba(0,150,255,0.55);
}

@media (max-width: 800px) {
    .hero {
        flex-direction: column;
        padding: 35px 22px;
    }

    .hero-visual {
        width: 100%;
        flex-basis: auto;
        min-height: 300px;
    }

    .ai-chip {
        right: 5%;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- PROFESSIONAL NAVIGATION ----------------

if "active_section" not in st.session_state:
    st.session_state.active_section = "Home"
st.markdown("""
<style>
.nav-container {
    background: #142238;
    border: 1px solid #294766;
    border-radius: 14px;
    padding: 12px 20px;
    margin-bottom: 30px;
}

.brand {
    color: #FFFFFF;
    font-size: 22px;
    font-weight: 800;
}

.brand span {
    color: #42B8FF;
}

.nav-caption {
    color: #9EB3CC;
    font-size: 11px;
}
</style>
""", unsafe_allow_html=True)

nav1, nav2, nav3, nav4, nav5 = st.columns(
    [3, 1, 1, 1, 1.3]
)

with nav1:
    st.markdown("""
    <div class="brand">
        📄 AI Resume <span>Analyser Pro</span>
        <div class="nav-caption">
            INTELLIGENT RECRUITMENT PLATFORM
        </div>
    </div>
    """, unsafe_allow_html=True)

with nav2:
    if st.button("Home", use_container_width=True):
        st.session_state.show_login = False

with nav3:
    if st.button("About", use_container_width=True):
        st.session_state.active_section = "About"
        st.rerun()
with nav4:
    if st.button("Features", use_container_width=True):
        st.session_state.active_section = "Features"

with nav5:
    if st.button("Recruiter Login", use_container_width=True):
        st.session_state.show_login = True

# ---------------- FEATURES PAGE ----------------

if st.session_state.active_section == "Features":

    st.markdown(
        '<div class="section-title">Our Platform Features</div>',
        unsafe_allow_html=True
    )

    st.write("Explore the key capabilities of AI Resume Analyser Pro.")

    st.markdown("""
    ### 🤖 AI-Assisted Resume Analysis
    Analyse candidate resumes and identify relevant skills.

    ### 📊 Candidate Comparison
    Compare multiple candidates based on their skill match.

    ### 🎯 Skill Gap Identification
    Identify required skills that are missing from a resume.

    ### 📑 Detailed Reports
    Review candidate analysis and download reports.

    ### 📂 Multiple Resume Upload
    Upload and analyse multiple PDF resumes together.
    """)

    if st.button("Back to Home"):
        st.session_state.active_section = "Home"
        st.rerun()

# ---------------- ABOUT SECTION ----------------

if st.session_state.active_section == "About":

    st.markdown(
        '<div class="section-title">About Our Platform</div>',
        unsafe_allow_html=True
    )

    st.write("""
    AI Resume Analyser Pro is an AI-assisted recruitment
    platform designed to help recruiters analyse resumes,
    identify candidate skills and compare applicants.

    It simplifies preliminary resume screening and helps
    recruiters make informed decisions.
    """)

    if st.button("Back to Home"):
        st.session_state.active_section = "Home"
        st.rerun()

# ---------------- RECRUITER DASHBOARD ----------------

if (
    st.session_state.get("show_dashboard", False)
    and "recruiter_id" in st.session_state
):

    st.divider()

    st.markdown(
        '<div class="section-title">Recruiter Dashboard</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"Welcome, {st.session_state.recruiter_name}!"
    )

    st.caption(
        f"Company: {st.session_state.company_name}"
    )

    st.subheader("📊 Dashboard Overview")

    stats = get_dashboard_stats(
        st.session_state["recruiter_id"]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Resumes",
            stats["total_resumes"]
        )

    with col2:
        st.metric(
            "Candidates Analysed",
            stats["candidates_analysed"]
        )

    with col3:
        st.metric(
            "Job Roles",
            stats["job_roles"]
        )

    st.divider()

    st.subheader("🚀 Resume Analysis")

    st.write(
        "Start analysing candidate resumes based on your job requirements."
    )

    if st.button(
        "Open Resume Analyser",
        use_container_width=True
    ):
        st.switch_page("pages/_Resume_Analyser.py")

    st.divider()

    st.subheader("📂 Your Resume History")

    history = get_resume_history(
        st.session_state["recruiter_id"]
    )

    if history:

        history_display = [
            {
                "Candidate Name": record[0],
                "Resume File": record[1],
                "Job Role": record[2],
                "Match Score": f"{record[3]:.1f}%",
                "Date": record[4]
            }
            for record in history
        ]

        st.dataframe(
            history_display,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No resume analysis history available yet.")

    st.divider()

    if st.button("Logout", use_container_width=True):

        st.session_state.show_dashboard = False
        st.session_state.show_login = False
        st.session_state.show_register = False
        st.session_state.active_section = "Home"

        st.session_state.pop("recruiter_id", None)
        st.session_state.pop("recruiter_name", None)
        st.session_state.pop("company_name", None)

        st.rerun()

    st.stop()

if st.session_state.get("show_register", False):

    st.divider()

    st.markdown(
        '<div class="section-title">Recruiter Registration</div>',
        unsafe_allow_html=True
    )

    st.write("Create your recruiter account.")

    reg_col1, reg_col2, reg_col3 = st.columns([1, 2, 1])

    with reg_col2:

        with st.container(border=True):

            st.subheader("📝 Create Your Account")

            recruiter_name = st.text_input("Recruiter Name")

            company_name = st.text_input("Company Name")

            reg_email = st.text_input("Email Address")

            reg_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            if st.button("Register", use_container_width=True):

                if not all([
                    recruiter_name.strip(),
                    company_name.strip(),
                    reg_email.strip(),
                    reg_password,
                    confirm_password
                ]):
                    st.warning("Please fill all the fields.")

                elif reg_password != confirm_password:
                    st.error("Passwords do not match.")

                elif "@" not in reg_email or "." not in reg_email:
                    st.error("Please enter a valid email address.")

                else:
                    result = register_recruiter(
                        recruiter_name.strip(),
                        company_name.strip(),
                        reg_email.strip(),
                        reg_password
                    )

                    if result == "success":
                        st.success("Registration successful! Please login.")

                        st.session_state.show_register = False
                        st.session_state.show_login = True
                        st.rerun()

                    elif result == "exists":
                        st.error("This email is already registered.")

            if st.button("Back to Login", use_container_width=True):
                st.session_state.show_register = False
                st.session_state.show_login = True
                st.rerun()

    st.stop()

if st.session_state.get("show_login", False):

    st.divider()

    st.markdown(
        '<div class="section-title">Recruiter Login</div>',
        unsafe_allow_html=True
    )

    st.write("Access your recruitment dashboard.")

    login_col1, login_col2, login_col3 = st.columns([1, 2, 1])

    with login_col2:

        with st.container(border=True):

            st.subheader("🔐 Welcome Back")

            st.caption("New recruiter? Create an account to get started.")

            if st.button("Create New Account", use_container_width=True):
                st.session_state.show_register = True
                st.rerun()

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

        if st.button("Login", use_container_width=True):

                if not email or not password:
                    st.warning("Please enter your email and password.")

                else:
                    recruiter = authenticate_recruiter(
                        email,
                        password
                    )

                    if recruiter:

                        st.session_state.show_dashboard = True
                        st.session_state.show_login = False
                        st.session_state.show_register = False

                        st.session_state.recruiter_id = recruiter["id"]
                        st.session_state.recruiter_name = recruiter["name"]
                        st.session_state.company_name = recruiter["company"]

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error(
                            "Invalid email or password. Please try again."
                        )

        if st.button("Back to Home", use_container_width=True):
                st.session_state.show_login = False
                st.session_state.active_section = "Home"
                st.rerun()

    st.stop()

# ---------------- HERO SECTION ----------------

st.html("""
<div class="hero">

<div class="hero-left">

<div class="hero-tag">
🚀 Smart Recruitment • Better Hiring
</div>

<h1>
AI Resume Analyser <span>Pro</span>
</h1>

<div class="hero-subtitle">
Smart Resume Screening &amp;<br>
Candidate Evaluation
</div>

<p>
Analyse resumes, identify candidate skills,
discover skill gaps and simplify recruitment
with intelligent AI technology.
</p>

</div>

<div class="hero-visual">

<div class="hero-orbit"></div>

<div class="resume-card">
<h3>RESUME</h3>
<div class="resume-line"></div>
<div class="resume-line" style="width:75%;"></div>
<p>✓ Skills Match</p>
<p>✓ Skill Gaps</p>
<p>✓ Match Score</p>
<div style="text-align:center;font-size:28px;font-weight:900;">
95%
</div>
</div>

<div class="ai-chip">AI</div>

</div>
</div>
""")

button_col1, button_col2, empty_col = st.columns([1, 1, 2])

with button_col1:
    if st.button("🚀 Get Started", use_container_width=True):
        st.session_state.show_login = True
        st.rerun()

with button_col2:
    if st.button("▶ Learn More", use_container_width=True):
        st.session_state.active_section = "Features"
        st.rerun()


# ---------------- FEATURES ----------------  

st.markdown('<div id="features"></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-title">Powerful Recruitment Features</div>',
    unsafe_allow_html=True
)

st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-card">
        <h3>🤖 AI Resume Analysis</h3>
        <p>Evaluate resumes using AI-assisted skill matching
        and identify relevant candidate capabilities.</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card">
        <h3>📊 Candidate Comparison</h3>
        <p>Compare multiple candidates and understand
        their matching skills and resume completeness.</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card">
        <h3>📑 Detailed Reports</h3>
        <p>Generate structured candidate reports and
        download analysis results for review.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div id="about"></div>', unsafe_allow_html=True)
# ---------------- HOW IT WORKS ----------------

st.markdown(
    '<div class="section-title">How It Works</div>',
    unsafe_allow_html=True
)

st.write("")

steps = st.columns(4)

step_data = [
    ("01", "Select Job", "Choose a department and target job role."),
    ("02", "Upload Resumes", "Upload candidate resumes in PDF format."),
    ("03", "Analyse Skills", "Identify matched skills and skill gaps."),
    ("04", "Review Results", "Compare candidates and download reports.")
]

for column, data in zip(steps, step_data):
    with column:
        st.markdown(f"""
        <div class="feature-card">
            <h3>{data[0]}</h3>
            <b>{data[1]}</b>
            <p>{data[2]}</p>
        </div>
        """, unsafe_allow_html=True)


# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div style="text-align:center; color:#91A5BC; padding:20px;">
    <h3>AI Resume Analyser Pro</h3>
    <p>Intelligent Resume Screening & Candidate Evaluation</p>
    <p style="color:#55B9FF; font-weight:600;">
    Developed by Santhosh Kumar
</p>
<p>AI&DS Engineering</p>
    <p>© 2026 AI Resume Analyser Pro. All rights reserved.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- LOGIN PLACEHOLDER ----------------

