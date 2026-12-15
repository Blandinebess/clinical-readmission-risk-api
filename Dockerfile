FROM python:3.10-slim

WORKDIR /app

# Upgrade pip first
RUN pip install --no-cache-dir --upgrade pip

# Install heavy foundational numerical libraries first
RUN pip install --no-cache-dir numpy pandas scipy joblib pydantic

# Install remaining app and ML packages next
RUN pip install --no-cache-dir scikit-learn fastapi uvicorn shap pytest httpx

# Copy application code and model artifacts
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]