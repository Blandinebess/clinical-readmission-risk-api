def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Calculate rounded BMI from weight (kg) and height (m)."""
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Weight and height must be positive numbers.")
    return round(weight_kg / (height_m ** 2), 1)


def classify_bp(systolic_bp: int) -> str:
    """Classify systolic blood pressure into clinical categories."""
    if systolic_bp <= 0:
        raise ValueError("Systolic BP must be greater than 0.")
    if systolic_bp < 90:
        return "HYPOTENSIVE"
    if systolic_bp < 120:
        return "NORMAL"
    if systolic_bp < 140:
        return "ELEVATED"
    return "HIGH"

def followup_window_days(risk_level: str, prior_admissions: int) -> int:
    """Determine follow-up window in days based on risk level and prior admissions."""
    if prior_admissions < 0:
        raise ValueError("Prior admissions cannot be negative.")

    normalized_risk = risk_level.strip().upper()
    if normalized_risk == "HIGH":
        return 2 if prior_admissions >= 2 else 3
    if normalized_risk == "MODERATE":
        return 7 
    if normalized_risk == "LOW":
        return 14
    raise ValueError("Invalid risk level.")
