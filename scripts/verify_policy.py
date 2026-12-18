
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

KEYWORDS = {
    "K01": ["cultivable land", "landholding"],
    "K02": ["institutional landholder"],
    "K03": ["constitutional posts", "political"],
    "K04": ["government employees", "group d", "class iv"],
    "K05": ["pension", "retired"],
    "K06": ["income tax", "assessment year"],
    "K07": ["professionals", "professional bodies"],
    "K08": ["residency", "resident"],
    "K09": ["verification", "land records", "duplicate"],

    "U01": ["woman", "female"],
    "U02": ["18 years", "age"],
    "U03": ["lpg connection", "household"],
    "U04": ["deprivation", "poor household"],

    "V01": ["18 years", "minimum age"],
    "V02": ["traditional trade", "18 trades"],
    "V03": ["self-employment", "unorganised"],
    "V04": ["one member", "family"],
    "V05": ["government service", "government employment"],
    "V06": ["mudra", "svanidhi", "five years", "repaid"],
    "V07": ["citizen", "citizenship"]
}


def find_evidence(text, keywords, limit=10):

    matches = []

    for keyword in keywords:

        pattern = re.compile(
            re.escape(keyword),
            re.IGNORECASE
        )

        for match in pattern.finditer(text):

            start = max(0, match.start() - 300)
            end = min(len(text), match.end() + 400)

            matches.append({
                "keyword": keyword,
                "character_offset": match.start(),
                "excerpt": text[start:end].strip()
            })

            if len(matches) >= limit:
                return matches

    return matches


def main():

    register = json.loads(
        (ROOT / "configs" / "policy_evidence.json")
        .read_text(encoding="utf-8-sig")
    )

    report = {}

    for scheme, config in register["schemes"].items():

        report[scheme] = {}

        for rule_id in config["rules"]:

            evidence = []

            for filename in config["documents"]:

                path = PROCESSED / filename

                if not path.exists():
                    print(f"[MISSING] {filename}")
                    continue

                text = path.read_text(
                    encoding="utf-8-sig"
                )

                for match in find_evidence(
                    text,
                    KEYWORDS.get(rule_id, [])
                ):
                    evidence.append({
                        "document": filename,
                        **match
                    })

            report[scheme][rule_id] = {
                "status": "REVIEW_REQUIRED",
                "candidate_matches": len(evidence),
                "evidence": evidence
            }

            print(
                f"{scheme} | {rule_id} | "
                f"{len(evidence)} candidate matches"
            )

    REPORTS.mkdir(parents=True, exist_ok=True)

    output = REPORTS / "policy_evidence_candidates.json"

    output.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(f"\nReport saved to {output}")
    print("Candidate evidence requires human review.")


if __name__ == "__main__":
    main()