
from pathlib import Path
import os

from dotenv import load_dotenv
from adaption import Adaption

ROOT = Path(__file__).resolve().parents[1]


def get_client():

    load_dotenv(ROOT / ".env")

    if not os.getenv("ADAPTION_API_KEY"):
        raise RuntimeError(
            "ADAPTION_API_KEY is missing."
        )

    return Adaption()