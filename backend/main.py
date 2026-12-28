import os
from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer("all-MiniLM-L6-v2")
import re
from fastapi import FastAPI, UploadFile, File, Form
from pypdf import PdfReader
from docx import Document
from google import genai
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)
def fix_spaced_text(text):
    text = re.sub(
        r'(?<!\w)([a-zA-Z])(?:\s+([a-zA-Z])){2,}(?!\w)',
        lambda m: re.sub(r'\s+', '', m.group(0)),
        text
    )

    return text
def clean_text(text):
    text = text.lower()
    text = " ".join(text.split())

    return text
def normalize_aliases(text):
    for alias, skill in SKILL_ALIASES.items():
        text = text.replace(alias, skill)

    return text

def extract_keywords(text):
    text = clean_text(text)

    # Fix common corrupted / merged words
    replacements = {
        "postgresqlqlql": "postgresql",
        "componentypescript": "component",
        "conceptypescript": "concept",
        "datasetypescript": "dataset",
        "scriptypescript": "script",
        "projectypescript": "project",
        "elementypescript": "element",
        "htmachine": "machine",
        "learning5": "learning",
    }

    for wrong, correct in replacements.items():
        text = text.replace(wrong, correct)

    # Important technical / job-related terms
    important_keywords = {
        "python",
        "java",
        "javascript",
        "typescript",
        "react",
        "angular",
        "vue",
        "html",
        "css",
        "sql",
        "mysql",
        "postgresql",
        "mongodb",
        "redis",
        "fastapi",
        "flask",
        "django",
        "node.js",
        "node",
        "express",
        "rest api",
        "restful api",
        "api",
        "apis",
        "git",
        "github",
        "docker",
        "kubernetes",
        "aws",
        "azure",
        "gcp",
        "cloud",
        "machine learning",
        "deep learning",
        "artificial intelligence",
        "nlp",
        "computer vision",
        "tensorflow",
        "pytorch",
        "scikit-learn",
        "opencv",
        "pandas",
        "numpy",
        "llm",
        "generative ai",
        "rag",
        "langchain",
        "data structures",
        "algorithms",
        "object-oriented programming",
        "oop",
        "unit testing",
        "testing",
        "debugging",
        "version control",
        "frontend",
        "backend",
        "full stack",
        "full-stack",
        "ui/ux",
        "figma",
        "tailwind",
        "streamlit",
        "flask",
        "fastapi",
        "ci/cd",
        "rest",
        "json",
        "linux",
        "microservices",
        "database",
        "databases",
        "containerization",
    }

    found_keywords = []

    for keyword in important_keywords:
        if keyword in text:
            found_keywords.append(keyword)

    return sorted(set(found_keywords))
def compare_keywords(resume_text, job_keywords):
    matched_keywords = []
    missing_keywords = []

    for keyword in job_keywords:
        if keyword in resume_text:
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)

    return matched_keywords, missing_keywords
def calculate_keyword_relevance(keyword_frequency):
    relevance = {}

    if not keyword_frequency:
        return relevance

    max_frequency = max(keyword_frequency.values())

    for keyword, frequency in keyword_frequency.items():

        score = frequency / max_frequency

        relevance[keyword] = round(score, 2)

    return relevance
def calculate_weighted_keyword_score(
    matched_keywords,
    keyword_relevance
):
    if not keyword_relevance:
        return 0

    total_weight = sum(
        keyword_relevance.values()
    )

    matched_weight = 0

    for keyword in matched_keywords:
        matched_weight += keyword_relevance.get(
            keyword,
            0
        )

    if total_weight == 0:
        return 0

    score = (
        matched_weight / total_weight
    ) * 100

    return round(score, 2)
def calculate_keyword_frequency(text, keywords):
    keyword_frequency = {}

    for keyword in keywords:
        count = text.count(keyword)

        keyword_frequency[keyword] = count

    return keyword_frequency
def calculate_keyword_score(matched_keywords, job_keywords):
    if not job_keywords:
        return 0

    score = (
        len(matched_keywords) / len(job_keywords)
    ) * 100

    return round(score, 2)
