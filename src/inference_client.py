
import os
import json
import re

import requests
from dotenv import load_dotenv

from src.schema import EligibilityResponse

load_dotenv()


def backend_configured():

    return bool(
        os.getenv("HAQAI_INFERENCE_URL")
        and os.getenv("HAQAI_API_KEY")
    )


def parse_model_response(text):

    if not isinstance(text, str):
        raise ValueError("Expected text response")

    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(r"\s*```$", "", text)

    answer = EligibilityResponse.model_validate_json(
        text
    )

    if answer.scheme not in {
        "PM-KISAN",
        "PM-UJJWALA",
        "PM-VISHWAKARMA",
        None,
    }:
        raise ValueError("Unsupported scheme")

    if answer.language not in {
        "english", "hindi", "hinglish"
    }:
        raise ValueError("Unsupported language")

    return answer.model_dump(mode="json")


def predict(question):

    if not backend_configured():
        raise RuntimeError(
            "Inference backend is not configured."
        )

    url = os.environ["HAQAI_INFERENCE_URL"].rstrip("/")
    key = os.environ["HAQAI_API_KEY"]

    response = requests.post(
        f"{url}/predict",
        headers={"X-API-Key": key},
        json={"question": question},
        timeout=180,
    )

    response.raise_for_status()

    result = response.json()

    return {
        "model": result.get("model"),
        "answer": parse_model_response(
            result["response"]
        ),
        "latency_seconds": result.get(
            "latency_seconds"
        ),
    }