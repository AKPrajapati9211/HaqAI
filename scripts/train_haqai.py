
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import argparse
import json
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

STATE = ROOT / "reports/raw_training_dataset.json"
RECOMMENDATION = ROOT / "reports/training_recommendation.json"
TRAINING_STATE = ROOT / "reports/autoscientist_run.json"

DATASET = ROOT / "data/processed/autoscientist_train.jsonl"

MODEL = "Qwen/Qwen3.5-2B"


def save_state(data):
    TRAINING_STATE.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--run",
        action="store_true",
    )

    args = parser.parse_args()

    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    recommendation = json.loads(
        RECOMMENDATION.read_text(encoding="utf-8")
    )

    dataset_id = state["dataset_id"]

    checksum = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    if checksum != state["sha256"]:
        raise RuntimeError(
            "Local training dataset has changed."
        )

    if recommendation["dataset_id"] != dataset_id:
        raise RuntimeError(
            "Recommendation dataset mismatch."
        )

    if recommendation["recommendation"]["model"] != MODEL:
        raise RuntimeError(
            "Recommended model mismatch."
        )

    client = get_client()

    status = client.datasets.get_status(
        dataset_id
    )

    if status.status != "succeeded":
        raise RuntimeError(
            f"Dataset not ready: {status.status}"
        )

    config = {
        "dataset_id": dataset_id,
        "model": MODEL,
        "training_method": "instruction",
        "data_format": "chat",
        "augmentation_domain_rows": 600,
        "augmentation_general_rows": 0,
        "max_iterations": 1,
    }

    print("\nHAQAI TRAINING CONFIGURATION")

    print(json.dumps(config, indent=2))

    print("\nDataset rows:", status.row_count)

    print("\nRECOMMENDED HYPERPARAMETERS")

    print(json.dumps(
        recommendation["recommendation"]["hyperparams"],
        indent=2,
    ))

    if not args.run:
        print("\nPreview only. No training launched.")
        return

    if TRAINING_STATE.exists():
        raise RuntimeError(
            "A training submission is already recorded. "
            "Check its remote status before retrying."
        )

    print("\nWARNING:")
    print("This operation may consume training credits.")
    print("Training cost must be checked separately.")

    confirmation = input(
        "\nType TRAIN HAQAI to continue: "
    ).strip()

    if confirmation != "TRAIN HAQAI":
        print("Cancelled.")
        return

    key = str(uuid.uuid4())

    record = {
        "model_name": "HaqAI-2B-v1",
        "dataset_id": dataset_id,
        "dataset_sha256": checksum,
        "idempotency_key": key,
        "configuration": config,
        "recommended_hyperparams":
            recommendation["recommendation"]["hyperparams"],
        "submitted_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "submission_status": "SUBMITTING",
    }

    save_state(record)

    try:

        run = client.autoscientist.create(
            **config,
            idempotency_key=key,
        )

    except Exception as exc:

        record["submission_status"] = (
            "SUBMISSION_UNCONFIRMED"
        )

        record["error"] = str(exc)

        save_state(record)

        raise

    result = run.model_dump(mode="json")

    record["submission_status"] = "SUBMITTED"
    record["response"] = result

    save_state(record)

    print("\nTRAINING SUBMITTED")

    print(json.dumps(result, indent=2))

    print("\nSaved:", TRAINING_STATE)


if __name__ == "__main__":
    main()