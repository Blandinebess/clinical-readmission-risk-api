import traceback
import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

model = None
explainer = None

# Load model and explainer artifacts
try:
    model = joblib.load("model.joblib")
    explainer = joblib.load("explainer.joblib")
except Exception as e:
    print(f"Error loading model or explainer artifacts: {e}")


@app.get("/")
def health_check():
    return {"status": "online"}


# 4-Feature Pydantic schema
class PatientData(BaseModel):
    age: float = Field(..., ge=0, le=120)
    bmi: float = Field(..., gt=0)
    systolic_bp: float = Field(..., gt=0)
    num_previous_admissions: float = Field(..., ge=0)


@app.post("/predict")
def predict(data: PatientData):
    if model is None or explainer is None:
        raise HTTPException(
            status_code=503,
            detail="Model or explainer artifact is not loaded. Generate valid model.joblib and explainer.joblib files first.",
        )

    try:
        # Convert incoming request to DataFrame
        df = pd.DataFrame([data.model_dump()])

        # Automatically fill in any model features not provided in the 4-feature request
        if hasattr(model, "feature_names_in_"):
            for col in model.feature_names_in_:
                if col not in df.columns:
                    df[col] = 0.0  # Default value for background features
            df = df[model.feature_names_in_]

        # Risk score calculation
        prob = model.predict_proba(df)[0][1]
        prob_pct = round(float(prob) * 100, 2)
        risk_level = "HIGH RISK OF READMISSION" if prob >= 0.5 else "LOW/MODERATE RISK"

        # Calculate SHAP values safely
        shap_vals = explainer(df)
        if hasattr(shap_vals, "values"):
            raw_vals = shap_vals.values
        else:
            raw_vals = np.array(shap_vals)

        if raw_vals.ndim == 3:  # Binary classification shape: (1, features, 2)
            values_array = raw_vals[0, :, 1]
        elif raw_vals.ndim == 2:  # Single output shape: (1, features)
            values_array = raw_vals[0]
        else:
            values_array = raw_vals.flatten()

        feature_contributions = {
            col: float(val) for col, val in zip(df.columns, values_array)
        }

        return {
            "readmission_probability_pct": prob_pct,
            "risk_level": risk_level,
            "recommended_care_plan": (
                "Enroll patient in intensive protocol."
                if prob >= 0.5
                else "Standard discharge protocol."
            ),
            "shap_explanation": feature_contributions,
        }

    except Exception as err:
        error_msg = f"{type(err).__name__}: {str(err)}\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_msg)