
from pathlib import Path
from datetime import date
from collections import Counter
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.natural_scenarios import SCENARIOS
from src.fact_derivation import assess
from src.response_templates import build_response

ASSESSMENT_DATE = date(2026, 12, 18)

OUTPUT = ROOT / "data" / "processed"
SYNTHETIC = ROOT / "data" / "synthetic"

# Entire scenario families stay together.
VALIDATION_FAMILIES = {
    "kisan_new_nri",
    "vishwakarma_family_government",
}


def write_jsonl(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(
                json.dumps(record, ensure_ascii=False)
                + "\n"
            )


def main():
    prompt = (
        ROOT / "configs" / "system_prompt.txt"
    ).read_text(encoding="utf-8-sig").strip()

    prompt += (
        "\nFor this dataset, the assessment date "
        "is 2026-12-18."
    )

    datasets = {
        "train": [],
        "validation": [],
    }

    canonical = {
        "train": [],
        "validation": [],
    }

    for scenario in SCENARIOS:
        scheme = scenario["scheme"]

        result = assess(
            scheme,
            scenario["facts"],
            assessment_date=ASSESSMENT_DATE,
        )

        split = (
            "validation"
            if scenario["family"] in VALIDATION_FAMILIES
            else "train"
        )

        canonical[split].append({
            **scenario,
            "assessment_date": ASSESSMENT_DATE.isoformat(),
            "expected": result,
        })

        for language, question in scenario["questions"].items():

            answer = build_response(
                scheme,
                result,
                language,
            )

            datasets[split].append({
                "messages": [
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": question,
                    },
                    {
                        "role": "assistant",
                        "content": json.dumps(
                            answer,
                            ensure_ascii=False,
                        ),
                    },
                ]
            })

    for split, rows in datasets.items():
        path = OUTPUT / f"{split}_v3.jsonl"

        write_jsonl(path, rows)

        write_jsonl(
            SYNTHETIC / f"{split}_v3_scenarios.jsonl",
            canonical[split],
        )

        counts = Counter(
            json.loads(
                row["messages"][2]["content"]
            )["status"]
            for row in rows
        )

        print(split, len(rows), dict(counts))

        print(
            "SHA256:",
            hashlib.sha256(path.read_bytes()).hexdigest()
        )


if __name__ == "__main__":
    main()