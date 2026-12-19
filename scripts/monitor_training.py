
from pathlib import Path
from datetime import datetime
import argparse
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

STATE = ROOT / "reports/autoscientist_run.json"
OUTPUT = ROOT / "reports/training_status.json"


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--experiment-id",
        default=None,
    )

    parser.add_argument(
        "--watch",
        action="store_true",
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=30,
    )

    args = parser.parse_args()

    if args.interval < 10:
        raise ValueError(
            "Polling interval must be at least 10 seconds"
        )

    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    response = state.get("response", {})

    experiment_id = (
        args.experiment_id
        or response.get("experiment_id")
        or response.get("id")
    )

    if not experiment_id:
        print(json.dumps(response, indent=2))
        raise RuntimeError(
            "Experiment ID not found. "
            "Supply --experiment-id explicitly."
        )

    client = get_client()

    print("Experiment ID:", experiment_id)

    while True:

        result = client.autoscientist.get(
            experiment_id
        )

        data = result.model_dump(mode="json")

        OUTPUT.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8",
        )

        status = data.get("status")

        print(
            "\n",
            datetime.now().isoformat(),
            "| Status:", status,
            flush=True,
        )

        print(
            json.dumps(data, indent=2),
            flush=True,
        )

        if status in {
            "succeeded",
            "failed",
            "cancelled",
        }:
            print("Training reached terminal status.")
            break

        if not args.watch:
            break

        time.sleep(args.interval)


if __name__ == "__main__":
    main()