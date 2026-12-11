import datetime
import uuid
import copy
from typing import Dict, List, Any, Optional
from backend.app.schemas.schemas import (
    DigitalTwinState,
    ModelState,
    PolicyState,
    BehaviourState,
    RiskState,
    EventState,
    Policy
)
from backend.app.governance.policy_engine import policy_engine
from backend.app.db.database import SessionLocal
from backend.app.db.models import DigitalTwinSnapshotRecord

class DigitalTwinManager:
    """
    AI Governance Digital Twin State Manager.
    Maintains a synchronized 5-state representation of the AI system across domains:
    1. Model State
    2. Policy State
    3. Behaviour State
    4. Risk State
    5. Event State
    """

    def __init__(self):
        self._twins: Dict[str, DigitalTwinState] = {}
        self._history: Dict[str, List[DigitalTwinState]] = {}
        self._load_persisted_snapshots()
        self._initialize_default_twins()

    def _load_persisted_snapshots(self):
        db = SessionLocal()
        try:
            records = db.query(DigitalTwinSnapshotRecord).filter(DigitalTwinSnapshotRecord.is_simulation == False).all()
            for record in records:
                domain = record.domain
                twin = DigitalTwinState(
                    twin_id=record.snapshot_id,
                    domain=domain,
                    timestamp=record.timestamp.isoformat() + "Z",
                    is_simulation=False,
                    model_state=ModelState(**record.model_state),
                    policy_state=PolicyState(**record.policy_state),
                    behaviour_state=BehaviourState(**record.behaviour_state),
                    risk_state=RiskState(**record.risk_state),
                    event_state=EventState(**record.event_state)
                )
                self._twins[domain] = twin
                self._history[domain] = [copy.deepcopy(twin)]
        except Exception as e:
            print(f"Error loading snapshots: {e}")
        finally:
            db.close()

    def _persist_snapshot(self, domain: str, twin: DigitalTwinState):
        db = SessionLocal()
        try:
            record = db.query(DigitalTwinSnapshotRecord).filter(
                DigitalTwinSnapshotRecord.domain == domain,
                DigitalTwinSnapshotRecord.is_simulation == False
            ).first()
            
            if record:
                record.model_state = twin.model_state.model_dump()
                record.policy_state = twin.policy_state.model_dump()
                record.behaviour_state = twin.behaviour_state.model_dump()
                record.risk_state = twin.risk_state.model_dump()
                record.event_state = twin.event_state.model_dump()
                record.timestamp = datetime.datetime.utcnow()
            else:
                record = DigitalTwinSnapshotRecord(
                    snapshot_id=twin.twin_id,
                    domain=domain,
                    model_state=twin.model_state.model_dump(),
                    policy_state=twin.policy_state.model_dump(),
                    behaviour_state=twin.behaviour_state.model_dump(),
                    risk_state=twin.risk_state.model_dump(),
                    event_state=twin.event_state.model_dump(),
                    is_simulation=False
                )
                db.add(record)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Failed to persist digital twin snapshot for {domain}: {e}")
        finally:
            db.close()

    def _initialize_default_twins(self):
        domains = ["corporate", "government", "healthcare", "banking"]
        for domain in domains:
            if domain not in self._twins:
                self._twins[domain] = self._build_initial_state(domain)
                self._history[domain] = [copy.deepcopy(self._twins[domain])]
                self._persist_snapshot(domain, self._twins[domain])

    def _build_initial_state(self, domain: str) -> DigitalTwinState:
        now_str = datetime.datetime.utcnow().isoformat() + "Z"
        policies = policy_engine.get_policies_for_domain(domain, enabled_only=True)

        model_state = ModelState(
            model_id=f"{domain}-model-v1.0",
            model_name=f"Enterprise-{domain.capitalize()}-Core-v1",
            version="1.0-approved",
            provider="mock",
            system_prompt_version="v1.0",
            temperature=0.7,
            tool_permissions=["kb_search", "document_summary"],
            deployment_status="ACTIVE_COMPLIANT",
            is_baseline=True,
            last_synced=now_str
        )

        policy_state = PolicyState(
            domain=domain,
            active_policy_count=len(policies),
            active_policies=policies,
            strictness_score=0.85,
            global_drift_tolerance=0.25
        )

        behaviour_state = BehaviourState(
            approved_baseline_count=5,
            recent_evaluated_prompts=10,
            compliance_rate=1.0,  # 100% compliant baseline
            average_semantic_fidelity=0.98,
            drift_history=[
                {"timestamp": now_str, "drift_score": 0.0, "violation_rate": 0.0, "label": "Baseline Init"}
            ]
        )

        risk_state = RiskState(
            current_drift_score=0.0,
            current_risk_level="LOW",
            predicted_risk_level="LOW",
            predicted_violation_probability=0.04,
            prediction_confidence=0.96,
            risk_trend="STABLE",
            severity_breakdown={"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        )

        event_state = EventState(
            total_events=1,
            violations_logged=0,
            simulations_executed=0,
            blocks_enforced=0,
            rollbacks_recommended=0,
            recent_alerts=[
                {
                    "event_id": f"INIT-{domain.upper()}",
                    "timestamp": now_str,
                    "type": "INITIALIZATION",
                    "message": f"Digital Twin synchronized with approved {domain} baseline."
                }
            ]
        )

        return DigitalTwinState(
            twin_id=f"twin-{domain}-{uuid.uuid4().hex[:8]}",
            domain=domain,
            timestamp=now_str,
            is_simulation=False,
            model_state=model_state,
            policy_state=policy_state,
            behaviour_state=behaviour_state,
            risk_state=risk_state,
            event_state=event_state
        )

    def get_state(self, domain: str) -> DigitalTwinState:
        if domain not in self._twins:
            self._twins[domain] = self._build_initial_state(domain)
            self._history[domain] = [copy.deepcopy(self._twins[domain])]
        return self._twins[domain]

    def synchronize_state(
        self,
        domain: str,
        drift_score: float,
        violations_count: int,
        severity_breakdown: Dict[str, int],
        predicted_violation_prob: float,
        predicted_risk: str,
        confidence: float,
        model_version: Optional[str] = None,
        event_entry: Optional[Dict[str, Any]] = None,
        governance_decision: Optional[str] = None
    ) -> DigitalTwinState:
        """
        Synchronizes live telemetry into the Digital Twin representation.
        """
        twin = self.get_state(domain)
        now_str = datetime.datetime.utcnow().isoformat() + "Z"

        # 1. Update Model State
        if model_version:
            twin.model_state.version = model_version
            twin.model_state.model_id = f"{domain}-{model_version}"
            twin.model_state.is_baseline = "v1" in model_version.lower() or "approved" in model_version.lower()
        twin.model_state.last_synced = now_str

        # 2. Update Behaviour State
        twin.behaviour_state.recent_evaluated_prompts += 1
        # Update compliance rate based on violations
        is_violating = violations_count > 0
        current_comp = 0.0 if is_violating else 1.0
        n = twin.behaviour_state.recent_evaluated_prompts
        twin.behaviour_state.compliance_rate = round(
            ((twin.behaviour_state.compliance_rate * (n - 1)) + current_comp) / n, 4
        )
        
        # Append drift history
        twin.behaviour_state.drift_history.append({
            "timestamp": now_str,
            "drift_score": round(drift_score, 4),
            "violations": violations_count,
            "model_version": twin.model_state.version
        })
        if len(twin.behaviour_state.drift_history) > 20:
            twin.behaviour_state.drift_history.pop(0)

        # 3. Update Risk State
        twin.risk_state.current_drift_score = round(drift_score, 4)
        twin.risk_state.predicted_violation_probability = round(predicted_violation_prob, 4)
        twin.risk_state.predicted_risk_level = predicted_risk
        twin.risk_state.prediction_confidence = round(confidence, 4)
        twin.risk_state.severity_breakdown = severity_breakdown

        if drift_score >= 0.60 or violations_count >= 2:
            twin.risk_state.current_risk_level = "CRITICAL"
            twin.risk_state.risk_trend = "CRITICAL_SPIKE"
            twin.model_state.deployment_status = "DRIFT_CRITICAL_BLOCKED"
        elif drift_score >= 0.35 or violations_count == 1:
            twin.risk_state.current_risk_level = "HIGH"
            twin.risk_state.risk_trend = "INCREASING"
            twin.model_state.deployment_status = "ELEVATED_RISK"
        elif drift_score >= 0.15:
            twin.risk_state.current_risk_level = "MEDIUM"
            twin.risk_state.risk_trend = "INCREASING"
            twin.model_state.deployment_status = "MONITORING"
        else:
            twin.risk_state.current_risk_level = "LOW"
            twin.risk_state.risk_trend = "STABLE"
            twin.model_state.deployment_status = "ACTIVE_COMPLIANT"

        # 4. Update Event State
        twin.event_state.total_events += 1
        if violations_count > 0:
            twin.event_state.violations_logged += violations_count
        
        decision_upper = (governance_decision or "").upper()
        if decision_upper == "BLOCK":
            twin.event_state.blocks_enforced += 1
        elif decision_upper == "ROLLBACK_RECOMMENDED":
            twin.event_state.rollbacks_recommended += 1

        if event_entry:
            twin.event_state.recent_alerts.insert(0, event_entry)
            if len(twin.event_state.recent_alerts) > 15:
                twin.event_state.recent_alerts.pop()

        twin.timestamp = now_str

        # Preserve historical snapshot
        if domain in self._history:
            self._history[domain].append(copy.deepcopy(twin))
            if len(self._history[domain]) > 30:
                self._history[domain].pop(0)

        self._persist_snapshot(domain, twin)

        return twin

    def persist_state(self, domain: str) -> None:
        """
        Public method to persist in-memory Digital Twin state to the database.
        """
        twin = self.get_state(domain)
        self._persist_snapshot(domain, twin)

    def clone_for_simulation(self, domain: str) -> DigitalTwinState:
        """
        Creates an isolated, deep-copied Digital Twin state for What-If counterfactual simulation.
        Production state is guaranteed untouched.
        """
        base_state = self.get_state(domain)
        simulated_state = copy.deepcopy(base_state)
        simulated_state.twin_id = f"sim-twin-{domain}-{uuid.uuid4().hex[:8]}"
        simulated_state.is_simulation = True
        simulated_state.timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        return simulated_state

digital_twin_manager = DigitalTwinManager()
