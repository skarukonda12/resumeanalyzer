from fastapi import FastAPI, UploadFile, File
import nltk
from nltk.corpus import stopwords
from pypdf import PdfReader
import re
import psycopg2
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import google.generativeai as genai
import os
from kafka import KafkaProducer
import json
producer=KafkaProducer(
        bootstrap_servers="kafka:9092",
        value_serializer=lambda v:json.dumps(v).encode("utf-8")
    )
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)
app = FastAPI(title="AI Resume Analyzer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174",
                      "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
conn = psycopg2.connect(
    host="postgres",
    database="resume_analyzer",
    user="shivaprasadreddy",
    password="password"
)

cursor = conn.cursor()

nltk.download("stopwords")
stop_words = set(stopwords.words("english"))



SKILLS = {
    "python", "sql", "kafka", "docker", "postgresql",
    "fastapi", "airflow", "aws", "azure", "spark",
    "pandas", "numpy", "git"
}


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)
    return text

def llmfeedback(score, matched_skills, required_skills):
    try:
        model = genai.GenerativeModel("gemini-2.0-flash")

        prompt = f"""
        You are an ATS resume advisor.

        ATS Score: {score}
        Matched Skills: {list(matched_skills)}
        Missing Skills: {list(required_skills)}

        Give short, practical resume improvement feedback.
        Tell the user what skills to highlight and what missing skills to add only if they truly have experience.
        """

        response = model.generate_content(prompt)

        return response.text

    except Exception as e:
        return f"AI feedback unavailable: {str(e)}"

@app.get("/")
def home():
    return {"message": "check your chances"}


@app.post("/analyze")
async def analyze(
    resume_file: UploadFile = File(...),
    job_file: UploadFile = File(...)
):
    resume_reader = PdfReader(resume_file.file)
    job_reader = PdfReader(job_file.file)

    resume_text = ""
    job_text = ""

    for page in resume_reader.pages:
        resume_text += page.extract_text() or ""

    for page in job_reader.pages:
        job_text += page.extract_text() or ""

    resume_words = set(clean_text(resume_text).split()) - stop_words
    job_words = set(clean_text(job_text).split()) - stop_words

    resume_skills = resume_words.intersection(SKILLS)
    job_skills = job_words.intersection(SKILLS)

    matched_skills = resume_skills.intersection(job_skills)
    required_skills = job_skills.difference(resume_skills)

    if len(job_skills) == 0:
        score = 0
    else:
        score = round((len(matched_skills) / len(job_skills)) * 100, 2)
    llm_feedback = "AI feedback disabled in Docker mode. ATS feedback generated successfully."

    if score >= 80:
        feedback = "Strong match. Your resume aligns well with the job description."
    elif score >= 50:
        feedback = "Moderate match. Add the missing skills if you have experience with them."
    else:
        feedback = "Low match. Your resume needs stronger alignment with this job description."

    try:
        cursor.execute(
            """
            INSERT INTO resume_score
            (filename, score, matched_skills, required_skills, feedback,llmfeedback)
            VALUES (%s, %s, %s, %s, %s,%s)
            """,
            (
                resume_file.filename,
                score,
                ",".join(matched_skills),
                ",".join(required_skills),
                feedback,
                llm_feedback
            )
        )

        conn.commit()
        event = {
        "filename": resume_file.filename,
        "score": score,
        "matched_skills": list(matched_skills),
        "missing_skills": list(required_skills),
        "feedback": feedback,
        "llm_feedback": llm_feedback
         }
        producer.send("resume_analysis_events",event)
        producer.flush()
        
    except Exception as e:
        conn.rollback()
        return {"error": str(e)}

    return {
        "resume_filename": resume_file.filename,
        "job_filename": job_file.filename,
        "score": score,
        "resume_skills": list(resume_skills),
        "job_required_skills": list(job_skills),
        "matched_skills": list(matched_skills),
        "missing_skills": list(required_skills),
        "feedback": feedback,
        "llm_feedback":llm_feedback,
        "message": "Resume analyzed successfully"
    }

@app.get("/history")
def get_history():
    cursor.execute(
        """
        SELECT id, filename, score, matched_skills, required_skills, feedback, created_at
        FROM resume_score
        ORDER BY created_at DESC
        """
    )

    rows = cursor.fetchall()

    history = []

    for row in rows:
        history.append({
            "id": row[0],
            "filename": row[1],
            "score": row[2],
            "matched_skills": row[3],
            "required_skills": row[4],
            "feedback": row[5],
            "created_at": row[6]
        })

    return history

@app.get("/analytics")
def analytics():

    cursor.execute("SELECT COUNT(*) FROM resume_score")
    total_resumes = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(score) FROM resume_score")
    average_score = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(score) FROM resume_score")
    highest_score = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(score) FROM resume_score")
    lowest_score = cursor.fetchone()[0]

    return {
        "total_resumes": total_resumes,
        "average_score": round(average_score, 2) if average_score else 0,
        "highest_score": highest_score,
        "lowest_score": lowest_score
    }