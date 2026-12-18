
from pathlib import Path
from datetime import date
from collections import Counter
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.schema import EligibilityResponse
from src.fact_derivation import assess
from src.response_templates import build_response


def read_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    families = set()
    questions = set()
    report = {}

    for split in ("train", "validation"):
        scenarios = read_jsonl(
            ROOT / "data" / "synthetic"
            / f"{split}_v3_scenarios.jsonl"
        )

        examples = read_jsonl(
            ROOT / "data" / "processed"
            / f"{split}_v3.jsonl"
        )

        expected_examples = []

        for scenario in scenarios:
            family = scenario["family"]

            require(
                family not in families,
                f"Repeated scenario family: {family}"
            )

            families.add(family)

            result = assess(
                scenario["scheme"],
                scenario["facts"],
                assessment_date=date.fromisoformat(
                    scenario["assessment_date"]
                ),
            )

            require(
                result == scenario["expected"],
                "Canonical label mismatch"
            )

            for lang, question in scenario["questions"].items():
                expected_examples.append((
                    question,
                    build_response(
                        scenario["scheme"],
                        result,
                        lang,
                    )
                ))

        require(
            len(examples) == len(expected_examples),
            f"Example count mismatch: {split}"
        )

        counts = Counter()
        languages = Counter()

        for row, expected in zip(
            examples, expected_examples
        ):
            messages = row["messages"]

            require(
                [m["role"] for m in messages]
                == ["system", "user", "assistant"],
                "Invalid message roles"
            )

            question = messages[1]["content"]

            require(
                question not in questions,
                "Duplicate question"
            )

            questions.add(question)

            require(
                question == expected[0],
                "Question mismatch"
            )

            answer = EligibilityResponse.model_validate_json(
                messages[2]["content"]
            )

            require(
                answer.model_dump(mode="json") == expected[1],
                "Response mismatch"
            )

            counts[answer.status.value] += 1
            languages[answer.language] += 1

        report[split] = {
            "examples": len(examples),
            "scenario_families": len(scenarios),
            "status_counts": dict(counts),
            "language_counts": dict(languages),
        }

    output = ROOT / "reports" / "dataset_validation_v3.json"
    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))
    print("PASS: structural and label consistency checks")


if __name__ == "__main__":
    main()