def extract_job_title(job_description):
    patterns = [
        r"job title\s*:\s*(.*?)(?=\s*[\.:]?\s*(?:required skills|requirements|skills|skill|responsibilities|qualifications)\s*:|$)",
        
        r"position\s*:\s*(.*?)(?=\s*[\.:]?\s*(?:required skills|requirements|skills|skill|responsibilities|qualifications)\s*:|$)",
        
        r"role\s*:\s*(.*?)(?=\s*[\.:]?\s*(?:required skills|requirements|skills|skill|responsibilities|qualifications)\s*:|$)",
        
        r"position/role\s*:\s*(.*?)(?=\s*[\.:]?\s*(?:required skills|requirements|skills|skill|responsibilities|qualifications)\s*:|$)"
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            job_description,
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip(" .,;:-")

    return None
def extract_resume_header(resume_text):
    match = re.search(
        r"^(.*?)professional summary",
        resume_text,
        re.IGNORECASE
    )

    if not match:
        return ""

    header = match.group(1).strip()

    # Remove phone numbers
    header = re.sub(r"\b(?:\+?\d[\d\s().-]{8,}\d)\b", "", header)

    # Remove email addresses
    header = re.sub(r"\S+@\S+\.\S+", "", header)

    # Remove LinkedIn URLs
    header = re.sub(
        r"\S*linkedin\.com/\S*",
        "",
        header,
        flags=re.IGNORECASE
    )

    # Remove portfolio / website URLs
    header = re.sub(
        r"\b(?:https?://)?(?:www\.)?\S+\.(?:com|in|io|dev|me)\S*\b",
        "",
        header,
        flags=re.IGNORECASE
    )

    # Remove common labels
    header = re.sub(
        r"\bportfolio\s*:\s*",
        "",
        header,
        flags=re.IGNORECASE
    )

    # Remove separator characters
    header = re.sub(r"[•|]+", " ", header)

    # Clean spaces
    header = " ".join(header.split())

    return header
def extract_resume_title(resume_header):
    words = resume_header.split()

    for i, word in enumerate(words):

        if word.lower() in JOB_TITLE_KEYWORDS:

            title_words = []

            j = i

            while j >= 0:
                current_word = words[j].lower()

                # Stop before the person's name
                if j < i and j <= 1:
                    break

                title_words.insert(0, words[j])

                j -= 1

            return " ".join(title_words)

    return None
def compare_job_title(job_title, resume_title):
    if not job_title or not resume_title:
        return 0

    job_words = set(job_title.lower().split())
    resume_words = set(resume_title.lower().split())

    matched_words = job_words.intersection(resume_words)

    score = (len(matched_words) / len(job_words)) * 100

    return round(score, 2)
SKILLS = [
    # Programming
    "python",
    "java",
    "javascript",
    "typescript",
    "c++",
    "c#",

    # Frontend
    "html",
    "css",
    "react",
    "angular",
    "vue",
    "next.js",
    "tailwind css",
    "bootstrap",

    # Backend
    "fastapi",
    "flask",
    "django",
    "node.js",
    "express.js",
    "rest api",
    "graphql",

    # Databases
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "redis",

    # AI / ML
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "opencv",
    "natural language processing",
    "computer vision",
    "generative ai",

    # Tools / DevOps
    "git",
    "github",
    "docker",
    "aws",
    "azure",
    "vercel",
    "render"
]
KEY_PHRASES = [
    "machine learning",
    "deep learning",
    "computer vision",
    "natural language processing",
    "rest api",
    "generative ai",
    "large language models",
    "data science",
    "model training",
    "model deployment",
]
SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "node": "node.js",
    "nodejs": "node.js",
    "reactjs": "react",
    "nextjs": "next.js",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "ml": "machine learning",
    "dl": "deep learning",
    "cv": "computer vision",
    "nlp": "natural language processing",
    "genai": "generative ai",
    "html5" : "html",
    "css3": "css",
}
STOP_WORDS = {
    "the",
    "and",
    "with",
    "for",
    "a",
    "an",
    "to",
    "of",
    "in",
    "on",
    "is",
    "are",
    "be",
    "as",
    "by",
    "from",
    "or",
    "this",
    "that",
}
JOB_TITLE_KEYWORDS = [
    "engineer",
    "developer",
    "executive",
    "analyst",
    "intern",
    "specialist",
    "manager",
    "consultant",
    "designer",
    "architect",
    "scientist",
    "administrator",
    "coordinator",
    "associate",
    "researcher",
    "technician",
    "lead",
    "director",
]
RESUME_SECTIONS = [
    "education",
    "experience",
    "projects",
    "skills"
]
SECTION_ALIASES = {
    "skills": [
        "skills",
        "technical skills",
        "technical skill"
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience"
    ],

    "projects": [
        "projects",
        "academic projects",
        "personal projects"
    ],

    "education": [
        "education",
        "academic background"
    ],

    "certifications": [
        "certifications",
        "certificates"
    ]
}
def extract_skills(text):
    found_skills = []

    for skill in SKILLS:
        if skill_matches(text, skill):
            found_skills.append(skill)

    for alias, skill in SKILL_ALIASES.items():
        if skill_matches(text, alias) and skill not in found_skills:
            found_skills.append(skill)

    return found_skills
