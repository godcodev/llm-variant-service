from typing import List, Optional, Literal
from datetime import datetime, timezone

from pydantic import BaseModel, conint, constr, ConfigDict


class GenerateRequest(BaseModel):
    topic: constr(strip_whitespace=True, min_length=1)
    context: str = ""
    tone: str = "friendly"
    num_variants: conint(ge=1, le=20) = 5

    # This adds examples into the OpenAPI schema (/docs)
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "summary": "Basic wellness example",
                    "description": "Generate 3 calm, friendly taglines for a sleep-support product.",
                    "value": {
                        "topic": "Sleep Support Gummies",
                        "context": "Audience: adults with mild sleep issues, wellness brand.",
                        "tone": "calm and trustworthy",
                        "num_variants": 3,
                    },
                },
                {
                    "summary": "Fitness product example",
                    "value": {
                        "topic": "Home Pilates Kit",
                        "context": "Beginner-friendly, compact fitness gear.",
                        "tone": "motivational, energetic",
                        "num_variants": 5,
                    },
                },
            ]
        }
    )


class VariantOut(BaseModel):
    id: str
    text: str
    status: Literal["passed", "failed"]
    rejection_reason: Optional[str] = None


class SummaryOut(BaseModel):
    total: int
    passed: int
    failed: int


class GenerateResponse(BaseModel):
    request_id: str
    topic: str
    context: str
    tone: str
    variants: List[VariantOut]
    summary: SummaryOut
    generated_at: datetime

    @classmethod
    def now_utc(cls) -> datetime:
        return datetime.now(timezone.utc)
