"""Compare resume and job-description text using skills and TF-IDF."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.text_processor import extract_skills, normalize_text


def calculate_text_similarity(resume_text: str, job_description: str) -> int:
    """Return a 0-100 similarity score based on shared word/phrase weights."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))

    try:
        text_vectors = vectorizer.fit_transform([resume_text, job_description])
    except ValueError:
        # This can happen when the text contains no usable words, such as punctuation only.
        return 0

    similarity = cosine_similarity(text_vectors[0:1], text_vectors[1:2])[0][0]
    return round(float(similarity) * 100)


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """Return detected skills, missing skills, and text similarity."""
    resume_text = normalize_text(resume_text)
    job_description = normalize_text(job_description)

    if not resume_text:
        raise ValueError("No readable resume text was found in the PDF.")
    if not job_description:
        raise ValueError("Please provide a job description to analyze.")

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)
    matching_skills = sorted(set(resume_skills) & set(job_skills), key=str.casefold)
    missing_skills = sorted(set(job_skills) - set(resume_skills), key=str.casefold)
    text_similarity = calculate_text_similarity(resume_text, job_description)

    if job_skills:
        match_percentage = round(len(matching_skills) / len(job_skills) * 100)
        match_basis = "recognized skills in the job description"
    else:
        match_percentage = text_similarity
        match_basis = "text similarity because no catalogued skills were detected"

    return {
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
        "match_basis": match_basis,
        "text_similarity": text_similarity,
    }