def extract_skill_priority(job_description):
    required_text = job_description
    preferred_text = ""

    preferred_keywords = [
        "preferred",
        "nice to have",
        "good to have",
        "plus",
        "bonus"
    ]

    for keyword in preferred_keywords:
        if keyword in job_description:
            parts = job_description.split(keyword, 1)

            required_text = parts[0]
            preferred_text = parts[1]

            break

    required_skills = extract_skills(required_text)
    preferred_skills = extract_skills(preferred_text)

    return required_skills, preferred_skills
def skill_matches(text, skill):
    if skill in ["c++", "c#"]:
        return re.search(re.escape(skill), text) is not None

    pattern = r"\b" + re.escape(skill) + r"\b"

    return re.search(pattern, text) is not None
def extract_sections(text):

    normalized_text = text.lower()

    # Fix common spaced PDF headings
    normalized_text = normalized_text.replace(
        "t e c h n i c a l s k i l l s",
        "technical skills"
    )

    normalized_text = normalized_text.replace(
        "s k i l l s",
        "skills"
    )

    normalized_text = normalized_text.replace(
        "p r o j e c t s",
        "projects"
    )

    normalized_text = normalized_text.replace(
        "e d u c a t i o n",
        "education"
    )

    normalized_text = normalized_text.replace(
        "e x p e r i e n c e",
        "experience"
    )

    normalized_text = normalized_text.replace(
        "p r o f e s s i o n a l s u m m a r y",
        "professional summary"
    )

    found_sections = []

    for section, aliases in SECTION_ALIASES.items():

        for alias in aliases:

            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, normalized_text):
                found_sections.append(section)
                break

    return found_sections
def calculate_structure_score(resume_sections):
    important_sections = [
        "education",
        "experience",
        "projects",
        "skills"
    ]

    matched_sections = 0

    for section in important_sections:
        if section in resume_sections:
            matched_sections += 1

    score = (
        matched_sections / len(important_sections)
    ) * 100

    return round(score, 2)
def calculate_ats_score(
    weighted_skill_score,
    keyword_score,
    title_match_score,
    structure_score
):
    score = (
        weighted_skill_score * 0.40
        + keyword_score * 0.25
        + title_match_score * 0.20
        + structure_score * 0.15
    )

    return round(score, 2)
def compare_skills(resume_skills, job_skills):
    matched_skills = []
    missing_skills = []

    for skill in job_skills:
        if skill in resume_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    return matched_skills, missing_skills
def compare_skill_priority(resume_skills, required_skills, preferred_skills):
    matched_required = []
    missing_required = []

    matched_preferred = []
    missing_preferred = []

    for skill in required_skills:
        if skill in resume_skills:
            matched_required.append(skill)
        else:
            missing_required.append(skill)

    for skill in preferred_skills:
        if skill in resume_skills:
            matched_preferred.append(skill)
        else:
            missing_preferred.append(skill)

    return (
        matched_required,
        missing_required,
        matched_preferred,
        missing_preferred
    )
