import pytest
from clinical_rules import calculate_bmi, classify_bp, followup_window_days


def test_calculate_bmi_standard():
    assert calculate_bmi(70.0, 1.75) == 22.9


def test_calculate_bmi_invalid_inputs():
    with pytest.raises(ValueError):
        calculate_bmi(-5, 1.75)
    with pytest.raises(ValueError):
        calculate_bmi(70, 0)


@pytest.mark.parametrize(
    "systolic_bp, expected",
    [
        (85, "HYPOTENSIVE"),
        (115, "NORMAL"),
        (120, "ELEVATED"),
        (145, "HIGH"),
    ],
)
def test_classify_bp_categories(systolic_bp, expected):
    assert classify_bp(systolic_bp) == expected


def test_classify_bp_invalid():
    with pytest.raises(ValueError):
        classify_bp(0)
    with pytest.raises(ValueError):
        classify_bp(-10)


def test_followup_window_days_valid():
    assert followup_window_days(" high ", 2) == 2
    assert followup_window_days("HIGH", 1) == 3
    assert followup_window_days("moderate", 0) == 7
    assert followup_window_days("LOW", 3) == 14


def test_followup_window_days_invalid():
    with pytest.raises(ValueError):
        followup_window_days("HIGH", -1)
    with pytest.raises(ValueError):
        followup_window_days("INVALID", 0)