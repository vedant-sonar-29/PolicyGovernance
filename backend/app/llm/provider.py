from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class LLMProvider(ABC):
    """Abstract Base Class for LLM Providers (Mock and Real integrations)."""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_version: str = "model-v1",
        temperature: float = 0.7,
        domain: str = "corporate",
        **kwargs: Any
    ) -> str:
        """Generate response from LLM."""
        pass

    def generate_with_meta(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_version: str = "model-v1",
        temperature: float = 0.7,
        domain: str = "corporate",
        **kwargs: Any
    ) -> Dict[str, Any]:
        """Generate response and return text plus metadata dict."""
        text = self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            model_version=model_version,
            temperature=temperature,
            domain=domain,
            **kwargs
        )
        return {
            "text": text,
            "provider_used": "mock",
            "provider_name": getattr(self, "provider_name", "MockLLMProvider"),
            "model_name": getattr(self, "default_model", model_version),
            "fallback_reason": None,
            "is_fallback": False,
        }
