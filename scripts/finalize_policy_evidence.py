
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "configs" / "policy_evidence.json"

register = json.loads(
    PATH.read_text(encoding="utf-8-sig")
)

schemes = register["schemes"]

schemes["PM-KISAN"]["rules"]["K08"].update({
    "status": "VERIFIED",
    "implementation_scope": (
        "NRI restriction for new beneficiaries only. "
        "Existing NRI cases remain unresolved."
    ),
})

schemes["PM-KISAN"]["rules"]["K09"].update({
    "status": "PENDING",
    "active": True,
    "classification": "assessment_readiness_safeguard",
    "statutory_exclusion": False,
})

schemes["PM-VISHWAKARMA"]["rules"]["V02"].update({
    "trade_list_verified": True,
    "trade_count": 18,
    "source_section": "Section 2.3, Table 1",
    "pdf_pages": [12, 13, 14, 15, 16],
    "notes": (
        "Trade list may be modified by the "
        "competent government authority."
    ),
})

schemes["PM-VISHWAKARMA"]["rules"]["V07"].update({
    "status": "UNSUPPORTED",
    "active": False,
    "notes": (
        "No supporting citizenship provision found "
        "in supplied excerpts or targeted text search. "
        "This does not establish that no such "
        "requirement exists elsewhere."
    ),
})

register["verification_status"] = "PARTIAL"

register["policy_limitations"] = [
    "Current government policy not independently confirmed.",
    "Detailed Ujjwala deprivation criteria not reviewed.",
    "PM-KISAN verification scope remains provisional.",
    "Existing NRI beneficiary treatment unresolved.",
    "Exact five-year loan boundary requires clarification.",
    "V07 disabled pending supporting evidence.",
]

PATH.write_text(
    json.dumps(
        register,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("Policy evidence register updated.")
print("Prototype limitations documented.")