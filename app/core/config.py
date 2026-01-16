import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"

    @classmethod
    def from_env(cls) -> "Settings":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in environment or .env file")
        
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return cls(openai_api_key=api_key, openai_model=model)
    

settings = Settings.from_env()