from typing import List, Dict, Any
import logging

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.llm.client import llm

logger = logging.getLogger(__name__)


class LLMGenerationError(Exception):
    """Raised when the LLM cannot produce valid output after retries."""


multi_variant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are an assistant that generates concise, single-sentence marketing text variants. "
                "Each variant MUST be between 10 and 120 characters, avoid certain banned words, and clearly "
                "reference the given topic."
            ),
        ),
        (
            "human",
            (
                "Topic: {topic}\n"
                "Context: {context}\n"
                "Tone: {tone}\n"
                "Number of variants: {num_variants}\n\n"
                "Constraints:\n"
                "- Each variant must be between 10 and 120 characters.\n"
                "- Avoid these words: scam, miracle, guaranteed, cure, free, secret, instant.\n"
                "- Each variant must clearly reference the topic.\n\n"
                "Return ONLY valid JSON in the following format (no extra text):\n"
                "{{\n"
                '  "variants": [\n'
                '    "text 1",\n'
                '    "text 2",\n'
                "    ...\n"
                "  ]\n"
                "}}\n"
            ),
        ),
    ]
)

json_parser = JsonOutputParser()

MAX_LLM_ATTEMPTS = 3


async def generate_variants(
    topic: str, context: str, tone: str, num_variants: int
) -> List[str]:
    """
    Generate multiple raw variants using LangChain + OpenAI.

    - Uses a small retry loop to handle transient API issues or formatting errors.
    - Raises LLMGenerationError if all attempts fail.
    """
    last_error: Exception | None = None

    for attempt in range(1, MAX_LLM_ATTEMPTS + 1):
        try:
            chain = multi_variant_prompt | llm | json_parser

            result: Dict[str, Any] = await chain.ainvoke(
                {
                    "topic": topic,
                    "context": context,
                    "tone": tone,
                    "num_variants": num_variants,
                }
            )

            raw_variants = result.get("variants", [])

            variants: List[str] = []
            for v in raw_variants:
                if isinstance(v, str):
                    cleaned = v.strip()
                    if cleaned:
                        variants.append(cleaned)

            return variants

        except Exception as e:
            last_error = e
            logger.warning(
                "LLM generate_variants attempt %d failed: %s", attempt, repr(e)
            )

    msg = "Failed to generate variants after multiple attempts"
    logger.error("%s. Last error: %r", msg, last_error)
    raise LLMGenerationError(msg) from last_error
