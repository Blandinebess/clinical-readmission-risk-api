import sqlite3
import sys
import json
from pathlib import Path

# Allow importing clinical_rules from module2_testing when running inside module3_sql
_MODULE2_DIR = Path(__file__).resolve().parent.parent / "module2_testing"
if str(_MODULE2_DIR) not in sys.path:
    sys.path.insert(0, str(_MODULE2_DIR))

from clinical_rules import classify_bp, followup_window_days


def create_clinical_schema(conn: sqlite3.Connection) -> None:
    """Create patients and admissions tables if they do not exist."""
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY,
            age INTEGER NOT NULL CHECK (age > 0),
            bmi REAL NOT NULL CHECK (bmi > 0),
            systolic_bp INTEGER NOT NULL CHECK (systolic_bp > 0)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS admissions (
            admission_id INTEGER PRIMARY KEY,
            patient_id INTEGER NOT NULL,
            length_of_stay_days INTEGER NOT NULL CHECK (length_of_stay_days >= 0),
            prior_admissions INTEGER NOT NULL CHECK (prior_admissions >= 0),
            readmitted_30d INTEGER NOT NULL CHECK (readmitted_30d IN (0, 1)),
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
        """
    )
    conn.commit()


def seed_sample_data(conn: sqlite3.Connection) -> None:
    """Insert sample clinical records for testing and exploration."""
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT OR IGNORE INTO patients (patient_id, age, bmi, systolic_bp) VALUES (?, ?, ?, ?)",
        [
            (1, 72, 31.4, 148),
            (2, 54, 24.2, 118),
            (3, 68, 28.6, 136),
            (4, 41, 22.0, 112),
        ],
    )
    cursor.executemany(
        """
        INSERT OR IGNORE INTO admissions
            (admission_id, patient_id, length_of_stay_days, prior_admissions, readmitted_30d)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (101, 1, 6, 3, 1),
            (102, 2, 2, 0, 0),
            (103, 3, 5, 2, 1),
            (104, 4, 1, 0, 0),
            (105, 1, 4, 4, 1),
        ],
    )
    conn.commit()


def readmission_rate_by_prior_admissions(
    conn: sqlite3.Connection, min_prior_admissions: int
) -> float:
    """Return 30-day readmission rate (0.0 to 1.0) for admissions with prior_admissions >= threshold."""
    if min_prior_admissions < 0:
        raise ValueError("min_prior_admissions cannot be negative.")

    cursor = conn.cursor()
    row = cursor.execute(
        """
        SELECT COUNT(*), COALESCE(AVG(readmitted_30d), 0.0)
        FROM admissions
        WHERE prior_admissions >= ?
        """,
        (min_prior_admissions,),
    ).fetchone()

    total_count, avg_rate = row
    if total_count == 0:
        return 0.0
    return round(float(avg_rate), 3)


def high_bp_readmissions(
    conn: sqlite3.Connection, min_systolic_bp: int
) -> list[tuple[int, int, int]]:
    """Return (admission_id, patient_id, systolic_bp) for 30-day readmissions
    where patient systolic_bp >= min_systolic_bp, ordered by admission_id ASC.
    """
    if min_systolic_bp <= 0:
        raise ValueError("min_systolic_bp must be positive.")

    cursor = conn.cursor()
    rows = cursor.execute(
        """
        SELECT a.admission_id, a.patient_id, p.systolic_bp
        FROM admissions a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE p.systolic_bp >= ?
          AND a.readmitted_30d = 1
        ORDER BY a.admission_id ASC
        """,
        (min_systolic_bp,),
    ).fetchall()

    return [(int(r[0]), int(r[1]), int(r[2])) for r in rows]


def build_high_bp_followup_plan(
    conn: sqlite3.Connection, min_systolic_bp: int
) -> list[tuple[int, int, int, int]]:
    """Return (admission_id, patient_id, systolic_bp, followup_days)
    for 30-day readmissions with systolic_bp >= min_systolic_bp.
    """
    rows = high_bp_readmissions(conn, min_systolic_bp)
    cursor = conn.cursor()
    plan: list[tuple[int, int, int, int]] = []

    for admission_id, patient_id, systolic_bp in rows:
        prior_row = cursor.execute(
            "SELECT prior_admissions FROM admissions WHERE admission_id = ?",
            (admission_id,),
        ).fetchone()
        prior_admissions = int(prior_row[0]) if prior_row else 0

        days = followup_window_days(
            risk_level="HIGH",
            prior_admissions=prior_admissions,
        )
        plan.append((admission_id, patient_id, systolic_bp, days))

    return plan


def patient_readmission_summary(
    conn: sqlite3.Connection,
) -> list[tuple[int, int, int]]:
    """Return (patient_id, readmission_count, max_systolic_bp) for every patient,
    ordered by patient_id ASC.
    """
    cursor = conn.cursor()
    rows = cursor.execute(
        """
        SELECT
            p.patient_id,
            COALESCE(SUM(a.readmitted_30d), 0) AS readmission_count,
            p.systolic_bp AS max_systolic_bp
        FROM patients p
        LEFT JOIN admissions a ON p.patient_id = a.patient_id
        GROUP BY p.patient_id, p.systolic_bp
        ORDER BY p.patient_id ASC
        """
    ).fetchall()

    return [(int(r[0]), int(r[1]), int(r[2])) for r in rows]


def patient_bp_summary(
    conn: sqlite3.Connection,
) -> list[tuple[int, int, int, str]]:
    """Return (patient_id, readmission_count, max_systolic_bp, bp_category)
    for every patient, ordered by patient_id ASC.
    """
    base_rows = patient_readmission_summary(conn)
    return [
        (patient_id, readmission_count, max_bp, classify_bp(max_bp))
        for patient_id, readmission_count, max_bp in base_rows
    ]

def format_patient_summaries(
    conn: sqlite3.Connection,
) -> list[dict]:
    """Convert patient_bp_summary rows into dictionaries with follow-up windows."""
    rows = patient_bp_summary(conn)
    records: list[dict] = []

    for patient_id, readmission_count, max_bp, bp_category in rows:
        risk_level = "HIGH" if bp_category == "HIGH" else "MODERATE"
        followup_days = followup_window_days(
            risk_level=risk_level,
            prior_admissions=readmission_count,
        )
        records.append(
            {
                "patient_id": patient_id,
                "readmission_count": readmission_count,
                "max_systolic_bp": max_bp,
                "bp_category": bp_category,
                "followup_days": followup_days,
            }
        )

    return records

def export_patient_summaries_json(
    conn: sqlite3.Connection,
    output_path: str | Path,
) -> Path:
    """Write formatted patient summaries to a JSON file and return its Path."""
    path = Path(output_path)
    records = format_patient_summaries(conn)
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return path