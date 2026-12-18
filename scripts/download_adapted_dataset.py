
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client


def main():

    state = json.loads(
        (ROOT / "reports/adaption_dataset.json")
        .read_text(encoding="utf-8")
    )

    dataset_id = state["dataset_id"]

    if not state.get("adaptation_run_id"):
        raise RuntimeError(
            "No adaptation run recorded."
        )

    client = get_client()

    print("Waiting for Adaptive Data...")

    status = client.datasets.wait_for_completion(
        dataset_id,
        timeout=3600
    )

    print("Final status:", status.status)

    if status.status != "succeeded":
        raise RuntimeError(
            f"Adaptation not successful: {status.status}"
        )

    output = (
        ROOT / "data/processed/adaption_pilot.jsonl"
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if output.exists():
        raise FileExistsError(
            "Export already exists. Archive it first."
        )

    client.datasets.download(
        dataset_id,
        file_format="jsonl"
    ).write_to_file(str(output))

    report = {
        "dataset_id": dataset_id,
        "run_id": state["adaptation_run_id"],
        "file": str(output.relative_to(ROOT)),
        "size_bytes": output.stat().st_size,
        "sha256": hashlib.sha256(
            output.read_bytes()
        ).hexdigest(),
    }

    report_path = (
        ROOT / "reports/adaption_export.json"
    )

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()