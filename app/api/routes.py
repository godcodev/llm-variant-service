from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.llm.client import generate_single_line
from app.models.schemas import (
    GenerateRequest,
    GenerateResponse,
    VariantOut,
    SummaryOut,
)
from app.services.request_service import create_request_and_generate
from app.core.db import get_db
from app.models.db_models import RequestModel
from app.pipeline.generator import LLMGenerationError

from pydantic import BaseModel

router = APIRouter()


@router.get(
    "/health",
    tags=["health"],
    summary="Service health check",
    description="Simple liveness endpoint to verify the API is up.",
)
async def health_check() -> dict:
    return {"status": "ok"}


class GenerateTestRequest(BaseModel):
    topic: str
    tone: str = "friendly"


class GenerateTestResponse(BaseModel):
    topic: str
    tone: str
    text: str


@router.post(
    "/generate-test",
    response_model=GenerateTestResponse,
    tags=["generation"],
    summary="Basic single-line generation (test only)",
    description=(
        "Lightweight endpoint used for testing the LangChain + OpenAI integration. "
        "Generates a single short line of marketing copy."
    ),
)
async def generate_test(payload: GenerateTestRequest) -> GenerateTestResponse:
    text = await generate_single_line(topic=payload.topic, tone=payload.tone)
    return GenerateTestResponse(topic=payload.topic, tone=payload.tone, text=text)


@router.post(
    "/generate",
    response_model=GenerateResponse,
    tags=["generation"],
    summary="Generate and validate multiple text variants",
    response_description="The generated variants along with validation status and summary statistics.",
    description=(
        "Generates multiple short text variants via LLM for a given topic/context/tone, "
        "validates each variant (length, banned words, topic keywords), persists the request "
        "and variants, and returns a full summary."
    ),
)
async def generate(
    payload: GenerateRequest,
    db: Session = Depends(get_db),
) -> GenerateResponse:
    try:
        request: RequestModel = await create_request_and_generate(
            db=db,
            topic=payload.topic,
            context=payload.context,
            tone=payload.tone,
            num_variants=payload.num_variants,
        )
    except LLMGenerationError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        ) from e

    variants_out: List[VariantOut] = [
        VariantOut(
            id=variant.id,
            text=variant.text,
            status=variant.status,
            rejection_reason=variant.rejection_reason,
        )
        for variant in request.variants
    ]

    summary = SummaryOut(
        total=request.summary_total,
        passed=request.summary_passed,
        failed=request.summary_failed,
    )

    return GenerateResponse(
        request_id=request.id,
        topic=request.topic,
        context=request.context or "",
        tone=request.tone,
        variants=variants_out,
        summary=summary,
        generated_at=request.generated_at,
    )


@router.get(
    "/requests/{request_id}",
    response_model=GenerateResponse,
    tags=["requests"],
    summary="Fetch a previously generated request",
    description=(
        "Retrieve a previously generated request by its ID, including all variants, "
        "their validation status, and summary statistics."
    ),
)
async def get_request(
    request_id: str,
    db: Session = Depends(get_db),
) -> GenerateResponse:
    request: RequestModel | None = (
        db.query(RequestModel)
        .filter(RequestModel.id == request_id)
        .first()
    )

    if request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Request {request_id} not found",
        )

    variants_out: List[VariantOut] = [
        VariantOut(
            id=variant.id,
            text=variant.text,
            status=variant.status,
            rejection_reason=variant.rejection_reason,
        )
        for variant in request.variants
    ]

    summary = SummaryOut(
        total=request.summary_total,
        passed=request.summary_passed,
        failed=request.summary_failed,
    )

    return GenerateResponse(
        request_id=request.id,
        topic=request.topic,
        context=request.context or "",
        tone=request.tone,
        variants=variants_out,
        summary=summary,
        generated_at=request.generated_at,
    )
