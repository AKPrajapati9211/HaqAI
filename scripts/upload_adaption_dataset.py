
from pathlib import Path
import hashlib
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

DATASET = ROOT / "data/processed/train_scaled.jsonl"
STATE = ROOT / "reports/adaption_dataset.json"


def main():

    if not DATASET.exists():
        raise FileNotFoundError(DATASET)

    checksum = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    client = get_client()

    # Avoid uploading the same dataset repeatedly.
    if STATE.exists():

        previous = json.loads(
            STATE.read_text(encoding="utf-8")
        )

        if previous.get("sha256") != checksum:
            raise RuntimeError(
                "Local dataset has changed. "
                "Archive the previous state before uploading."
            )

        dataset_id = previous["dataset_id"]

        print("Reusing dataset:", dataset_id)

    else:

        dataset = client.datasets.upload_file(
            str(DATASET)
        )

        dataset_id = dataset.dataset_id

        STATE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        STATE.write_text(
            json.dumps({
                "dataset_id": dataset_id,
                "source_file": str(
                    DATASET.relative_to(ROOT)
                ),
                "sha256": checksum,
            }, indent=2),
            encoding="utf-8",
        )

        print("Dataset ID:", dataset_id)

    deadline = time.monotonic() + 600

    while time.monotonic() < deadline:

        status = client.datasets.get_status(
            dataset_id
        )

        print("Status:", status.status)

        if status.status == "failed":
            raise RuntimeError(
                f"Import failed: {status.error_data}"
            )

        if status.row_count is not None:

            print(
                "Imported rows:",
                status.row_count
            )

            return

        time.sleep(5)

    raise TimeoutError(
        "Dataset ingestion is still pending. "
        "Run this script again to check status."
    )


if __name__ == "__main__":
    main()