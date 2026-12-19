
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

STATE = ROOT / "reports/adaption_dataset.json"
BLUEPRINT = ROOT / "configs/adaption_blueprint.txt"
RUNS = ROOT / "reports/adaption_runs"


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--max-rows",
        type=int,
        default=30
    )

    parser.add_argument(
        "--expand",
        type=int,
        default=0
    )

    parser.add_argument(
        "--budget",
        type=float,
        default=50
    )

    parser.add_argument(
        "--run",
        action="store_true"
    )

    args = parser.parse_args()

    if args.max_rows <= 0:
        raise ValueError("max-rows must be positive")

    if args.expand < 0 or args.budget <= 0:
        raise ValueError("Invalid expansion or budget")

    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    dataset_id = state["dataset_id"]

    blueprint = BLUEPRINT.read_text(
        encoding="utf-8-sig"
    ).strip()

    client = get_client()

    config = {
        "column_mapping": {
            "chat": "messages"
        },
        "training_type": "instruction_dataset",
        "recipe_specification": {
            "recipes": {
                "deduplication": True,
                "prompt_rephrase": False,
                "reasoning_traces": False,
            }
        },
        "brand_controls": {
            "blueprint": blueprint,
            "hallucination_mitigation": False,
        },
        "job_specification": {
            "max_rows": args.max_rows
        },
    }

    if args.expand > 0:
        config["expand"] = {
            "similar_rows": args.expand
        }
    else:
        config["language_expansion"] = None

    print("Dataset:", dataset_id)
    print("Source row limit:", args.max_rows)
    print("Requested expansion:", args.expand)

    estimate = client.datasets.adapt(
        dataset_id,
        **config,
        estimate=True,
    )

    estimated_credits = float(
        estimate.estimated_credits_consumed
    )

    print("Estimated credits:", estimated_credits)
    print("Configured budget:", args.budget)

    if not args.run:
        print("Estimate only. No run started.")
        return

    if estimated_credits > args.budget:
        raise RuntimeError(
            "Estimated credits exceed budget."
        )

    if state.get("adaptation_run_id"):
        raise RuntimeError(
            "A previous adaptation run is recorded. "
            "Inspect and export it before another run."
        )

    confirmation = input(
        "Type CONFIRM to start paid adaptation: "
    )

    if confirmation != "CONFIRM":
        print("Cancelled.")
        return

    run = client.datasets.adapt(
        dataset_id,
        **config,
    )

    run_id = run.run_id

    state["adaptation_run_id"] = run_id

    STATE.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )

    RUNS.mkdir(parents=True, exist_ok=True)

    record = {
        "dataset_id": dataset_id,
        "run_id": run_id,
        "estimated_credits": estimated_credits,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "blueprint_sha256": hashlib.sha256(
            blueprint.encode("utf-8")
        ).hexdigest(),
        "configuration": config,
    }

    path = RUNS / f"{run_id}.json"

    path.write_text(
        json.dumps(
            record,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8",
    )

    print("Run ID:", run_id)
    print("Run configuration saved:", path)


if __name__ == "__main__":
    main()