def calculate_weighted_skill_score(
    matched_required,
    required_skills,
    matched_preferred,
    preferred_skills
):
    if required_skills:
        required_score = (
            len(matched_required) / len(required_skills)
        ) * 100
    else:
        required_score = 100

    if preferred_skills:
        preferred_score = (
            len(matched_preferred) / len(preferred_skills)
        ) * 100
    else:
        preferred_score = 100

    weighted_score = (
        required_score * 0.70
        + preferred_score * 0.30
    )

    return round(weighted_score, 2)
def calculate_match_score(matched_skills, job_skills):
    if not job_skills:
        return 0

    score = (len(matched_skills) / len(job_skills)) * 100

    return round(score, 2)


def calculate_ats_score(
    weighted_skill_score,
    keyword_score,
    title_match_score,
    structure_score,
    semantic_score
):
    score = (
        weighted_skill_score * 0.30
        + keyword_score * 0.20
        + semantic_score * 0.25
        + title_match_score * 0.15
        + structure_score * 0.10
    )

    return round(score, 2)
def calculate_semantic_similarity(resume_text, job_description):
    resume_embedding = model.encode(resume_text)
    job_embedding = model.encode(job_description)

    similarity = util.cos_sim(
        resume_embedding,
        job_embedding
    )

    return round(float(similarity[0][0]) * 100, 2)
def analyze_resume_quality(
    resume_text,
    resume_sections,
    resume_title
):
    checks = {}

    # Contact information
    checks["email"] = bool(
        re.search(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            resume_text
        )
    )

    checks["phone"] = bool(
        re.search(
            r"\b\d{10}\b",
            resume_text
        )
    )

    # Important sections
    checks["summary"] = (
        "summary" in resume_text
        or "professional summary" in resume_text
    )

    checks["skills_section"] = (
        "skills" in resume_sections
    )

    checks["education_section"] = (
        "education" in resume_sections
    )

    checks["experience_or_projects"] = (
        "experience" in resume_sections
        or "projects" in resume_sections
    )

    # Resume title
    checks["resume_title"] = bool(resume_title)

    # Basic content check
    word_count = len(resume_text.split())

    checks["reasonable_length"] = (
        150 <= word_count <= 1500
    )

    return checks
