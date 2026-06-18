# AI Resume Analyzer

## Overview

AI Resume Analyzer is a full-stack application that analyzes a candidate's resume against a job description and generates an ATS (Applicant Tracking System) score. The system identifies matched skills, missing skills, stores analysis history in PostgreSQL, and publishes resume analysis events to Apache Kafka for downstream processing.

The application is fully containerized using Docker and Docker Compose.

---

## Architecture

Resume PDF + Job Description PDF

↓

React Frontend

↓

FastAPI Backend

↓

ATS Scoring Engine

↓

PostgreSQL Database

↓

Apache Kafka Producer

↓

Kafka Consumer

---

## Tech Stack

### Frontend

* React
* Axios
* CSS

### Backend

* FastAPI
* Python
* NLTK
* PyPDF

### Database

* PostgreSQL

### Messaging

* Apache Kafka

### Containerization

* Docker
* Docker Compose

### AI Integration

* Google Gemini API (Optional)

---

## Features

### Resume Analysis

* Upload Resume PDF
* Upload Job Description PDF
* Extract text from PDFs
* Calculate ATS score
* Identify matched skills
* Identify missing skills

### Database Storage

* Store analysis results
* Maintain analysis history
* Retrieve previous analyses

### Event Streaming

* Publish analysis events to Kafka
* Enable downstream consumers
* Support event-driven architecture

### Dockerized Deployment

* Backend Container
* Frontend Container
* PostgreSQL Container
* Kafka Container

---

## ATS Scoring Logic

The application compares skills found in the resume against skills required in the job description.

ATS Score Formula:

ATS Score =

(Number of Matched Skills / Number of Required Skills) × 100

---

## API Endpoints

### Home

GET /

Returns:

{
"message": "check your chances"
}

### Analyze Resume

POST /analyze

Inputs:

* Resume PDF
* Job Description PDF

Returns:

* ATS Score
* Matched Skills
* Missing Skills
* Feedback

### Analysis History

GET /history

Returns previously analyzed resumes.

---

## Database Schema

Table: resume_score

Columns:

* id
* filename
* score
* matched_skills
* required_skills
* feedback
* llmfeedback
* created_at

---

## Kafka Event Structure

{
"filename": "resume.pdf",
"score": 85,
"matched_skills": ["python", "sql"],
"missing_skills": ["aws"],
"feedback": "Strong match",
"llm_feedback": "AI generated feedback"
}

---

## Running Locally

### Backend

uvicorn main:app --reload

### Frontend

npm install

npm run dev

---

## Running with Docker

Build and start containers:

docker compose up --build

Stop containers:

docker compose stop

Start containers:

docker compose start

---

## Future Enhancements

* User Authentication (JWT)
* Resume PDF Report Generation
* Advanced Skill Extraction using NLP
* Gemini AI Resume Suggestions
* Dashboard Analytics
* Cloud Deployment (AWS)
* CI/CD with GitHub Actions

---

## Project Outcome

This project demonstrates:

* Full-Stack Development
* REST API Development
* Data Engineering Concepts
* Event-Driven Architecture
* Docker Containerization
* Database Integration
* Resume Analytics

Suitable for Backend Developer, Data Engineer, and Software Engineer portfolios.
