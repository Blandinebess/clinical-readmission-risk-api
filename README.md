# Clinical Readmission Risk Prediction API

A containerized REST API built with **FastAPI**, **scikit-learn**, and **SHAP** that predicts 30-day patient hospital readmission risk, recommends a discharge protocol, and returns feature-level SHAP explainability values.

## Tech Stack
- **Backend & API:** Python 3.10, FastAPI, Uvicorn, Pydantic
- **Machine Learning & Explainability:** scikit-learn, SHAP, pandas, numpy, joblib
- **Testing & DevOps:** pytest, Starlette `TestClient`, Docker (`python:3.10-slim`), GitHub Actions

## Quick Start (Docker)

1. **Build the Docker image:**
   ```bash
   docker build -t clinical-readmission-api .