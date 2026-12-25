import streamlit as st
import re


# --------------------------------------------------
# LOAD AI MODEL
# --------------------------------------------------

@st.cache_resource
def get_model():

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


# --------------------------------------------------
# CACHE REQUIRED SKILL EMBEDDINGS
# --------------------------------------------------

@st.cache_resource
def get_skill_embeddings(required_skills):

    model = get_model()

    return model.encode(
        list(required_skills),
        convert_to_tensor=True,
        normalize_embeddings=True
    )


# --------------------------------------------------
# SEMANTIC SIMILARITY
# --------------------------------------------------

def calculate_semantic_similarity(resume_text, job_description):

    if not resume_text or not job_description:
        return 0.0

    from sentence_transformers import util

    model = get_model()

    embeddings = model.encode(
        [resume_text, job_description],
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    similarity = util.cos_sim(
        embeddings[0],
        embeddings[1]
    ).item()

    percentage = max(0, min(100, similarity * 100))

    return round(percentage, 2)


# --------------------------------------------------
# AI SKILL MATCHING
# --------------------------------------------------

def analyze_skill_match(resume_text, required_skills, threshold=0.45):

    if not resume_text or not required_skills:
        return {
            "matched_skills": [],
            "missing_skills": required_skills or [],
            "match_percentage": 0,
            "skill_details": {}
        }

    from sentence_transformers import util

    model = get_model()

    # Split resume into sentences

    sentences = [
        sentence.strip()
        for sentence in re.split(r"[\n.!?;]+", resume_text)
        if sentence.strip()
    ]

    if not sentences:
        sentences = [resume_text]

    # Encode resume sentences

    resume_embeddings = model.encode(
        sentences,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    # Reuse cached required skill embeddings

    skill_embeddings = get_skill_embeddings(
        tuple(required_skills)
    )

    # Calculate similarity

    similarities = util.cos_sim(
        skill_embeddings,
        resume_embeddings
    )

    matched_skills = []
    missing_skills = []
    skill_details = {}

    for i, skill in enumerate(required_skills):

        best_score = float(similarities[i].max().item())

        exact_match = re.search(
    r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])",
    resume_text.lower()
) is not None

        is_matched = exact_match or best_score >= threshold

        skill_details[skill] = {
            "similarity": round(best_score * 100, 2),
            "matched": is_matched
        }

        if is_matched:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    percentage = (
        len(matched_skills) / len(required_skills)
    ) * 100

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": round(percentage, 2),
        "skill_details": skill_details
    }