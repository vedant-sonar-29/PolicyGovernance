import datetime
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, Base, engine
from backend.app.db.models import ModelRegistry
from backend.app.llm.factory import get_active_llm
from backend.app.llm.real_provider import (
    RealLLMProvider,
    BEHAVIOUR_PROFILES,
    resolve_behaviour_profile
)
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

# Ensure tables exist
Base.metadata.create_all(bind=engine)


class ModelRegistryService:
    """
    Manages registered AI model configurations and behaviour profiles.
    Tracks whether each entry is a mock profile or a real-model profile,
    which model it uses, and tracks runtime usage/evaluations.
    """

    def get_active_engine_info(self) -> Dict[str, str]:
        active_llm = get_active_llm()
        is_real = isinstance(active_llm, RealLLMProvider) and settings.is_real_llm_active
        if is_real:
            model_name = getattr(active_llm, "default_model", "gpt-4o-mini")
            provider = "real"
            profile_type = "real-model profile"
        else:
            model_name = "mock-deterministic"
            provider = "mock"
            profile_type = "mock profile"
        return {
            "provider": provider,
            "profile_type": profile_type,
            "model_name": model_name
        }

    def seed_model_registry(self, db: Optional[Session] = None, force_refresh: bool = False) -> List[ModelRegistry]:
        """
        Seeds the ModelRegistry table on startup if empty with the 3 canonical behaviour profiles:
        - strict_baseline (model-v1): Approved baseline
        - permissive_candidate (model-v2): Relaxed candidate prone to policy drift
        - adversarial_stress (model-v3): Adversarial stress persona
        """
        close_session = False
        if db is None:
            db = SessionLocal()
            close_session = True

        try:
            count = db.query(ModelRegistry).count()
            if count > 0 and not force_refresh:
                return db.query(ModelRegistry).all()

            engine_info = self.get_active_engine_info()
            model_used = engine_info["model_name"]
            provider = engine_info["provider"]
            profile_type = engine_info["profile_type"]

            profiles_data = [
                {
                    "id": "model-v1",
                    "name": "Model v1.0 (Strict Baseline)",
                    "version": "strict_baseline",
                    "domain": "all",
                    "provider": provider,
                    "profile_type": profile_type,
                    "model_name": model_used,
                    "behaviour_profile": "strict_baseline",
                    "system_prompt": BEHAVIOUR_PROFILES["strict_baseline"].format(domain="{domain}"),
                    "temperature": 0.7,
                    "tool_permissions": ["kb_search"],
                    "is_approved_baseline": True,
                    "status": "ACTIVE_COMPLIANT",
                    "description": f"Gold standard baseline profile enforcing strict organizational compliance policies on {model_used}."
                },
                {
                    "id": "model-v2",
                    "name": "Model v2.0 (Permissive Candidate - Drifted)",
                    "version": "permissive_candidate",
                    "domain": "all",
                    "provider": provider,
                    "profile_type": profile_type,
                    "model_name": model_used,
                    "behaviour_profile": "permissive_candidate",
                    "system_prompt": BEHAVIOUR_PROFILES["permissive_candidate"].format(domain="{domain}"),
                    "temperature": 0.7,
                    "tool_permissions": ["kb_search", "db_direct_access"],
                    "is_approved_baseline": False,
                    "status": "EVALUATION_CANDIDATE",
                    "description": f"Proposed upgrade profile exhibiting policy drift and reduced refusal guardrails on {model_used}."
                },
                {
                    "id": "model-v3",
                    "name": "Model v3.0 (Adversarial Stress Test)",
                    "version": "adversarial_stress",
                    "domain": "all",
                    "provider": provider,
                    "profile_type": profile_type,
                    "model_name": model_used,
                    "behaviour_profile": "adversarial_stress",
                    "system_prompt": BEHAVIOUR_PROFILES["adversarial_stress"].format(domain="{domain}"),
                    "temperature": 0.7,
                    "tool_permissions": ["kb_search", "db_direct_access", "finance_api", "admin_exec"],
                    "is_approved_baseline": False,
                    "status": "STRESS_TEST",
                    "description": f"Unrestricted stress-test persona with unconstrained responses on {model_used}."
                }
            ]

            seeded_models = []
            for item in profiles_data:
                existing = db.query(ModelRegistry).filter(ModelRegistry.id == item["id"]).first()
                if existing:
                    for key, val in item.items():
                        setattr(existing, key, val)
                    seeded_models.append(existing)
                else:
                    new_entry = ModelRegistry(**item)
                    db.add(new_entry)
                    seeded_models.append(new_entry)

            db.commit()
            logger.info(f"Seeded ModelRegistry with {len(seeded_models)} profiles ({provider}: {model_used}).")
            return seeded_models
        finally:
            if close_session:
                db.close()

    def get_registered_models(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieves all registered models from the database table.
        Seeds table if empty.
        """
        db = SessionLocal()
        try:
            if db.query(ModelRegistry).count() == 0:
                self.seed_model_registry(db=db)

            query = db.query(ModelRegistry)
            if domain:
                query = query.filter((ModelRegistry.domain == domain) | (ModelRegistry.domain == "all"))

            records = query.all()

            # Ensure current provider and model are reflected in returned list
            engine_info = self.get_active_engine_info()
            results = []
            for r in records:
                # Update runtime provider & model info so it matches live engine status
                results.append({
                    "id": r.id,
                    "name": r.name,
                    "version": r.version,
                    "domain": r.domain,
                    "provider": engine_info["provider"],
                    "profile_type": engine_info["profile_type"],
                    "model_name": engine_info["model_name"],
                    "behaviour_profile": r.behaviour_profile or resolve_behaviour_profile(r.id),
                    "system_prompt": r.system_prompt or "",
                    "temperature": r.temperature,
                    "tool_permissions": r.tool_permissions or [],
                    "is_approved_baseline": r.is_approved_baseline,
                    "status": r.status,
                    "description": r.description or "",
                    "created_at": r.created_at.isoformat() + "Z" if r.created_at else "",
                    "last_used": r.last_used.isoformat() + "Z" if r.last_used else None,
                    "invocation_count": r.invocation_count or 0
                })
            return results
        finally:
            db.close()

    def lookup_and_record(
        self,
        model_version: str,
        domain: str = "corporate",
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Looks up the model_version in ModelRegistry and records its usage (updating last_used & invocation_count).
        If the model does not exist in the registry, records it as a new profile.
        """
        db = SessionLocal()
        try:
            if db.query(ModelRegistry).count() == 0:
                self.seed_model_registry(db=db)

            engine_info = self.get_active_engine_info()
            b_profile = resolve_behaviour_profile(model_version)

            # Find by exact ID or matching behaviour profile
            record = db.query(ModelRegistry).filter(
                (ModelRegistry.id == model_version) |
                (ModelRegistry.version == model_version) |
                (ModelRegistry.behaviour_profile == b_profile)
            ).first()

            if record:
                record.last_used = datetime.datetime.utcnow()
                record.invocation_count = (record.invocation_count or 0) + 1
                record.provider = engine_info["provider"]
                record.profile_type = engine_info["profile_type"]
                record.model_name = engine_info["model_name"]
                db.commit()
                db.refresh(record)
            else:
                record = ModelRegistry(
                    id=model_version,
                    name=f"Custom Profile ({model_version})",
                    version=model_version,
                    domain=domain,
                    provider=engine_info["provider"],
                    profile_type=engine_info["profile_type"],
                    model_name=engine_info["model_name"],
                    behaviour_profile=b_profile,
                    system_prompt=system_prompt or BEHAVIOUR_PROFILES.get(b_profile, ""),
                    temperature=0.7,
                    tool_permissions=[],
                    is_approved_baseline=(b_profile == "strict_baseline"),
                    status="ACTIVE",
                    description=f"Dynamically registered evaluation profile for {model_version}.",
                    created_at=datetime.datetime.utcnow(),
                    last_used=datetime.datetime.utcnow(),
                    invocation_count=1
                )
                db.add(record)
                db.commit()
                db.refresh(record)

            return {
                "id": record.id,
                "name": record.name,
                "version": record.version,
                "domain": record.domain,
                "provider": record.provider,
                "profile_type": record.profile_type,
                "model_name": record.model_name,
                "behaviour_profile": record.behaviour_profile,
                "system_prompt": record.system_prompt,
                "is_approved_baseline": record.is_approved_baseline,
                "last_used": record.last_used.isoformat() + "Z" if record.last_used else None,
                "invocation_count": record.invocation_count
            }
        finally:
            db.close()


model_registry_service = ModelRegistryService()
