# Clinical Readmission Risk Prediction & Informatics Pipeline

A test-driven healthcare informatics repository combining a **SQLite clinical data pipeline** (risk-stratified follow-up logic, cohort queries, and JSON export) with a **FastAPI + scikit-learn + SHAP** readmission risk prediction API.

## Tech Stack
- **Data Pipeline & SQL:** Python 3.13, `sqlite3`, `json`, `pathlib`
- **Backend & API:** Python 3.10+, FastAPI, Uvicorn, Pydantic
- **Machine Learning & Explainability:** scikit-learn, SHAP, pandas, numpy, joblib
- **Testing & DevOps:** `pytest` (including `tmp_path` file I/O tests), Starlette `TestClient`, Docker (`python:3.10-slim`), GitHub Actions

## Current Project Structure

```text
health informatic and AI/
├── module3_sql/
│   ├── readmission_queries.py       # SQLite schema, seeding, cohort queries, follow-up & JSON export
│   └── test_readmission_queries.py  # 14/14 passing pytest unit & edge-case tests
├── app/                             # FastAPI service layer (API & SHAP inference)
├── models/                          # Serialized scikit-learn artifacts (.joblib)
├── Dockerfile
├── requirements.txt
└── README.md
   docker build -t clinical-readmission-api .