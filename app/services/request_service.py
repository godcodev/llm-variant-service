from typing import List
from datetime import datetime, timezone
import uuid

from sqlalchemy.orm import Session

from app.pipeline.generator import generate_variants, LLMGenerationError
from app.pipeline.validator import validate_variant, ValidationResult
from app.models.db_models import RequestModel, VariantModel


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


async def create_request_and_generate(
    db: Session,
    topic: str,
    context: str,
    tone: str,
    num_variants: int,
) -> RequestModel:
    """
    - Creates and persists RequestModel + VariantModel rows in a single transaction.
    - If LLM generation fails, rolls back and raises LLMGenerationError.
    """
    request_id = f"req-{uuid.uuid4()}"
    now = _now_utc()

    request = RequestModel(
        id=request_id,
        topic=topic,
        context=context,
        tone=tone,
        num_variants=num_variants,
        created_at=now,
        generated_at=None,
        summary_total=0,
        summary_passed=0,
        summary_failed=0,
    )

    db.add(request)

    try:
        texts = await generate_variants(
            topic=topic,
            context=context,
            tone=tone,
            num_variants=num_variants,
        )

        passed = 0
        failed = 0
        variants: List[VariantModel] = []

        for idx, text in enumerate(texts, start=1):
            variant_id = f"var-{idx}"
            validation: ValidationResult = validate_variant(text=text, topic=topic)

            status = "passed" if validation.passed else "failed"
            if validation.passed:
                passed += 1
            else:
                failed += 1

            rejection_reason = (
                "; ".join(validation.reasons) if validation.reasons else None
            )

            variant = VariantModel(
                id=variant_id,
                request_id=request.id,
                text=text,
                status=status,
                rejection_reason=rejection_reason,
                raw_llm_output=text,
                created_at=_now_utc(),
            )
            db.add(variant)
            variants.append(variant)

        total = len(variants)

        request.summary_total = total
        request.summary_passed = passed
        request.summary_failed = failed
        request.generated_at = _now_utc()

        db.commit()
        db.refresh(request)
        return request

    except LLMGenerationError:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise
