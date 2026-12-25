import sqlite3
import hashlib
import secrets
import hmac


# DATABASE CONNECTION

def get_connection():
    return sqlite3.connect("resume_analyser.db")


# CREATE DATABASE TABLES

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            filename TEXT,
            job_role TEXT,
            match_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recruiters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recruiter_name TEXT NOT NULL,
            company_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add recruiter_id to existing resume table if missing

    cursor.execute("PRAGMA table_info(resume_records)")
    columns = [column[1] for column in cursor.fetchall()]

    if "recruiter_id" not in columns:
        cursor.execute("""
            ALTER TABLE resume_records
            ADD COLUMN recruiter_id INTEGER
        """)

    conn.commit()
    conn.close()

def save_resume_record(name, filename, job_role, match_score, recruiter_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO resume_records
        (candidate_name, filename, job_role, match_score, recruiter_id)
        VALUES (?, ?, ?, ?, ?)
    """, (name, filename, job_role, match_score, recruiter_id))

    conn.commit()
    conn.close()

# GET DASHBOARD STATISTICS

def get_dashboard_stats(recruiter_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM resume_records WHERE recruiter_id = ?",
        (recruiter_id,)
    )
    total_resumes = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(DISTINCT candidate_name) FROM resume_records WHERE recruiter_id = ?",
        (recruiter_id,)
    )
    candidates_analysed = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(DISTINCT job_role) FROM resume_records WHERE recruiter_id = ?",
        (recruiter_id,)
    )
    job_roles = cursor.fetchone()[0]

    conn.close()

    return {
        "total_resumes": total_resumes,
        "candidates_analysed": candidates_analysed,
        "job_roles": job_roles
    }

def get_resume_history(recruiter_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT candidate_name, filename, job_role,
               match_score, created_at
        FROM resume_records
        WHERE recruiter_id = ?
        ORDER BY created_at DESC
    """, (recruiter_id,))

    records = cursor.fetchall()

    conn.close()

    return records


# REGISTER RECRUITER

def register_recruiter(name, company, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    try:
        cursor.execute("""
            INSERT INTO recruiters
            (recruiter_name, company_name, email, password_hash, password_salt)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            company,
            email.strip().lower(),
            password_hash,
            salt
        ))

        conn.commit()
        return "success"

    except sqlite3.IntegrityError:
        return "exists"

    finally:
        conn.close()


# VERIFY RECRUITER LOGIN

def authenticate_recruiter(email, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, recruiter_name, company_name,
               password_hash, password_salt
        FROM recruiters
        WHERE email = ?
    """, (email.strip().lower(),))

    recruiter = cursor.fetchone()
    conn.close()

    if recruiter is None:
        return None

    recruiter_id, name, company, stored_hash, salt = recruiter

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