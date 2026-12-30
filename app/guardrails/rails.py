import logfire
from nemoguardrails import RailsConfig, LLMRails
from langchain_groq import ChatGroq

from app.config import settings
from app.guardrails.colang_rules import YAML_RULES, COLANG_CONTENT, RAIL_INDICATORS

_rails: LLMRails = None


def initialize_rails()-> None:
    """
    Build the NeMo LLMRails singleton at app startup.
    Uses llama-3.1-8b-instant for fast intent classification at the gate —
    the heavier llama-3.3-70b-versatile is reserved for the RAG pipeline.
    """
    global _rails

    guardLLM = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL_LLAMA_8B,
        temperature=0,
    )

    config = RailsConfig.from_content(
        colang_content=COLANG_CONTENT,
        yaml_rules=YAML_RULES,
    )

    _rails = LLMRails(config=config, llm=guardLLM)
    logfire.info("NeMo Guardrails initialized successfully.")



def guard(message: str) -> tuple[bool, str]:
    """
    Run a user message through the NeMo rails gate.

    Returns:
        (True,  rail_response) — a rail fired; return this response immediately,
                                skip the RAG pipeline entirely.
        (False, None)          — message is clean; proceed to LangGraph.
    """
    if _rails is None:
        logfire.warning("NeMo Guardrails not initialized. Skipping guard gate check.")
        return False, None

    with logfire.span("🛡️ Guardrails Check"):
        result = _rails.generate(messages=[{"role": "user", "content": message}])

        content = result.get("content", "") if isinstance(result, dict) else str(result)

        fired = any(indicator in content for indicator in RAIL_INDICATORS)
    
        if fired:
            logfire.info(f"🛡️ Guardrails fired | query='{message[:80]}'")
            return True, content

        logfire.info("✅ Guardrails passed.")
        return False, None
    