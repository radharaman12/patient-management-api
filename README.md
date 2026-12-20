# Patient Management API (FastAPI)

A RESTful CRUD API built with **FastAPI** and **Pydantic** to manage patient records stored in a SQLite database (`patients.db`), featuring automatic BMI calculation and health verdict classification.

## Features

- `GET /` — API welcome message
- `GET /about` — API description
- `GET /view` — List all patients
- `GET /patient/{patient_id}` — Fetch a single patient by ID
- `GET /sort?sort_by=bmi&order=asc` — Sort patients by `height`, `weight`, or `bmi` (`asc` or `desc`)
- `POST /create` — Create a new patient (automatically computes `bmi` and `verdict`)
- `PUT /edit/{patient_id}` — Partially update a patient and recalculate `bmi` and `verdict`
- `DELETE /delete/{patient_id}` — Delete a patient record

## Run Locally

```bash
cd patient-management-api
pip install -r requirements.txt
uvicorn main:app --reload
```

Open interactive API docs in your browser: `http://127.0.0.1:8000/docs`

## Push to GitHub

```bash
cd patient-management-api
git init
git add .
git commit -m "Initial commit: Patient Management FastAPI"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```
