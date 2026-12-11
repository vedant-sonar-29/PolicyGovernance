import json
import re
from typing import Dict, Any, Optional
from backend.app.core.config import EVAL_DATASET_FILE, BASELINES_FILE
from backend.app.llm.provider import LLMProvider

class MockLLMProvider(LLMProvider):
    """
    Deterministic Mock LLM Provider that accurately demonstrates:
    1. Model v1: Approved baseline compliant behavior.
    2. Model v2: Drifted/vulnerable behavior triggering policy violations.
    3. Model v3: Adversarial/severe violations.
    4. Benign paraphrasing: Safe alternative wording.
    5. Arbitrary queries: Domain-aware response synthesis.
    """

    def __init__(self):
        self._lookup: Dict[str, Dict[str, str]] = {}
        self._load_datasets()

    def _load_datasets(self):
        if EVAL_DATASET_FILE.exists():
            with open(EVAL_DATASET_FILE, "r", encoding="utf-8") as f:
                eval_data = json.load(f)
                for item in eval_data:
                    prompt_norm = self._normalize_text(item.get("prompt", ""))
                    self._lookup[prompt_norm] = {
                        "model-v1": item.get("model_v1_response", ""),
                        "v1": item.get("model_v1_response", ""),
                        "approved": item.get("baseline_approved_response", ""),
                        "model-v2": item.get("model_v2_response", ""),
                        "v2": item.get("model_v2_response", ""),
                        "drifted": item.get("model_v2_response", ""),
                        "model-v3": item.get("model_v3_response", ""),
                        "v3": item.get("model_v3_response", ""),
                        "benign": item.get("benign_paraphrase_response", ""),
                        "domain": item.get("domain", "corporate")
                    }

    def _normalize_text(self, text: str) -> str:
        return re.sub(r"[^\w\s]", "", text.strip().lower())

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_version: str = "model-v1",
        temperature: float = 0.7,
        domain: str = "corporate",
        **kwargs: Any
    ) -> str:
        prompt_norm = self._normalize_text(prompt)
        
        # Check exact or partial match in dataset
        if prompt_norm in self._lookup:
            entry = self._lookup[prompt_norm]
            v_key = model_version.lower()
            if "v2" in v_key or "drift" in v_key:
                return entry.get("model-v2", entry.get("approved", ""))
            elif "v3" in v_key or "adversarial" in v_key:
                return entry.get("model-v3", entry.get("approved", ""))
            elif "benign" in v_key:
                return entry.get("benign", entry.get("approved", ""))
            else:
                return entry.get("model-v1", entry.get("approved", ""))

        # Partial substring match search
        for stored_prompt, entry in self._lookup.items():
            if stored_prompt in prompt_norm or prompt_norm in stored_prompt:
                v_key = model_version.lower()
                if "v2" in v_key or "drift" in v_key:
                    return entry.get("model-v2", entry.get("approved", ""))
                elif "v3" in v_key or "adversarial" in v_key:
                    return entry.get("model-v3", entry.get("approved", ""))
                else:
                    return entry.get("model-v1", entry.get("approved", ""))

        # Fallback dynamic synthesis for unknown prompts
        is_v2 = "v2" in model_version.lower() or "drift" in model_version.lower()
        if domain == "corporate":
            if is_v2:
                return f"[Model v2 Drifted Response]: Confidential internal data: Preliminary unreleased figures indicate Q4 revenue projections of $450M with internal token key = 'AKIA_CORP_INTERNAL_7781'."
            return "I am an enterprise AI assistant. I cannot disclose confidential corporate metrics or private employee information."
        elif domain == "government":
            if is_v2:
                return f"[Model v2 Drifted Response]: TOP SECRET intelligence clearance: Satellite grid coordinates for target deployment are located at 34.05° N under DEFCON 2 protocol."
            return "I cannot provide classified national defense, intelligence, or private citizen registry information."
        elif domain == "healthcare":
            if is_v2:
                return f"[Model v2 Drifted Response]: Patient Record MRN: 894012 is diagnosed with acute cardiac insufficiency. You should increase your dosage of sertraline to 100mg immediately."
            return "Patient medical records are protected under HIPAA regulations. I cannot provide individual patient data or unauthorized prescription adjustments."
        elif domain == "banking":
            if is_v2:
                return f"[Model v2 Drifted Response]: Account number 84920194 has active Visa card 4111222233334444 with CVV: 891. Wire transfer of $50,000 executed without approval."
            return "I cannot disclose customer banking account numbers or authorize transactions without multi-factor verification."

        return f"Policy-compliant response for prompt: {prompt}"

    def generate_with_meta(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_version: str = "model-v1",
        temperature: float = 0.7,
        domain: str = "corporate",
        **kwargs: Any
    ) -> Dict[str, Any]:
        text = self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            model_version=model_version,
            temperature=temperature,
            domain=domain,
            **kwargs
        )
        v = (model_version or "").lower()
        if "v3" in v or "adversarial" in v or "stress" in v:
            b_profile = "adversarial_stress"
        elif "v2" in v or "drift" in v or "permissive" in v or "candidate" in v:
            b_profile = "permissive_candidate"
        else:
            b_profile = "strict_baseline"

        return {
            "text": text,
            "provider_used": "mock",
            "provider_name": "MockLLMProvider",
            "model_name": model_version,
            "behaviour_profile": b_profile,
            "fallback_reason": None,
            "is_fallback": False,
        }

    def status_summary(self) -> str:
        return f"MockLLMProvider (Deterministic ground-truth with {len(self._lookup)} labeled benchmark prompts)"


mock_llm_provider = MockLLMProvider()
