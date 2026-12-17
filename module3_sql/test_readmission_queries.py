import sqlite3
import pytest
from readmission_queries import (
    create_clinical_schema,
    seed_sample_data,
    readmission_rate_by_prior_admissions,
    high_bp_readmissions,
    build_high_bp_followup_plan,
    patient_readmission_summary,
    patient_bp_summary,
)

def _setup_db():
    conn = sqlite3.connect(":memory:")
    create_clinical_schema(conn)
    seed_sample_data(conn)
    return conn


def test_readmission_rate_high_prior():
    conn = _setup_db()
    # Admissions with prior_admissions >= 2 are (101: 1), (103: 1), (105: 1) -> 3/3 = 1.0
    assert readmission_rate_by_prior_admissions(conn, 2) == 1.0
    conn.close()


def test_readmission_rate_all_admissions():
    conn = _setup_db()
    # Admissions with prior_admissions >= 0: 3 readmitted out of 5 -> 0.6
    assert readmission_rate_by_prior_admissions(conn, 0) == 0.6
    conn.close()


def test_readmission_rate_no_matches():
    conn = _setup_db()
    assert readmission_rate_by_prior_admissions(conn, 10) == 0.0
    conn.close()


def test_readmission_rate_negative_threshold():
    conn = _setup_db()
    with pytest.raises(ValueError):
        readmission_rate_by_prior_admissions(conn, -1)
    conn.close()


def test_high_bp_readmissions_valid():
    conn = _setup_db()
    # Patient 1 has systolic_bp 148 and two 30-day readmissions: admissions 101 and 105, which meets the threshold of 140.
    assert high_bp_readmissions(conn, 140) == [(101, 1, 148), (105, 1, 148)]
    conn.close()


def test_high_bp_readmissions_invalid_bp():
    conn = _setup_db()
    with pytest.raises(ValueError):
        high_bp_readmissions(conn, 0)
    conn.close()
    
def test_high_bp_readmissions_no_matches():
    conn = _setup_db()
    assert high_bp_readmissions(conn, 200) == []
    conn.close()

def test_build_high_bp_followup_plan():
    conn = _setup_db()
    result = build_high_bp_followup_plan(conn, 140)
    # Admissions 101 (prior_admissions=3 -> 2 days) and 105 (prior_admissions=4 -> 2 days)
    assert result == [
        (101, 1, 148, 2),
        (105, 1, 148, 2),
    ]
    conn.close()


def test_build_high_bp_followup_plan_three_day_window():
    conn = _setup_db()
    # Admission 106 for patient 1 (systolic_bp=148), readmitted_30d=1, prior_admissions=1 -> 3 days
    conn.execute(
        """
        INSERT INTO admissions
            (admission_id, patient_id, length_of_stay_days, prior_admissions, readmitted_30d)
        VALUES (106, 1, 3, 1, 1)
        """
    )
    conn.commit()

    result = build_high_bp_followup_plan(conn, 140)
    assert (106, 1, 148, 3) in result
    conn.close()

def test_patient_readmission_summary():
    conn = _setup_db()
    # Patient 1: 2 readmissions (101, 105), BP 148
    # Patient 2: 0 readmissions (102), BP 118
    # Patient 3: 1 readmission (103), BP 136
    # Patient 4: 0 readmissions (104), BP 112
    assert patient_readmission_summary(conn) == [
        (1, 2, 148),
        (2, 0, 118),
        (3, 1, 136),
        (4, 0, 112),
    ]
    conn.close()

def test_patient_bp_summary():
    conn = _setup_db()
    assert patient_bp_summary(conn) == [
        (1, 2, 148, "HIGH"),
        (2, 0, 118, "NORMAL"),
        (3, 1, 136, "ELEVATED"),
        (4, 0, 112, "NORMAL"),
    ]
    conn.close()