import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Load environment variables from .env file
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROK_FREE_TEIR_MODEL = os.getenv("GROK_FREE_TEIR_MODEL")

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    CLOUDFLARE_COLLECTION= "enterprise_rag"


settings = Settings()
