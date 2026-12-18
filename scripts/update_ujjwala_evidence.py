
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "configs" / "policy_evidence.json"

SOURCE = "https://pmuy.gov.in/ujjwala2.html"

UPDATES = {
    "U01": {
        "status": "VERIFIED",
        "condition": "Applicant must be a woman.",
        "notes": (
            "Evaluate the intended applicant, "
            "not necessarily the person asking."
        )
    },
    "U02": {
        "status": "VERIFIED",
        "condition": "Applicant must have attained 18 years.",
        "minimum_age": 18,
        "inclusive": True
    },
    "U03": {
        "status": "VERIFIED",
        "condition": (
            "No existing LPG connection from any OMC "
            "within the same household."
        ),
        "scope": "household",
        "notes": (
            "Do not restrict the check to connections "
            "registered in the applicant's name."
        )
    },
    "U04": {
        "status": "VERIFIED",
        "condition": (
            "Applicant belongs to a poor household "
            "under the prescribed deprivation declaration."
        ),
        "notes": (
            "Do not invent income thresholds or infer "
            "deprivation eligibility from income alone."
        ),
        "detailed_deprivation_criteria_verified": False
    }
}

DOCUMENTS = [
    {
        "name": "KYC application form",
        "requirement": "required"
    },
    {
        "name": "Applicant Aadhaar copy",
        "requirement": "required"
    },
    {
        "name": "Proof of current address",
        "requirement": "conditional",
        "condition": (
            "Current address differs from Aadhaar address."
        )
    },
    {
        "name": "Ration card or government family composition document",
        "requirement": "required_with_alternatives"
    },
    {
        "name": "Annexure I migrant self-declaration",
        "requirement": "conditional",
        "condition": "Applicable migrant applicant."
    },
    {
        "name": "Aadhaar copies of relevant adult family members",
        "requirement": "required_as_applicable"
    },
    {
        "name": "Bank passbook copy or cancelled cheque",
        "requirement": "required"
    },
    {
        "name": "Deprivation declaration",
        "requirement": "required"
    }
]


def main():

    register = json.loads(
        PATH.read_text(encoding="utf-8-sig")
    )

    scheme = register["schemes"]["PM-UJJWALA"]

    for rule_id, update in UPDATES.items():

        scheme["rules"][rule_id].update({
            **update,
            "source_document": "pm_ujjwala.txt",
            "source_url": SOURCE,
            "section": "Eligibility criteria",
            "verification_scope": "Supplied document excerpts",
            "current_policy_confirmed": False
        })

    scheme["required_documents"] = DOCUMENTS

    scheme["document_evidence"] = {
        "source_document": "pm_ujjwala.txt",
        "source_url": SOURCE,
        "section": "Documents required"
    }

    scheme["privacy_policy"] = (
        "Inform users about required documents. "
        "Never collect sensitive identifiers or copies."
    )

    register["verification_status"] = "PARTIAL"

    PATH.write_text(
        json.dumps(
            register,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("PM-UJJWALA evidence register updated.")

    for rule_id, rule in scheme["rules"].items():
        print(rule_id, rule["status"])

    print("Document requirements recorded.")


if __name__ == "__main__":
    main()