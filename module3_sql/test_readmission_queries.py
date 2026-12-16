import sqlite3
import pytest
from readmission_queries import (
    create_clinical_schema,
    seed_sample_data,
    readmission_rate_by_prior_admissions,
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