
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EligibilityStatus(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class EligibilityResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    scheme: Literal[
        "PM-KISAN",
        "PM-UJJWALA",
        "PM-VISHWAKARMA"
    ] | None

    status: EligibilityStatus

    language: Literal[
        "english",
        "hindi",
        "hinglish"
    ]

    reasons: list[str]

    missing_information: list[str]

    follow_up_questions: list[str]

    required_documents: list[str]

    source_references: list[str]

    explanation: str = Field(min_length=1)