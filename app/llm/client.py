from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings

llm = ChatOpenAI(
    model=settings.openai_model,
    api_key=settings.openai_api_key,
    temperature=0.7,
    max_retries=3,
    timeout=30,
)

test_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an assistant that writes very short marketing copy (max 1 sentence).",
        ),
        (
            "human",
            "Write one short line for topic '{topic}' with tone '{tone}'.",
        ),
    ]
)


async def generate_single_line(topic: str, tone: str) -> str:
    chain = test_prompt | llm
    response = await chain.ainvoke({"topic": topic, "tone": tone})
    return response.content.strip()