def generate_ai_recommendations(recommendation_data):

    prompt = f"""
You are an AI Resume and Job Match Analyzer.

Analyze the following resume-job analysis data and provide
practical recommendations for improving the resume for the
target job.

Focus on:

1. Missing required skills
2. Missing preferred skills
3. Missing keywords
4. Job title alignment
5. Semantic similarity
6. Resume structure
7. Resume quality issues

Rules:
- Do not invent skills or experience.
- Do not tell the candidate to falsely claim experience.
- Prioritize the most important improvements.
- Keep recommendations specific to this job.
- Give concise, actionable advice.

Analysis data:

{recommendation_data}

Return the response using these sections:

Priority Improvements
Skills to Develop
Resume Improvements
Keyword Improvements
Job Alignment
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
@app.post("/analyze")
def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    original_job_description = job_description

    # -----------------------------
    # Extract resume text
    # -----------------------------

    if resume.filename.endswith(".pdf"):
        pdf_reader = PdfReader(resume.file)

        resume_text = ""

        for page in pdf_reader.pages:
            resume_text += page.extract_text() or ""

            resume_text = fix_spaced_text(resume_text)

    else:
        return {
            "error": "Only PDF and DOCX files are supported"
        }

    # -----------------------------
    # Resume sections
    # -----------------------------

    resume_sections = extract_sections(resume_text)
    print("RESUME TEXT:")
    print(resume_text)

    structure_score = calculate_structure_score(
        resume_sections
    )

    # -----------------------------
    # Clean resume text
    # -----------------------------

    resume_text = clean_text(resume_text)
    

    # -----------------------------
    # Resume title
    # -----------------------------

    resume_header = extract_resume_header(
        resume_text
    )

    resume_title = extract_resume_title(
        resume_header
    )
    resume_quality = analyze_resume_quality(
    resume_text,
    resume_sections,
    resume_title
)

    # -----------------------------
    # Job title comparison
    # -----------------------------

    job_title = extract_job_title(
        original_job_description
    )

    title_match_score = compare_job_title(
        job_title,
        resume_title
    )

    # -----------------------------
    # Job description processing
    # -----------------------------

    job_description = clean_text(
        job_description
    )

    job_description = normalize_aliases(
        job_description
    )
    job_description = normalize_aliases(
    job_description
)
    semantic_score = calculate_semantic_similarity(
    resume_text,
    job_description
)

    # -----------------------------
    # Keyword analysis
    # -----------------------------

    job_keywords = extract_keywords(
        job_description
    )
    keyword_frequency = calculate_keyword_frequency(
    job_description,
    job_keywords
)
    keyword_relevance = calculate_keyword_relevance(
    keyword_frequency
)
    

    matched_keywords, missing_keywords = compare_keywords(
        resume_text,
        job_keywords
    )
    weighted_keyword_score = calculate_weighted_keyword_score(
    matched_keywords,
    keyword_relevance
)

    keyword_score = calculate_keyword_score(
        matched_keywords,
        job_keywords
    )

    # -----------------------------
    # Required / Preferred skills
    # -----------------------------

    required_skills, preferred_skills = extract_skill_priority(
        job_description
    )

    resume_skills = extract_skills(
        resume_text
    )

    job_skills = extract_skills(
        job_description
    )

    matched_required, missing_required, matched_preferred, missing_preferred = compare_skill_priority(
        resume_skills,
        required_skills,
        preferred_skills
    )

    # -----------------------------
    # Skill comparison
    # -----------------------------

    matched_skills, missing_skills = compare_skills(
        resume_skills,
        job_skills
    )

    weighted_skill_score = calculate_weighted_skill_score(
        matched_required,
        required_skills,
        matched_preferred,
        preferred_skills
    )

    match_score = calculate_match_score(
        matched_skills,
        job_skills
    )

    # -----------------------------
    # Overall ATS score
    # -----------------------------
    recommendation_data = {
    "job_title": job_title,
    "resume_title": resume_title,

    "missing_required_skills": missing_required,
    "missing_preferred_skills": missing_preferred,

    "missing_keywords": missing_keywords,

    "title_match_score": title_match_score,
    "semantic_score": semantic_score,
    "structure_score": structure_score,

    "resume_quality": resume_quality
}
    ai_recommendations = generate_ai_recommendations(
    recommendation_data
)
    ats_score = calculate_ats_score(
    weighted_skill_score,
    keyword_score,
    title_match_score,
    structure_score,
    semantic_score
)

    # -----------------------------
    # Return analysis
    # -----------------------------

    return {
        "filename": resume.filename,

        "resume_text": resume_text,

        "job_description": job_description,

        "resume_header": resume_header,

        "resume_title": resume_title,
        "resume_quality": resume_quality,

        "job_title": job_title,
        "semantic_score": semantic_score,

        "title_match_score": title_match_score,

        "resume_sections": resume_sections,

        "structure_score": structure_score,

        "resume_skills": resume_skills,

        "job_skills": job_skills,

        "required_skills": required_skills,

        "preferred_skills": preferred_skills,

        "matched_required": matched_required,

        "missing_required": missing_required,

        "matched_preferred": matched_preferred,

        "missing_preferred": missing_preferred,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "weighted_skill_score": weighted_skill_score,

        "match_score": match_score,

        "job_keywords": job_keywords,
        "keyword_frequency": keyword_frequency,
        "keyword_relevance": keyword_relevance,

        "matched_keywords": matched_keywords,
        "weighted_keyword_score": weighted_keyword_score,

        "missing_keywords": missing_keywords,

        "keyword_score": keyword_score,

        "ats_score": ats_score,
        "ai_recommendations": ai_recommendations

    }
