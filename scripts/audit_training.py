
from pathlib import Path
from collections import Counter
import json
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.schema import EligibilityResponse


def main():

    path = ROOT / "data/processed/train_scaled.jsonl"

    statuses = Counter()
    languages = Counter()
    schemes = Counter()

    questions = set()
    errors = []

    lines = path.read_text(
        encoding="utf-8"
    ).splitlines()

    for index, line in enumerate(lines, 1):

        try:
            row = json.loads(line)
            messages = row["messages"]

            if [m["role"] for m in messages] != [
                "system", "user", "assistant"
            ]:
                raise ValueError("Invalid message roles")

            question = messages[1]["content"]

            if question in questions:
                raise ValueError("Duplicate question")

            questions.add(question)

            answer = EligibilityResponse.model_validate_json(
                messages[2]["content"]
            )

            statuses[answer.status.value] += 1
            languages[answer.language] += 1
            schemes[answer.scheme or "OUT_OF_SCOPE"] += 1

        except Exception as exc:
            errors.append({
                "line": index,
                "error": str(exc),
            })

    report = {
        "examples": len(lines),
        "valid_examples": sum(statuses.values()),
        "status_counts": dict(statuses),
        "language_counts": dict(languages),
        "scheme_counts": dict(schemes),
        "sha256": hashlib.sha256(
            path.read_bytes()
        ).hexdigest(),
        "errors": errors,
    }

    output = ROOT / "reports/training_readiness.json"

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))

    if errors:
        raise ValueError("Training audit failed")

    print("PASS: structural training audit")


if __name__ == "__main__":
    main()