from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any

DB_FILE = Path(__file__).resolve().parent / "patients.db"

_COLUMNS = ("name", "city", "age", "gender", "height", "weight", "bmi", "verdict")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE, timeout=10.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(_connect()) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS patients (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                age INTEGER NOT NULL CHECK (age > 0 AND age < 120),
                gender TEXT NOT NULL CHECK (gender IN ('male', 'female', 'other')),
                height REAL NOT NULL CHECK (height > 0),
                weight REAL NOT NULL CHECK (weight > 0),
                bmi REAL NOT NULL,
                verdict TEXT NOT NULL
            )
            """
        )


def load_data() -> dict[str, dict[str, Any]]:
    if not DB_FILE.exists():
        init_db()
    with closing(_connect()) as conn:
        rows = conn.execute(
            "SELECT id, name, city, age, gender, height, weight, bmi, verdict "
            "FROM patients ORDER BY id"
        ).fetchall()
    return {
        row["id"]: {col: row[col] for col in _COLUMNS}
        for row in rows
    }


def save_data(data: dict[str, dict[str, Any]]) -> None:
    if not DB_FILE.exists():
        init_db()
    with closing(_connect()) as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            existing_ids = {
                row["id"] for row in conn.execute("SELECT id FROM patients").fetchall()
            }
            removed_ids = existing_ids - data.keys()
            if removed_ids:
                conn.executemany(
                    "DELETE FROM patients WHERE id = ?",
                    [(patient_id,) for patient_id in removed_ids],
                )

            if data:
                conn.executemany(
                    """
                    INSERT INTO patients (id, name, city, age, gender, height, weight, bmi, verdict)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name = excluded.name,
                        city = excluded.city,
                        age = excluded.age,
                        gender = excluded.gender,
                        height = excluded.height,
                        weight = excluded.weight,
                        bmi = excluded.bmi,
                        verdict = excluded.verdict
                    """,
                    [
                        (patient_id, *(record[col] for col in _COLUMNS))
                        for patient_id, record in data.items()
                    ],
                )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise


init_db()
