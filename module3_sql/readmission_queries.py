import sqlite3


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


def readmission_rate_by_prior_admissions(conn: sqlite3.Connection, min_prior_admissions: int) -> float:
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