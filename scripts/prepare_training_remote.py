
from pathlib import Path
import hashlib
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

DATASET = ROOT / "data/processed/autoscientist_train.jsonl"
STATE = ROOT / "reports/raw_training_dataset.json"

MODEL = "Qwen/Qwen3.5-2B"


def main():

    client = get_client()

    checksum = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    if STATE.exists():

        state = json.loads(
            STATE.read_text(encoding="utf-8")
        )

        if state["sha256"] != checksum:
            raise RuntimeError(
                "Training file has changed."
            )

        dataset_id = state["dataset_id"]

        print("Reusing dataset:", dataset_id)

    else:

        dataset = client.datasets.upload_file(
            str(DATASET),
            processing_mode="raw",
            column_mapping={
                "prompt": "prompt",
                "completion": "completion",
            },
        )

        dataset_id = dataset.dataset_id

        STATE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        STATE.write_text(
            json.dumps({
                "dataset_id": dataset_id,
                "sha256": checksum,
                "processing_mode": "raw",
                "model": MODEL,
            }, indent=2),
            encoding="utf-8",
        )

        print("New dataset ID:", dataset_id)

    deadline = time.monotonic() + 600

    while time.monotonic() < deadline:

        status = client.datasets.get_status(
            dataset_id
        )

        print(
            "Status:", status.status,
            "| Rows:", status.row_count,
            "| Progress:", status.progress,
            flush=True,
        )

        if status.status == "failed":
            raise RuntimeError(
                str(status.error_data)
            )

        if status.status == "succeeded":
            break

        time.sleep(10)

    else:
        raise TimeoutError(
            "Dataset not ready. "
            "Rerun this script to resume polling."
        )

    print("\nDataset ready for training.")

    recommendation = (
        client.autoscientist.recommend_hyperparams(
            dataset_id=dataset_id,
            model=MODEL,
            augmentation_domain_rows=0,
            augmentation_general_rows=0,
        )
    )

    report = {
        "dataset_id": dataset_id,
        "requested_model": MODEL,
        "recommendation": recommendation.model_dump(
            mode="json"
        ),
    }

    output = ROOT / "reports/training_recommendation.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))

    print("\nNo training job launched.")


if __name__ == "__main__":
    main()