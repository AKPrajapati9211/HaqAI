
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evaluation.metrics import calculate_metrics
from src.schema import EligibilityResponse


def read_jsonl(path):
    return [
        json.loads(line)
        for line in Path(path).read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--benchmark", required=True)
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    benchmark = read_jsonl(args.benchmark)
    prediction_rows = read_jsonl(args.predictions)

    benchmark_ids = [row["id"] for row in benchmark]
    prediction_ids = [row["id"] for row in prediction_rows]

    if len(set(benchmark_ids)) != len(benchmark_ids):
        raise ValueError("Duplicate benchmark IDs")

    if len(set(prediction_ids)) != len(prediction_ids):
        raise ValueError("Duplicate prediction IDs")

    if set(prediction_ids) - set(benchmark_ids):
        raise ValueError("Unexpected prediction IDs")

    predictions = {
        row["id"]: row["response"]
        for row in prediction_rows
    }

    expected = []
    predicted = []

    valid_json = 0
    correct_language = 0
    correct_scheme = 0

    errors = []

    for row in benchmark:
        expected.append(row["expected_status"])

        raw = predictions.get(row["id"])

        try:
            if isinstance(raw, dict):
                response = EligibilityResponse.model_validate(raw)
            else:
                response = EligibilityResponse.model_validate_json(
                    raw
                )

            status = response.status.value
            valid_json += 1

            if response.language == row["language"]:
                correct_language += 1

            if response.scheme == row["scheme"]:
                correct_scheme += 1

        except Exception:
            status = "INVALID_JSON"

        predicted.append(status)

        if status != row["expected_status"]:
            errors.append({
                "id": row["id"],
                "expected": row["expected_status"],
                "predicted": status,
                "tags": row.get("tags", []),
            })

    metrics = calculate_metrics(expected, predicted)

    n = len(benchmark)

    metrics.update({
        "valid_schema_rate": valid_json / n,
        "language_field_accuracy": correct_language / n,
        "scheme_accuracy": correct_scheme / n,
        "policy_review_complete": all(
            row.get("review_status") == "VERIFIED"
            for row in benchmark
        ),
        "errors": errors,
    })

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()