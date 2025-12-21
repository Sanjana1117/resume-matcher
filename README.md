An AI-powered Applicant Tracking System (ATS) built with React + FastAPI + SQLite, designed to parse resumes, extract structured candidate data, and perform intelligent talent–role matching.

This project demonstrates full-stack engineering, OCR-backed resume parsing, and modern UI design for recruitment workflows.

Features

Resume Parsing
Upload PDF resumes (OCR fallback supported)

Extracts:
Name
Email
Phone
Skills
Education

Handles:
ALL CAPS resumes
Design-heavy resumes
Image-based PDFs via OCR
Candidate Repository
Centralized repository of parsed candidates

Search by:
Name
Email
Skills

Filters:
OCR-used resumes
Low-confidence extractions
View raw extracted text for verification

Talent–Role Matching:
Skill-based similarity matching
Match score computation
Baseline comparison for candidate shortlisting

Resume Comparison:
Compare multiple candidates side-by-side
Skill overlap visualization
Useful for recruiter decision-making

Modern UI:
Built with React + TypeScript + Tailwind CSS.
Dark, gradient‑based professional design.
Custom cards, badges, and dialogs.
Clean sidebar navigation with Overview, Upload & Parse, Candidate Repository, Matching, and Comparison sections.

Tech Stack:
Frontend:
React (Vite)
TypeScript
Tailwind CSS
Lucide Icons
Axios

Backend:
FastAPI
Python
pdfplumber – text-based PDF parsing
pytesseract + pdf2image – OCR fallback
Uvicorn

Database:
SQLite


resume-matcher/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   ├── pages/
│   │   │   └── App.tsx
│   │   ├── services/
│   │   └── styles/
│   ├── index.html
│   └── main.tsx
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/
│   │   ├── services/
│   │   └── models.py
│   ├── requirements.txt
│   └── venv/
│
└── README.md



Setup Instructions

Backend Setup

cd backend
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload

Backend will run at: http://127.0.0.1:8000

Frontend Setup:
cd frontend
npm install
npm run dev

Frontend will run at: http://localhost:5173

Resume Upload Flow:
Upload PDF or DOCX resume
Backend:
    Extracts text directly (PDF/DOCX)
    Falls back to OCR if required
Structured candidate data is saved
Resume appears in Candidate Repository
Can be searched, filtered, and compared

Current Limitations:
Match scoring is currently skill-based
Authentication is UI-only (backend auth not implemented yet)
Education extraction may require manual review for some resumes

Future Enhancements:
Semantic AI-based matching (LLMs / embeddings)
Recruiter authentication & roles
Resume ranking & export
Analytics dashboard

Use Cases:
Campus recruitment
Internship screening
HR tech demos
ATS proof-of-concept
Full-stack portfolio project

Author
Sanjana
Computer Science (Data Science)
Full-Stack Developer | AI & ML Enthusiast

This project is intended for educational and demonstration purposes.