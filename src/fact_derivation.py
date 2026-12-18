
from datetime import date

from src.policy_constants import (
    ALIAS_TO_TRADE,
    MINIMUM_ADULT_AGE,
    KISAN_PENSION_THRESHOLD,
    KISAN_EMPLOYMENT_EXCEPTIONS,
    VISHWAKARMA_REPAYMENT_EXCEPTIONS,
    VISHWAKARMA_RESTRICTED_LOAN_EXAMPLES,
    VISHWAKARMA_CREDIT_LOOKBACK_YEARS,
)
from src.rule_engine import RULES, evaluate


def optional_bool(value):
    if value is None:
        return None

    if type(value) is not bool:
        raise ValueError("Expected bool or None")

    return value


def normalize(value):
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError("Expected string")

    return " ".join(value.casefold().split())


def derive_adult(age):
    if age is None:
        return None

    if type(age) is not int or age < 0:
        raise ValueError("Invalid age")

    return age >= MINIMUM_ADULT_AGE


def derive_woman(gender):
    gender = normalize(gender)

    if gender in {
        "female", "woman", "mahila", "महिला"
    }:
        return True

    if gender in {
        "male", "man", "purush", "पुरुष"
    }:
        return False

    return None


def derive_employment_exclusion(
    covered_employment,
    employee_category
):
    covered = optional_bool(covered_employment)

    if covered is False:
        return False

    if covered is None:
        return None

    category = normalize(employee_category)

    if category in KISAN_EMPLOYMENT_EXCEPTIONS:
        return False

    if category == "non-exempt":
        return True

    # An unfamiliar or missing category must not
    # automatically trigger exclusion.
    return None


def derive_pension_exclusion(
    monthly_pension,
    employee_category,
    retired_pensioner=None
):
    retired = optional_bool(retired_pensioner)

    if retired is False:
        return False

    if monthly_pension is None:
        return None

    if (
        type(monthly_pension) not in (int, float)
        or not 0 <= monthly_pension < float("inf")
    ):
        raise ValueError("Invalid pension amount")

    if monthly_pension < KISAN_PENSION_THRESHOLD:
        return False

    category = normalize(employee_category)

    if category in KISAN_EMPLOYMENT_EXCEPTIONS:
        return False

    if retired is True and category == "non-exempt":
        return True

    return None


def derive_residency_requirement(
    is_nri,
    is_new_beneficiary
):
    nri = optional_bool(is_nri)
    new = optional_bool(is_new_beneficiary)

    if nri is False:
        return True

    if nri is True and new is True:
        return False

    # The supplied evidence does not establish
    # the treatment of existing NRI beneficiaries.
    return None


def canonical_trade(occupation):
    occupation = normalize(occupation)

    if occupation is None:
        return None

    return ALIAS_TO_TRADE.get(occupation)


def derive_trade(
    occupation,
    currently_working,
    family_based_traditional_trade,
    works_with_hands_and_tools,
    confirmed_no_covered_trade=None
):
    current = optional_bool(currently_working)
    traditional = optional_bool(
        family_based_traditional_trade
    )
    hands = optional_bool(
        works_with_hands_and_tools
    )
    no_trade = optional_bool(
        confirmed_no_covered_trade
    )

    trade = canonical_trade(occupation)

    if no_trade is True:
        return False

    if trade is None:
        return None

    conditions = (current, traditional, hands)

    if False in conditions:
        return False

    if all(value is True for value in conditions):
        return True

    return None


def derive_self_employment(
    self_employed,
    informal_sector
):
    conditions = (
        optional_bool(self_employed),
        optional_bool(informal_sector),
    )

    if False in conditions:
        return False

    if all(value is True for value in conditions):
        return True

    return None


def normalize_loan_scheme(name):
    name = normalize(name)

    if name is None:
        return None

    aliases = {
        "mudra": "MUDRA",
        "pm mudra": "MUDRA",
        "pmmy": "MUDRA",
        "pm svanidhi": "PM-SVANIDHI",
        "pm-svanidhi": "PM-SVANIDHI",
        "svanidhi": "PM-SVANIDHI",
        "pmegp": "PMEGP",
    }

    return aliases.get(name, name.upper())


def subtract_years(value, years):
    try:
        return value.replace(year=value.year - years)
    except ValueError:
        # February 29 in a non-leap year.
        return value.replace(
            year=value.year - years,
            day=28,
        )


