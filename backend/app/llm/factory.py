from backend.app.core.config import settings
from backend.app.llm.provider import LLMProvider
from backend.app.llm.real_provider import real_llm_provider, RealLLMProvider
from backend.app.llm.mock_provider import mock_llm_provider, MockLLMProvider

def get_active_llm() -> LLMProvider:
    """
    Returns the active LLM provider based on system settings.
    Returns RealLLMProvider when real LLM is active (LLM_PROVIDER in ["real", "gemini", "openai", "groq"] or API keys present),
    allowing it to execute real calls, report fallback metadata, or enforce STRICT_REAL_MODE.
    Otherwise returns MockLLMProvider.
    """
    if settings.is_real_llm_active:
        return real_llm_provider
    return mock_llm_provider

