
from datetime import date

import pytest

from src.fact_derivation import (
    assess,
    derive_adult,
    derive_trade,
    derive_pension_exclusion,
    derive_employment_exclusion,
    derive_credit_restriction,
    derive_residency_requirement,
    canonical_trade,
)
from src.rule_engine import RULES


ASSESSMENT_DATE = date(2026, 12, 18)


@pytest.mark.parametrize(
    "age,expected",
    [(17, False), (18, True), (19, True), (None, None)]
)
def test_age_boundary(age, expected):
    assert derive_adult(age) is expected


@pytest.mark.parametrize(
    "pension,category,expected",
    [
        (9999, "non-exempt", False),
        (10000, "non-exempt", True),
        (15000, "Group D", False),
        (15000, "MTS", False),
        (15000, "Class IV", False),
        (15000, None, None),
    ]
)
def test_pension_exception(pension, category, expected):
    assert derive_pension_exclusion(
        pension, category, True
    ) is expected


@pytest.mark.parametrize(
    "category,expected",
    [
        ("Group D", False),
        ("MTS", False),
        ("Class IV", False),
        ("non-exempt", True),
        (None, None),
    ]
)
def test_employment_exception(category, expected):
    assert derive_employment_exclusion(
        True, category
    ) is expected


@pytest.mark.parametrize(
    "occupation,expected",
    [
        ("badhai", "carpenter"),
        ("बढ़ई", "carpenter"),
        ("lohar", "blacksmith"),
        ("kumhaar", "potter"),
        ("darzi", "tailor"),
        ("धोबी", "washerman"),
        ("unknown occupation", None),
    ]
)
def test_trade_aliases(occupation, expected):
    assert canonical_trade(occupation) == expected


def test_trade_requires_current_engagement():
    assert derive_trade(
        "carpenter", False, True, True
    ) is False


def test_trade_missing_information():
    assert derive_trade(
        "carpenter", True, None, True
    ) is None


def test_trade_confirmed():
    assert derive_trade(
        "carpenter", True, True, True
    ) is True


@pytest.mark.parametrize(
    "scheme,repaid,expected",
    [
        ("MUDRA", True, True),
        ("MUDRA", False, False),
        ("MUDRA", None, None),
        ("PM SVANidhi", True, True),
        ("PM SVANidhi", False, False),
        ("PMEGP", True, False),
    ]
)
def test_loan_exceptions(scheme, repaid, expected):
    loans = [{
        "scheme": scheme,
        "sanction_date": "2024-01-01",
        "fully_repaid": repaid,
    }]

    assert derive_credit_restriction(
        loans, ASSESSMENT_DATE, True
    ) is expected


def test_old_loan():
    loans = [{
        "scheme": "PMEGP",
        "sanction_date": "2019-01-01",
        "fully_repaid": False,
    }]

    assert derive_credit_restriction(
        loans, ASSESSMENT_DATE, True
    ) is True


def test_exact_five_year_boundary():
    loans = [{
        "scheme": "PMEGP",
        "sanction_date": "2021-12-18",
    }]

    assert derive_credit_restriction(
        loans, ASSESSMENT_DATE, True
    ) is None


def test_multiple_loans():
    loans = [
        {
            "scheme": "MUDRA",
            "sanction_date": "2024-01-01",
            "fully_repaid": True,
        },
        {
            "scheme": "PMEGP",
            "sanction_date": "2025-01-01",
            "fully_repaid": False,
        },
    ]

    assert derive_credit_restriction(
        loans, ASSESSMENT_DATE, True
    ) is False


def test_incomplete_loan_history():
    assert derive_credit_restriction(
        [], ASSESSMENT_DATE, False
    ) is None


def test_no_previous_loans():
    assert derive_credit_restriction(
        [], ASSESSMENT_DATE, True
    ) is True


def test_new_nri_beneficiary():
    assert derive_residency_requirement(
        True, True
    ) is False


def test_existing_nri_beneficiary():
    assert derive_residency_requirement(
        True, False
    ) is None


def test_v07_removed():
    assert all(
        rule.id != "V07"
        for rule in RULES["PM-VISHWAKARMA"]
    )


def test_ujjwala_raw_age():
    result = assess(
        "PM-UJJWALA",
        {
            "age": 17,
            "applicant_gender": "female",
        }
    )

    assert result["status"] == "NOT_ELIGIBLE"
    assert "U02" in result["failed_rules"]


def test_contradictory_facts():
    with pytest.raises(ValueError):
        assess(
            "PM-UJJWALA",
            {
                "age": 17,
                "age_18_or_above": True,
            }
        )