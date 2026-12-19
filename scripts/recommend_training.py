
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset-id",
        required=True,
    )

    parser.add_argument(
        "--model",
        default="Qwen/Qwen3.5-2B",
    )

    parser.add_argument(
        "--domain-rows",
        type=int,
        default=0,
    )

    parser.add_argument(
        "--general-rows",
        type=int,
        default=0,
    )

    args = parser.parse_args()

    if min(args.domain_rows, args.general_rows) < 0:
        raise ValueError("Invalid augmentation size")

    client = get_client()

    result = client.autoscientist.recommend_hyperparams(
        dataset_id=args.dataset_id,
        model=args.model,
        augmentation_domain_rows=args.domain_rows,
        augmentation_general_rows=args.general_rows,
    )

    data = result.model_dump(mode="json")

    report = {
        "dataset_id": args.dataset_id,
        "requested_model": args.model,
        "augmentation_domain_rows": args.domain_rows,
        "augmentation_general_rows": args.general_rows,
        "recommendation": data,
    }

    output = (
        ROOT / "reports/training_recommendation.json"
    )

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))
    print("Recommendation only. No training launched.")


if __name__ == "__main__":
    main()