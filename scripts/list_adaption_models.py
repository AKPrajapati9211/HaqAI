
from pathlib import Path
import inspect
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client


def main():

    client = get_client()

    print("LIST MODELS SIGNATURE:")
    print(inspect.signature(
        client.autoscientist.list_models
    ))

    print("\nAVAILABLE MODELS:")

    result = client.autoscientist.list_models()

    if hasattr(result, "model_dump"):
        data = result.model_dump(mode="json")

    elif isinstance(result, list):
        data = [
            item.model_dump(mode="json")
            if hasattr(item, "model_dump")
            else item
            for item in result
        ]

    else:
        data = result

    text = json.dumps(
        data,
        indent=2,
        default=str,
        ensure_ascii=False,
    )

    print(text)

    output = REPORTS = ROOT / "reports"
    output.mkdir(exist_ok=True)

    (output / "adaption_models.json").write_text(
        text,
        encoding="utf-8",
    )

    print("\nHYPERPARAMETER RECOMMENDATION SIGNATURE:")

    print(inspect.signature(
        client.autoscientist.recommend_hyperparams
    ))


if __name__ == "__main__":
    main()