
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.schema import EligibilityResponse

SOURCE = ROOT / "data/processed/train_final.jsonl"
OUTPUT = ROOT / "data/processed/autoscientist_train.jsonl"


def main():

    rows = []
    seen = set()
    counts = Counter()

    with SOURCE.open(encoding="utf-8-sig") as f:

        for line in f:

            if not line.strip():
                continue

            record = json.loads(line)
            messages = record["messages"]

            if [m["role"] for m in messages] != [
                "system", "user", "assistant"
            ]:
                raise ValueError("Invalid message roles")

            question = messages[1]["content"]

            if question in seen:
                raise ValueError("Duplicate question")

            seen.add(question)

            answer = EligibilityResponse.model_validate_json(
                messages[2]["content"]
            )

            completion = answer.model_dump_json()

            rows.append({
                "prompt": json.dumps(
                    messages[:2],
                    ensure_ascii=False,
                ),
                "completion": completion,
                "messages": [
                    *messages[:2],
                    {
                        "role": "assistant",
                        "content": completion,
                    },
                ],
            })

            counts[answer.status.value] += 1

    with OUTPUT.open("w", encoding="utf-8") as f:

        for row in rows:
            f.write(
                json.dumps(row, ensure_ascii=False)
                + "\n"
            )

    report = {
        "examples": len(rows),
        "status_counts": dict(counts),
        "file": str(OUTPUT.relative_to(ROOT)),
        "sha256": hashlib.sha256(
            OUTPUT.read_bytes()
        ).hexdigest(),
    }

    path = ROOT / "reports/autoscientist_data.json"

    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()