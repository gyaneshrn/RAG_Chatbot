import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Load environment variables from .env file
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    # Override with GROQ_MODEL; this default is available on Groq's developer plan.
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    GROK_FREE_TEIR_MODEL = os.getenv("GROK_FREE_TEIR_MODEL")
    PORTKEY_API_KEY = os.getenv("PORTKEY_API_KEY")

    GROQ_SLUG = os.getenv("GROQ_SLUG")
    GROQ_SLUG_2 = os.getenv("GROQ_SLUG_2")
    
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    ZILLIZ_URI = os.getenv("ZILLIZ_URI")
    ZILLIZ_TOKEN = os.getenv("ZILLIZ_TOKEN")
    ZILLIZ_COLLECTION = os.getenv("ZILLIZ_COLLECTION", "enterprise_rag")


settings = Settings()
