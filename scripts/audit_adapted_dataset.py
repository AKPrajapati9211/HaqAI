
from pathlib import Path
from collections import Counter
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.schema import EligibilityResponse

SOURCE = ROOT / "data/processed/adaption_pilot.jsonl"
REPORT = ROOT / "reports/adaption_quality_audit.json"
ORIGINAL = ROOT / "data/processed/train_scaled.jsonl"


def read_jsonl(path):
    with path.open(encoding="utf-8-sig") as f:
        return [
            json.loads(line)
            for line in f
            if line.strip()
        ]


def parse_json(value):
    if isinstance(value, (dict, list)):
        return value

    if not isinstance(value, str):
        raise ValueError("Missing JSON content")

    value = value.strip()

    value = re.sub(
        r"^```(?:json)?\s*",
        "",
        value,
        flags=re.IGNORECASE,
    )

    value = re.sub(r"\s*```$", "", value)

    return json.loads(value)


def extract_question(prompt):
    messages = parse_json(prompt)

    if not isinstance(messages, list):
        raise ValueError("Prompt is not a message list")

    users = [
        m["content"]
        for m in messages
        if m.get("role") == "user"
    ]

    if len(users) != 1:
        raise ValueError("Expected one user message")

    return users[0]


def main():

    rows = read_jsonl(SOURCE)

    originals = {
        row["messages"][1]["content"]:
            json.loads(row["messages"][2]["content"])
        for row in read_jsonl(ORIGINAL)
    }

    counts = Counter()
    statuses = Counter()
    schemes = Counter()
    languages = Counter()
    sources = Counter()
    errors = []
    seen = set()

    for index, row in enumerate(rows, 1):

        sources[
            str(row.get("expand_row_source"))
        ] += 1

        try:

            question = extract_question(
                row.get("original_prompt")
            )

            if question in seen:
                counts["duplicate_questions"] += 1

            seen.add(question)

            completion = row.get(
                "enhanced_completion"
            )

            if isinstance(completion, str):
                if completion.strip().startswith("```"):
                    counts["markdown_wrapped"] += 1

            answer = EligibilityResponse.model_validate(
                parse_json(completion)
            )

            counts["valid_schema"] += 1

            statuses[answer.status.value] += 1
            schemes[answer.scheme or "OUT_OF_SCOPE"] += 1
            languages[answer.language] += 1

            original = originals.get(question)

            if original is None:

                counts["unmatched_questions"] += 1
                counts["requires_semantic_review"] += 1

            else:

                counts["matched_original_questions"] += 1

                if answer.status.value != original["status"]:
                    counts["label_changed"] += 1

                elif answer.scheme != original["scheme"]:
                    counts["scheme_changed"] += 1

                elif answer.language != original["language"]:
                    counts["language_changed"] += 1

                else:
                    counts["original_fields_preserved"] += 1

            if row.get("original_completion") is None:
                counts["missing_original_completion"] += 1

            # Candidate warnings, not definitive
            # policy violation classifications.
            text = json.dumps(
                answer.model_dump(mode="json"),
                ensure_ascii=False
            ).casefold()

            if answer.scheme == "PM-KISAN":

                if any(term in text for term in [
                    "gst registration",
                    "msme registration",
                    "file income tax",
                    "filing income tax",
                    "professional degree",
                ]):
                    counts["possible_kisan_policy_drift"] += 1

        except Exception as exc:

            counts["invalid_rows"] += 1

            errors.append({
                "row": index,
                "error": str(exc),
            })

    report = {
        "total_rows": len(rows),
        "audit_counts": dict(counts),
        "expansion_sources": dict(sources),
        "status_counts": dict(statuses),
        "scheme_counts": dict(schemes),
        "language_counts": dict(languages),
        "schema_validity_rate": (
            counts["valid_schema"] / len(rows)
            if rows else 0
        ),
        "error_samples": errors[:20],
        "semantic_review_complete": False,
    }

    REPORT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    main()