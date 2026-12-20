from collections.abc import Callable
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any

DB_FILE = Path(__file__).resolve().parent / "patients.db"

_COLUMNS = ("name", "city", "age", "gender", "height", "weight", "bmi", "verdict")
_SELECT_COLS = ", ".join(_COLUMNS)
_SORT_FIELDS = frozenset({"height", "weight", "bmi"})
_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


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


def _ensure_db() -> None:
    if not DB_FILE.exists():
        init_db()


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {col: row[col] for col in _COLUMNS}


def get_all_patients() -> dict[str, dict[str, Any]]:
    _ensure_db()
    with closing(_connect()) as conn:
        rows = conn.execute(
            f"SELECT id, {_SELECT_COLS} FROM patients ORDER BY id"
        ).fetchall()
    return {row["id"]: _row_to_dict(row) for row in rows}


def get_patient(patient_id: str) -> dict[str, Any] | None:
    _ensure_db()
    with closing(_connect()) as conn:
        row = conn.execute(
            f"SELECT {_SELECT_COLS} FROM patients WHERE id = ?",
            (patient_id,),
        ).fetchone()
    return _row_to_dict(row) if row is not None else None


def get_sorted_patients(sort_by: str, order: str = "asc") -> list[dict[str, Any]]:
    if sort_by not in _SORT_FIELDS:
        raise ValueError(f"Invalid sort field: {sort_by}")
    if order not in _SORT_ORDERS:
        raise ValueError(f"Invalid sort order: {order}")

    direction = _SORT_ORDERS[order]
    _ensure_db()
    with closing(_connect()) as conn:
        rows = conn.execute(
            f"SELECT {_SELECT_COLS} FROM patients ORDER BY {sort_by} {direction}"
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def create_patient(patient_id: str, record: dict[str, Any]) -> bool:
    _ensure_db()
    try:
        with closing(_connect()) as conn:
            conn.execute(
                f"INSERT INTO patients (id, {_SELECT_COLS}) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (patient_id, *(record[col] for col in _COLUMNS)),
            )
        return True
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode in (
            sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY,
            sqlite3.SQLITE_CONSTRAINT_UNIQUE,
        ):
            return False
        raise


def update_patient(
    patient_id: str,
    build_record: Callable[[dict[str, Any]], dict[str, Any]],
) -> bool:
    _ensure_db()
    with closing(_connect()) as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            row = conn.execute(
                f"SELECT {_SELECT_COLS} FROM patients WHERE id = ?",
                (patient_id,),
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return False

            updated = build_record(_row_to_dict(row))
            conn.execute(
                """
                UPDATE patients
                SET name = ?, city = ?, age = ?, gender = ?,
                    height = ?, weight = ?, bmi = ?, verdict = ?
                WHERE id = ?
                """,
                (*(updated[col] for col in _COLUMNS), patient_id),
            )
            conn.execute("COMMIT")
            return True
        except Exception:
            conn.execute("ROLLBACK")
            raise


def delete_patient(patient_id: str) -> bool:
    _ensure_db()
    with closing(_connect()) as conn:
        cursor = conn.execute(
            "DELETE FROM patients WHERE id = ?",
            (patient_id,),
        )
    return cursor.rowcount > 0


init_db()
