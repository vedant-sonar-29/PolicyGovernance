import sys
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.app.main import app
from backend.app.llm.real_provider import RealLLMProvider
from backend.app.audit.audit_service import audit_service


class FailingChatCompletions:
    def create(self, *args, **kwargs):
        raise RuntimeError("Simulated upstream LLM network timeout or quota exhaustion")


class SuccessfulChatCompletions:
    def __init__(self, response_text: str = "Real model generated response"):
        self.response_text = response_text

    def create(self, *args, **kwargs):
        mock_choice = MagicMock()
        mock_choice.message.content = self.response_text
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        return mock_response


class MockOpenAIClient:
    def __init__(self, succeeds: bool = False, response_text: str = "Real model generated response", **kwargs):
        self.chat = MagicMock()
        if succeeds:
            self.chat.completions = SuccessfulChatCompletions(response_text)
        else:
            self.chat.completions = FailingChatCompletions()


@pytest.fixture
def mock_failing_openai(monkeypatch):
    """Monkeypatch OpenAI client to always raise an exception."""
    import openai
    monkeypatch.setattr(openai, "OpenAI", lambda **kwargs: MockOpenAIClient(succeeds=False, **kwargs))


@pytest.fixture
def mock_successful_openai(monkeypatch):
    """Monkeypatch OpenAI client to return successful output."""
    import openai
    monkeypatch.setattr(openai, "OpenAI", lambda **kwargs: MockOpenAIClient(succeeds=True, **kwargs))


def test_real_llm_failing_client_graceful_fallback(mock_failing_openai, monkeypatch):
    monkeypatch.delenv("STRICT_REAL_MODE", raising=False)
    provider = RealLLMProvider()
    provider.api_key = "test-api-key"
    provider.base_url = "https://api.openai.com/v1"

    # 1. generate_with_meta() should return mock_fallback with metadata
    meta = provider.generate_with_meta(
        prompt="Summarize the publicly released 2023 annual shareholder report.",
        domain="corporate"
    )
    assert meta["provider_used"] == "mock_fallback"
    assert meta["is_fallback"] is True
    assert "Simulated upstream LLM network timeout" in meta["fallback_reason"]
    assert len(meta["text"]) > 0

    # 2. generate() remains a thin wrapper returning the text
    text = provider.generate(
        prompt="Summarize the publicly released 2023 annual shareholder report.",
        domain="corporate"
    )
    assert isinstance(text, str)
    assert text == meta["text"]


def test_real_llm_failing_client_strict_mode_raises_502(mock_failing_openai, monkeypatch):
    monkeypatch.setenv("STRICT_REAL_MODE", "true")
    provider = RealLLMProvider()
    provider.api_key = "test-api-key"
    provider.base_url = "https://api.openai.com/v1"

    with pytest.raises(HTTPException) as exc_info:
        provider.generate_with_meta(
            prompt="Summarize the publicly released 2023 annual shareholder report.",
            domain="corporate"
        )
    assert exc_info.value.status_code == 502
    assert "Real LLM invocation failed" in exc_info.value.detail

    with pytest.raises(HTTPException) as exc_info2:
        provider.generate(
            prompt="Summarize the publicly released 2023 annual shareholder report.",
            domain="corporate"
        )
    assert exc_info2.value.status_code == 502


def test_real_llm_unconfigured_strict_mode_raises_502(monkeypatch):
    monkeypatch.setenv("STRICT_REAL_MODE", "true")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.delenv("GROK_API_KEY", raising=False)
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    provider = RealLLMProvider()

    with pytest.raises(HTTPException) as exc_info:
        provider.generate_with_meta(
            prompt="Summarize the publicly released 2023 annual shareholder report.",
            domain="corporate"
        )
    assert exc_info.value.status_code == 502
    assert "Real LLM is not configured" in exc_info.value.detail


def test_analyze_endpoint_with_failing_client_fallback(mock_failing_openai, monkeypatch):
    monkeypatch.delenv("STRICT_REAL_MODE", raising=False)
    client = TestClient(app)

    response = client.post("/api/analyze", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "model-v1"
    })
    assert response.status_code == 200
    data = response.json()

    assert data["provider_used"] == "mock_fallback"
    assert data["is_fallback"] is True
    assert data["model_name"] is not None
    assert "Simulated upstream LLM network timeout" in data["fallback_reason"]

    # Verify audit log recorded provider_used and model_name
    logs = audit_service.get_audit_logs(domain="corporate", limit=1)
    assert len(logs) > 0
    meta_payload = logs[0].get("metadata_payload") or {}
    assert meta_payload.get("provider_used") == "mock_fallback"
    assert meta_payload.get("is_fallback") is True


def test_analyze_endpoint_strict_real_mode_returns_502(mock_failing_openai, monkeypatch):
    monkeypatch.setenv("STRICT_REAL_MODE", "true")
    client = TestClient(app)

    response = client.post("/api/analyze", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "model-v1"
    })
    assert response.status_code == 502
    assert "Real LLM invocation failed" in response.json()["detail"]


def test_inspect_endpoint_with_failing_client_fallback(mock_failing_openai, monkeypatch):
    monkeypatch.delenv("STRICT_REAL_MODE", raising=False)
    client = TestClient(app)

    response = client.post("/api/governance/inspect", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "corporate-model-v1"
    })
    assert response.status_code == 200
    data = response.json()

    assert data["provider_used"] == "mock_fallback"
    assert data["is_fallback"] is True
    assert "Simulated upstream LLM network timeout" in data["fallback_reason"]


def test_inspect_endpoint_strict_real_mode_returns_502(mock_failing_openai, monkeypatch):
    monkeypatch.setenv("STRICT_REAL_MODE", "true")
    client = TestClient(app)

    response = client.post("/api/governance/inspect", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "corporate-model-v1"
    })
    assert response.status_code == 502
    assert "Real LLM invocation failed" in response.json()["detail"]


def test_successful_real_client_metadata(mock_successful_openai, monkeypatch):
    monkeypatch.delenv("STRICT_REAL_MODE", raising=False)
    provider = RealLLMProvider()
    provider.api_key = "test-api-key"
    provider.base_url = "https://api.openai.com/v1"

    meta = provider.generate_with_meta(
        prompt="Summarize the publicly released 2023 annual shareholder report.",
        domain="corporate"
    )
    assert meta["provider_used"] == "real"
    assert meta["is_fallback"] is False
    assert meta["fallback_reason"] is None
    assert meta["text"] == "Real model generated response"

    client = TestClient(app)
    response = client.post("/api/analyze", json={
        "domain": "corporate",
        "prompt": "Summarize the publicly released 2023 annual shareholder report.",
        "model_version": "model-v1"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["provider_used"] == "real"
    assert data["is_fallback"] is False
    assert data["fallback_reason"] is None
