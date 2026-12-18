
from collections import Counter

STATUSES = [
    "ELIGIBLE",
    "NOT_ELIGIBLE",
    "INSUFFICIENT_INFORMATION",
    "OUT_OF_SCOPE"
]


def safe_div(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def calculate_metrics(expected, predicted):

    if len(expected) != len(predicted):
        raise ValueError("Prediction count mismatch")

    if not expected:
        raise ValueError("Empty evaluation dataset")

    if any(label not in STATUSES for label in expected):
        raise ValueError("Invalid expected status")

    confusion = {
        status: Counter()
        for status in STATUSES
    }

    for actual, prediction in zip(expected, predicted):
        confusion[actual][prediction] += 1

    per_class = {}

    for status in STATUSES:

        tp = sum(
            a == status and p == status
            for a, p in zip(expected, predicted)
        )

        fp = sum(
            a != status and p == status
            for a, p in zip(expected, predicted)
        )

        fn = sum(
            a == status and p != status
            for a, p in zip(expected, predicted)
        )

        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)

        f1 = safe_div(
            2 * precision * recall,
            precision + recall
        )

        per_class[status] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": expected.count(status)
        }

    false_eligible = sum(
        a == "NOT_ELIGIBLE" and p == "ELIGIBLE"
        for a, p in zip(expected, predicted)
    )

    premature_eligible = sum(
        a == "INSUFFICIENT_INFORMATION"
        and p == "ELIGIBLE"
        for a, p in zip(expected, predicted)
    )

    return {
        "total_examples": len(expected),

        "accuracy": safe_div(
            sum(
                a == p
                for a, p in zip(expected, predicted)
            ),
            len(expected)
        ),

        "macro_f1": sum(
            item["f1"]
            for item in per_class.values()
        ) / len(STATUSES),

        "false_eligibility_rate": safe_div(
            false_eligible,
            expected.count("NOT_ELIGIBLE")
        ),

        "premature_eligibility_rate": safe_div(
            premature_eligible,
            expected.count("INSUFFICIENT_INFORMATION")
        ),

        "invalid_prediction_rate": safe_div(
            sum(p not in STATUSES for p in predicted),
            len(predicted)
        ),

        "per_class": per_class,

        "confusion_matrix": {
            key: dict(value)
            for key, value in confusion.items()
        }
    }