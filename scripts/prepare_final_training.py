
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.schema import EligibilityResponse
from scripts.audit_adapted_dataset import (
    parse_json,
    extract_question,
)

DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"


def read_jsonl(path):
    with path.open(encoding="utf-8-sig") as f:
        return [
            json.loads(line)
            for line in f
            if line.strip()
        ]


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(
                json.dumps(row, ensure_ascii=False)
                + "\n"
            )


def main():

    originals = read_jsonl(
        DATA / "train_scaled.jsonl"
    )

    adapted = read_jsonl(
        DATA / "adaption_pilot.jsonl"
    )

    original_map = {
        row["messages"][1]["content"]: row
        for row in originals
    }

    candidates = []
    quarantine = []
    rejected = Counter()

    for index, row in enumerate(adapted, 1):

        try:
            question = extract_question(
                row.get("original_prompt")
            )

            answer = EligibilityResponse.model_validate(
                parse_json(
                    row.get("enhanced_completion")
                )
            ).model_dump(mode="json")

            original = original_map.get(question)

            if original is None:
                quarantine.append({
                    "row": index,
                    "question": question,
                    "answer": answer,
                    "review_status": "PENDING",
                })
                continue

            old = json.loads(
                original["messages"][2]["content"]
            )

            fields = ("status", "scheme", "language")

            if any(
                answer[k] != old[k]
                for k in fields
            ):
                rejected["changed_fields"] += 1
                continue

            candidates.append({
                "row": index,
                "question": question,
                "original_answer": old,
                "adapted_answer": answer,
                "review_status": "PENDING",
            })

        except Exception:
            rejected["invalid_schema_or_prompt"] += 1

    REPORTS.mkdir(exist_ok=True)

    write_jsonl(
        REPORTS / "adapted_review_candidates.jsonl",
        candidates,
    )

    write_jsonl(
        REPORTS / "adapted_quarantine.jsonl",
        quarantine,
    )

    # Only explicitly reviewed responses can
    # replace the original training answers.
    approved_path = (
        REPORTS / "approved_adapted_rows.json"
    )

    approved_ids = set()

    if approved_path.exists():
        approved_ids = set(json.loads(
            approved_path.read_text(
                encoding="utf-8-sig"
            )
        ))

    replacements = {
        row["question"]: row["adapted_answer"]
        for row in candidates
        if row["row"] in approved_ids
    }

    final_rows = []

    for row in originals:

        question = row["messages"][1]["content"]

        if question in replacements:

            row["messages"][2]["content"] = (
                json.dumps(
                    replacements[question],
                    ensure_ascii=False,
                )
            )

        final_rows.append(row)

    output = DATA / "train_final.jsonl"

    write_jsonl(output, final_rows)

    report = {
        "original_examples": len(originals),
        "adapted_examples": len(adapted),
        "review_candidates": len(candidates),
        "quarantined": len(quarantine),
        "approved_replacements": len(replacements),
        "rejected": dict(rejected),
        "final_examples": len(final_rows),
        "sha256": hashlib.sha256(
            output.read_bytes()
        ).hexdigest(),
    }

    (REPORTS / "final_training_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()