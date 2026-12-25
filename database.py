import streamlit as st
import hashlib
import secrets
import hmac
from supabase import create_client


# SUPABASE CONNECTION

@st.cache_resource
def get_connection():

    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]

    return create_client(url, key)


# CHECK DATABASE TABLES ONLY ONCE

@st.cache_resource
def _check_database_tables():

    supabase = get_connection()

    supabase.table("recruiters").select("id").limit(1).execute()
    supabase.table("resume_records").select("id").limit(1).execute()

    return True


def create_tables():

    _check_database_tables()


# SAVE RESUME RECORD

def save_resume_record(
    name,
    filename,
    job_role,
    match_score,
    recruiter_id,
    storage_path=None
):

    supabase = get_connection()

    supabase.table("resume_records").insert({
        "candidate_name": name,
        "filename": filename,
        "job_role": job_role,
        "match_score": match_score,
        "recruiter_id": recruiter_id,
        "storage_path": storage_path
    }).execute()

    # Refresh dashboard data after saving
    st.cache_data.clear()


# GET DASHBOARD STATISTICS

@st.cache_data(ttl=15)
def get_dashboard_stats(recruiter_id):

    supabase = get_connection()

    response = (
        supabase.table("resume_records")
        .select("candidate_name, job_role")
        .eq("recruiter_id", recruiter_id)
        .execute()
    )

    records = response.data

    total_resumes = len(records)

    candidates_analysed = len(set(
        row["candidate_name"]
        for row in records
        if row["candidate_name"]
    ))

    job_roles = len(set(
        row["job_role"]
        for row in records
        if row["job_role"]
    ))

    return {
        "total_resumes": total_resumes,
        "candidates_analysed": candidates_analysed,
        "job_roles": job_roles
    }


# GET RESUME HISTORY

@st.cache_data(ttl=15)
def get_resume_history(recruiter_id):

    supabase = get_connection()

    response = (
        supabase.table("resume_records")
        .select(
            "candidate_name, filename, job_role, match_score, created_at"
        )
        .eq("recruiter_id", recruiter_id)
        .order("created_at", desc=True)
        .execute()
    )

    records = []

    for row in response.data:

        records.append((
            row["candidate_name"],
            row["filename"],
            row["job_role"],
            row["match_score"],
            row["created_at"]
        ))

    return records


# REGISTER RECRUITER

def register_recruiter(name, company, email, password):

    supabase = get_connection()

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    try:

        supabase.table("recruiters").insert({
            "recruiter_name": name,
            "company_name": company,
            "email": email.strip().lower(),
            "password_hash": password_hash,
            "password_salt": salt
        }).execute()

        return "success"

    except Exception as error:

        if (
            "duplicate key" in str(error).lower()
            or "unique constraint" in str(error).lower()
        ):
            return "exists"

        raise error


# VERIFY RECRUITER LOGIN

def authenticate_recruiter(email, password):

    supabase = get_connection()

    response = (
        supabase.table("recruiters")
        .select(
            "id, recruiter_name, company_name, password_hash, password_salt"
        )
        .eq("email", email.strip().lower())
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    recruiter = response.data[0]

    recruiter_id = recruiter["id"]
    name = recruiter["recruiter_name"]
    company = recruiter["company_name"]
    stored_hash = recruiter["password_hash"]
    salt = recruiter["password_salt"]

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    if hmac.compare_digest(entered_hash, stored_hash):

        return {
            "id": recruiter_id,
            "name": name,
            "company": company
        }

    return None


# UPLOAD RESUME PDF TO SUPABASE STORAGE

def upload_resume_to_storage(uploaded_file, recruiter_id):

    supabase = get_connection()

    file_path = (
        f"{recruiter_id}/"
        f"{secrets.token_hex(8)}_{uploaded_file.name}"
    )

    supabase.storage.from_("resumes").upload(
        path=file_path,
        file=uploaded_file.getvalue(),
        file_options={
            "content-type": "application/pdf",
            "upsert": "false"
        }
    )

    return file_path