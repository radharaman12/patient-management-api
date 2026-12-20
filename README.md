# Patient Management API

A 3-layer patient management app built with **FastAPI**, **Pydantic v2**, **SQLite** (per-row SQL CRUD), and a **Streamlit** frontend, featuring automatic BMI calculation and health verdict classification.

## Architecture

```text
Browser  ──►  Streamlit UI (ui.py :8501)
                  │  HTTP / JSON (httpx)
                  ▼
              FastAPI (main.py :8000)
                  │  per-row SQL calls
                  ▼
              SQLite (database.py → patients.db)
```

## Project Structure

- `main.py` — FastAPI routes, Pydantic validation, and computed `bmi` / `verdict`
- `database.py` — SQLite schema (`CHECK` constraints, WAL mode) and per-row CRUD operations
- `ui.py` — White-theme Streamlit interface (`Patients`, `Find`, `Add`, `Edit`, `Delete` tabs)
- `.streamlit/config.toml` — Streamlit light/white theme configuration
- `seed.py` — Idempotent script to populate sample patient records (`P002`–`P010`)
- `patients.db` — Created automatically at runtime (ignored by Git)

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | API welcome message |
| `GET` | `/about` | API description |
| `GET` | `/view` | List all patients |
| `GET` | `/patient/{patient_id}` | Fetch a single patient by ID |
| `GET` | `/sort?sort_by=bmi&order=asc` | Sort by `height`, `weight`, or `bmi` (`asc` or `desc`) |
| `POST` | `/create` | Create a patient (auto-computes `bmi` and `verdict`) |
| `PUT` | `/edit/{patient_id}` | Partially update a patient and recalculate `bmi` and `verdict` |
| `DELETE` | `/delete/{patient_id}` | Delete a patient record |

## Run Locally

```bash
pip install -r requirements.txt
python3 seed.py   # optional: populate sample records
```

Start the API and UI in two terminals:

```bash
# Terminal 1 — FastAPI backend
uvicorn main:app --reload
```

```bash
# Terminal 2 — Streamlit frontend
streamlit run ui.py
```

- Interactive API docs: `http://127.0.0.1:8000/docs`
- Streamlit UI: `http://127.0.0.1:8501`
- Set `API_URL` if the FastAPI server runs on a different host/port (defaults to `http://127.0.0.1:8000`).
