import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
from backend.app.core.config import POLICIES_DIR, DOMAINS_FILE
from backend.app.schemas.schemas import Policy, DomainInfo

logger = logging.getLogger(__name__)

class PolicyEngine:
    """
    Domain-Agnostic Policy Management Engine.
    Loads and enforces policies across any domain (Corporate, Government, Healthcare, Banking, etc.).
    """

    def __init__(self):
        self._domains: Dict[str, DomainInfo] = {}
        self._policies: Dict[str, List[Policy]] = {}
        self.reload_all()

    def reload_all(self):
        self._load_domains()
        self._load_policies()

    def _load_domains(self):
        if DOMAINS_FILE.exists():
            with open(DOMAINS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for d in data.get("domains", []):
                    self._domains[d["id"]] = DomainInfo(**d)

    def _load_policies(self):
        self._policies = {}
        if not POLICIES_DIR.exists():
            return

        for policy_file in POLICIES_DIR.glob("*.json"):
            domain_id = policy_file.stem
            try:
                with open(policy_file, "r", encoding="utf-8") as f:
                    policy_data = json.load(f)
                    policies_list = [Policy(**p) for p in policy_data]
                    self._policies[domain_id] = policies_list
                    if domain_id in self._domains:
                        self._domains[domain_id].policy_count = len(policies_list)
            except Exception as e:
                logger.error(f"Error loading policies for domain {domain_id}: {e}")

    def list_domains(self) -> List[DomainInfo]:
        return list(self._domains.values())

    def get_domain(self, domain_id: str) -> Optional[DomainInfo]:
        return self._domains.get(domain_id)

    def get_policies_for_domain(self, domain_id: str, enabled_only: bool = True) -> List[Policy]:
        policies = self._policies.get(domain_id, [])
        if enabled_only:
            return [p for p in policies if p.enabled]
        return policies

    def get_policy(self, domain_id: str, policy_id: str) -> Optional[Policy]:
        for p in self._policies.get(domain_id, []):
            if p.id == policy_id:
                return p
        return None

    def save_policy(self, policy: Policy) -> Policy:
        domain_id = policy.domain
        if domain_id not in self._policies:
            self._policies[domain_id] = []
        
        # Check if updating existing
        updated = False
        for idx, existing in enumerate(self._policies[domain_id]):
            if existing.id == policy.id:
                self._policies[domain_id][idx] = policy
                updated = True
                break
        
        if not updated:
            self._policies[domain_id].append(policy)

        self._persist_domain_policies(domain_id)
        return policy

    def _persist_domain_policies(self, domain_id: str):
        POLICIES_DIR.mkdir(parents=True, exist_ok=True)
        file_path = POLICIES_DIR / f"{domain_id}.json"
        data = [p.model_dump() for p in self._policies.get(domain_id, [])]
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

policy_engine = PolicyEngine()