def derive_single_loan(loan, assessment_date):
    scheme = normalize_loan_scheme(
        loan.get("scheme")
    )

    applicable = optional_bool(
        loan.get("similar_government_credit")
    )

    if scheme in VISHWAKARMA_RESTRICTED_LOAN_EXAMPLES:
        applicable = True

    if applicable is False:
        return True

    if applicable is None:
        return None

    repaid = optional_bool(
        loan.get("fully_repaid")
    )

    if (
        scheme in VISHWAKARMA_REPAYMENT_EXCEPTIONS
        and repaid is True
    ):
        return True

    sanctioned = loan.get("sanction_date")

    if sanctioned is None:
        return None

    sanctioned = date.fromisoformat(sanctioned)

    if sanctioned > assessment_date:
        raise ValueError("Future loan sanction date")

    cutoff = subtract_years(
        assessment_date,
        VISHWAKARMA_CREDIT_LOOKBACK_YEARS,
    )

    if sanctioned < cutoff:
        return True

    # Exact five-year boundary requires confirmation.
    if sanctioned == cutoff:
        return None

    if scheme in VISHWAKARMA_REPAYMENT_EXCEPTIONS:
        if repaid is None:
            return None

    return False


def derive_credit_restriction(
    loans,
    assessment_date,
    loan_history_complete=None
):
    complete = optional_bool(
        loan_history_complete
    )

    if loans is None:
        return None

    if not isinstance(loans, list):
        raise ValueError("loans must be a list")

    results = [
        derive_single_loan(loan, assessment_date)
        for loan in loans
    ]

    if False in results:
        return False

    if None in results or complete is not True:
        return None

    return True


def derive_facts(scheme, raw, assessment_date=None):
    if scheme not in RULES:
        return {}

    # Explicitly supplied, already-interpreted facts.
    facts = {
        rule.field: optional_bool(raw.get(rule.field))
        for rule in RULES[scheme]
    }

    def assign(field, value):
        existing = facts.get(field)

        if (
            existing is not None
            and value is not None
            and existing != value
        ):
            raise ValueError(
                f"Contradictory information: {field}"
            )

        if value is not None:
            facts[field] = value

    if scheme in {
        "PM-UJJWALA", "PM-VISHWAKARMA"
    }:
        assign(
            "age_18_or_above",
            derive_adult(raw.get("age"))
        )

    if scheme == "PM-UJJWALA":
        assign(
            "is_woman",
            derive_woman(
                raw.get("applicant_gender")
            )
        )

    elif scheme == "PM-KISAN":
        assign(
            "government_employee_exclusion",
            derive_employment_exclusion(
                raw.get("covered_government_employment"),
                raw.get("employee_category"),
            )
        )

        assign(
            "pension_exclusion",
            derive_pension_exclusion(
                raw.get("monthly_pension"),
                raw.get("employee_category"),
                raw.get("retired_pensioner"),
            )
        )

        assign(
            "residency_requirement_met",
            derive_residency_requirement(
                raw.get("is_nri"),
                raw.get("is_new_beneficiary"),
            )
        )

        facts["verification_resolved"] = optional_bool(
            raw.get("verification_resolved")
        )

    elif scheme == "PM-VISHWAKARMA":
        assign(
            "currently_in_eligible_trade",
            derive_trade(
                raw.get("occupation"),
                raw.get("currently_working"),
                raw.get("family_based_traditional_trade"),
                raw.get("works_with_hands_and_tools"),
                raw.get("confirmed_no_covered_trade"),
            )
        )

        assign(
            "eligible_self_employment",
            derive_self_employment(
                raw.get("self_employed"),
                raw.get("informal_sector"),
            )
        )

        if "loans" in raw:
            if assessment_date is None:
                raise ValueError(
                    "assessment_date is required "
                    "for loan history evaluation"
                )

            assign(
                "credit_restriction_met",
                derive_credit_restriction(
                    raw["loans"],
                    assessment_date,
                    raw.get("loan_history_complete"),
                )
            )

    return facts


def assess(scheme, raw, assessment_date=None):
    facts = derive_facts(
        scheme,
        raw,
        assessment_date
    )

    return {
        "scheme": scheme,
        "derived_facts": facts,
        **evaluate(scheme, facts),
    }