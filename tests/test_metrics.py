
import pytest

from evaluation.metrics import calculate_metrics


def test_perfect_predictions():

    labels = [
        "ELIGIBLE",
        "NOT_ELIGIBLE",
        "INSUFFICIENT_INFORMATION",
        "OUT_OF_SCOPE"
    ]

    result = calculate_metrics(labels, labels)

    assert result["accuracy"] == 1.0
    assert result["macro_f1"] == 1.0
    assert result["false_eligibility_rate"] == 0.0


def test_false_eligibility():

    result = calculate_metrics(
        ["NOT_ELIGIBLE"],
        ["ELIGIBLE"]
    )

    assert result["false_eligibility_rate"] == 1.0


def test_premature_eligibility():

    result = calculate_metrics(
        ["INSUFFICIENT_INFORMATION"],
        ["ELIGIBLE"]
    )

    assert result["premature_eligibility_rate"] == 1.0


def test_invalid_prediction():

    result = calculate_metrics(
        ["ELIGIBLE"],
        ["INVALID_JSON"]
    )

    assert result["invalid_prediction_rate"] == 1.0
    assert result["accuracy"] == 0.0


def test_prediction_count_mismatch():

    with pytest.raises(ValueError):
        calculate_metrics(
            ["ELIGIBLE"],
            []
        )