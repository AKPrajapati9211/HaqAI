
from src.rule_engine import evaluate


import pytest
from src.rule_engine import RULES


@pytest.mark.parametrize("scheme", list(RULES))
def test_all_requirements_satisfied(scheme):

    facts = {
        rule.field: rule.expected
        for rule in RULES[scheme]
    }

    if scheme == "PM-KISAN":
        facts["verification_resolved"] = True

    result = evaluate(scheme, facts)

    assert result["status"] == "ELIGIBLE"
    assert result["failed_rules"] == []
    assert result["missing_rules"] == []


def test_kisan_pending_verification():

    facts = {
        rule.field: rule.expected
        for rule in RULES["PM-KISAN"]
    }

    facts["verification_resolved"] = False

    result = evaluate("PM-KISAN", facts)

    assert result["status"] == "INSUFFICIENT_INFORMATION"
    assert "K09" in result["missing_rules"]


def test_kisan_missing_verification():

    result = evaluate("PM-KISAN", {})

    assert "K09" in result["missing_rules"]


def test_kisan_completed_verification():

    result = evaluate(
        "PM-KISAN",
        {"verification_resolved": True}
    )

    assert "K09" in result["passed_rules"]


def test_invalid_verification_type():

    with pytest.raises(ValueError):
        evaluate(
            "PM-KISAN",
            {"verification_resolved": "yes"}
        )


def test_invalid_fact_type():

    with pytest.raises(ValueError):
        evaluate(
            "PM-UJJWALA",
            {"is_woman": "yes"}
        )


def test_exclusion_overrides_missing_information():

    result = evaluate(
        "PM-UJJWALA",
        {"existing_household_lpg": True}
    )

    assert result["status"] == "NOT_ELIGIBLE"
    assert "U03" in result["failed_rules"]
    assert len(result["missing_rules"]) > 0


def test_vishwakarma_missing_credit_information():

    facts = {
        rule.field: rule.expected
        for rule in RULES["PM-VISHWAKARMA"]
    }

    facts["credit_restriction_met"] = None

    result = evaluate("PM-VISHWAKARMA", facts)

    assert result["status"] == "INSUFFICIENT_INFORMATION"
    assert "V06" in result["missing_rules"]

def test_eligible():
    facts = {
        "is_woman": True,
        "age_18_or_above": True,
        "existing_household_lpg": False,
        "deprivation_criteria_met": True,
    }

    assert evaluate(
        "PM-UJJWALA", facts
    )["status"] == "ELIGIBLE"


def test_existing_connection():
    facts = {
        "existing_household_lpg": True
    }

    assert evaluate(
        "PM-UJJWALA", facts
    )["status"] == "NOT_ELIGIBLE"


def test_missing_information():
    facts = {
        "is_woman": True,
        "age_18_or_above": True,
    }

    result = evaluate("PM-UJJWALA", facts)

    assert result["status"] == "INSUFFICIENT_INFORMATION"
    assert "U03" in result["missing_rules"]
    assert "U04" in result["missing_rules"]


def test_out_of_scope():
    assert evaluate(
        "UNKNOWN", {}
    )["status"] == "OUT_OF_SCOPE"


def test_vishwakarma_underage():
    assert evaluate(
        "PM-VISHWAKARMA",
        {"age_18_or_above": False}
    )["status"] == "NOT_ELIGIBLE"


def test_kisan_income_tax_exclusion():
    assert evaluate(
        "PM-KISAN",
        {"family_paid_income_tax": True}
    )["status"] == "NOT_ELIGIBLE"


def test_empty_facts():
    assert evaluate(
        "PM-KISAN", {}
    )["status"] == "INSUFFICIENT_INFORMATION"