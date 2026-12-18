
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Rule:
    id: str
    field: str
    expected: bool
    description: str


RULES = {
    "PM-KISAN": [
        Rule("K01", "owns_cultivable_land", True,
             "Family owns recorded cultivable land"),
        Rule("K02", "institutional_landholder", False,
             "Not an institutional landholder"),
        Rule("K03", "political_office_exclusion", False,
             "No applicable political office exclusion"),
        Rule("K04", "government_employee_exclusion", False,
             "No applicable government employment exclusion"),
        Rule("K05", "pension_exclusion", False,
             "No applicable pension exclusion"),
        Rule("K06", "family_paid_income_tax", False,
             "No applicable income tax exclusion"),
        Rule("K07", "professional_exclusion", False,
             "No applicable professional exclusion"),
        Rule("K08", "residency_requirement_met", True,
             "Applicable NRI restrictions for new beneficiaries is satisfied"),
    ],

    "PM-UJJWALA": [
        Rule("U01", "is_woman", True,
             "Applicant is a woman"),
        Rule("U02", "age_18_or_above", True,
             "Applicant is at least 18"),
        Rule("U03", "existing_household_lpg", False,
             "No existing household LPG connection"),
        Rule("U04", "deprivation_criteria_met", True,
             "Household meets deprivation criteria"),
    ],

    "PM-VISHWAKARMA": [
        Rule("V01", "age_18_or_above", True,
             "Applicant is at least 18"),
        Rule("V02", "currently_in_eligible_trade", True,
             "Currently engaged in a notified trade"),
        Rule("V03", "eligible_self_employment", True,
             "Qualifying informal self-employment"),
        Rule("V04", "family_already_registered", False,
             "No family member already registered"),
        Rule("V05", "government_service_exclusion", False,
             "No government service exclusion"),
        Rule("V06", "credit_restriction_met", True,
             "Previous loan restrictions satisfied"),
    ],
}



def evaluate(
    scheme: str,
    facts: dict[str, Optional[bool]]
) -> dict:

    if scheme not in RULES:
        return {
            "status": "OUT_OF_SCOPE",
            "failed_rules": [],
            "missing_rules": [],
            "passed_rules": [],
        }

    failed = []
    missing = []
    passed = []

    for rule in RULES[scheme]:
        value = facts.get(rule.field)

        if value is None:
            missing.append(rule.id)

        elif type(value) is not bool:
            raise ValueError(
                f"{rule.field} must be bool or None"
            )

        elif value != rule.expected:
            failed.append(rule.id)

        else:
            passed.append(rule.id)

    # PM-KISAN verification is not an automatic
    # exclusion. Unresolved verification requires
    # additional information or official review.
    if scheme == "PM-KISAN":
        verification = facts.get(
            "verification_resolved"
        )

        if (
            verification is not None
            and type(verification) is not bool
        ):
            raise ValueError(
                "verification_resolved must be bool or None"
            )

        if verification is True:
            passed.append("K09")
        else:
            missing.append("K09")

    # Confirmed exclusions take precedence.
    if failed:
        status = "NOT_ELIGIBLE"

    elif missing:
        status = "INSUFFICIENT_INFORMATION"

    else:
        status = "ELIGIBLE"

    return {
        "status": status,
        "failed_rules": failed,
        "missing_rules": missing,
        "passed_rules": passed,
    }