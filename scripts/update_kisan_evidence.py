
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "configs" / "policy_evidence.json"

UPDATES = {
    "K01": {
        "status": "VERIFIED",
        "section": "Section 3",
        "condition": "Family owns recorded cultivable land",
        "notes": "Family includes husband, wife and minor children."
    },
    "K02": {
        "status": "VERIFIED",
        "section": "Section 4.1(a)",
        "condition": "Institutional landholders are excluded."
    },
    "K03": {
        "status": "VERIFIED",
        "section": "Section 4.1(b)(i-ii)",
        "condition": "Specified political and constitutional officeholders are excluded."
    },
    "K04": {
        "status": "VERIFIED",
        "section": "Section 4.1(b)(iii)",
        "condition": "Specified serving or retired government employees are excluded.",
        "exceptions": [
            "Multi Tasking Staff",
            "Class IV employees",
            "Group D employees"
        ]
    },
    "K05": {
        "status": "VERIFIED",
        "section": "Section 4.1(b)(iv)",
        "condition": "Applicable monthly pension is INR 10000 or more.",
        "threshold_inr": 10000,
        "exceptions": [
            "Multi Tasking Staff",
            "Class IV employees",
            "Group D employees"
        ]
    },
    "K06": {
        "status": "VERIFIED",
        "section": "Section 4.1(b)(v)",
        "condition": "Family member paid income tax in the last assessment year."
    },
    "K07": {
        "status": "VERIFIED",
        "section": "Section 4.1(b)(vi)",
        "condition": "Covered professional registered with a professional body and actively practising."
    },
    "K08": {
        "status": "NEEDS_CORRECTION",
        "section": "Section 4.1(c)",
        "condition": "NRI exclusion for new beneficiaries.",
        "notes": "Do not generalize this to all residency situations."
    },
    "K09": {
        "status": "PENDING",
        "section": "Land succession and implementation provisions",
        "condition": "Applicable verification requirements.",
        "notes": "Treat as a provisional assessment safeguard, not a universal statutory exclusion."
    }
}


def main():
    register = json.loads(
        PATH.read_text(encoding="utf-8-sig")
    )

    rules = register["schemes"]["PM-KISAN"]["rules"]

    for rule_id, update in UPDATES.items():
        rules[rule_id].update({
            **update,
            "source_document": "pm_kisan.txt",
            "verification_scope": "Supplied document excerpts",
            "current_policy_confirmed": False
        })

    register["verification_status"] = "PARTIAL"

    PATH.write_text(
        json.dumps(
            register,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("PM-KISAN evidence register updated.")

    for rule_id, rule in rules.items():
        print(rule_id, rule["status"])


if __name__ == "__main__":
    main()