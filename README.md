# AI Resume Screening System

An AI-powered Resume Screening and ATS Analysis platform built using **React, Flask, Machine Learning, and NLP**.
The system analyzes resumes, predicts the best matching job role, calculates ATS score, identifies matched/missing skills, and generates downloadable ATS reports.

---

# Features

* AI-based Resume Role Prediction
* ATS Score Calculation
* Skill Matching Engine
* Missing Skills Detection
* Resume Parsing
* PDF Resume Upload
* Download ATS Report
* Authentication System
* Resume Analysis History
* Dark Modern UI
* Docker Support
* REST API Architecture

---

# Tech Stack

## Frontend

* React.js
* Vite
* Tailwind CSS
* Axios
* Context API

## Backend

* Flask
* Flask-CORS
* Flask-JWT-Extended
* SQLAlchemy

## AI / Machine Learning

* Scikit-learn
* NLP
* TF-IDF Vectorizer
* Job Role Classification

## Database

* SQLite

## Deployment

* Docker
* Docker Compose

---

# Project Structure

```bash
AIResumeScreening/
│
├── backend/
│   ├── routes/
│   ├── services/
│   ├── models/
│   ├── utils/
│   ├── ml/
│   ├── uploads/
│   └── app.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── docker-compose.yml
└── README.md
```

---

# AI Features

## Role Prediction

The ML model predicts the most suitable role from resumes such as:

* Full Stack Developer
* MERN Stack Developer
* Backend Developer
* AI Engineer
* DevOps Engineer
* QA Engineer
* Blockchain Developer
* Cyber Security
* Data Analyst
* Mobile App Developer

---

## ATS Matching Engine

The ATS engine:

* Extracts skills from resumes
* Matches skills against role requirements
* Calculates ATS percentage
* Detects missing skills
* Suggests improvements

---

# Installation

## Clone Repository

```bash
git clone https://github.com/Prady121-Bhat/AIResumeScreening.git
cd AIResumeScreening
```

---

# Backend Setup

```bash
cd backend

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

python train_model.py

python app.py
```

Backend runs on:

```bash
http://localhost:5000
```

---

# Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on:

```bash
http://localhost:5173
```

---

# Docker Setup

```bash
docker-compose up --build
```

---

# API Endpoints

## Analyze Resume

```http
POST /analyze
```

### Form Data

| Key             | Type |
| --------------- | ---- |
| resume          | File |
| job_description | Text |

---

# Screenshots

## Resume Upload

* Upload PDF Resume
* Add Job Description
* Analyze Resume

## ATS Analysis

* Predicted Role
* ATS Score
* Matched Skills
* Missing Skills
* Suggestions

---

# Future Improvements

* GPT-powered Resume Suggestions
* Multi-language Resume Parsing
* Interview Question Generator
* Company-specific ATS Scoring
* Resume Ranking System
* Admin Dashboard
* Cloud Deployment
* Email Notifications

---

# Author

## Pradyumna A Bhat

Full Stack Developer | AI Enthusiast

GitHub:

[Prady121-Bhat GitHub Profile](https://github.com/Prady121-Bhat?utm_source=chatgpt.com)

---

# License

This project is developed for learning, portfolio, and research purposes.
