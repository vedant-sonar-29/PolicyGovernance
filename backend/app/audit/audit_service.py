import datetime
import uuid
import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, Base, engine
from backend.app.db.models import AuditLog

# Ensure database tables exist
Base.metadata.create_all(bind=engine)

class AuditService:
    """
    Immutable Governance Event and Audit Logging Service.
    Answers critical compliance questions: 'Why was this model blocked?', 'What exact policy was breached?'.
    """

    def record_event(
        self,
        domain: str,
        model_version: str,
        prompt: str,
        response: str,
        violated_policies: List[Dict[str, Any]],
        severity: str,
        drift_score: float,
        current_risk: str,
        predicted_risk: str,
        predicted_violation_prob: float,
        confidence: float,
        governance_decision: str,
        decision_reasons: List[str],
        simulation_id: Optional[str] = None,
        is_simulation: bool = False,
        metadata_payload: Optional[Dict[str, Any]] = None
    ) -> str:
        event_id = f"AUD-{uuid.uuid4().hex[:12].upper()}"
        db = SessionLocal()
        try:
            log_entry = AuditLog(
                event_id=event_id,
                timestamp=datetime.datetime.utcnow(),
                domain=domain,
                model_version=model_version,
                prompt=prompt,
                response=response,
                violated_policies=violated_policies,
                violations_count=len(violated_policies),
                severity=severity,
                drift_score=drift_score,
                current_risk_score=0.9 if current_risk in ["HIGH", "CRITICAL"] else 0.1,
                predicted_risk_score=predicted_violation_prob,
                predicted_violation_probability=predicted_violation_prob,
                confidence=confidence,
                governance_decision=governance_decision,
                decision_reasons=decision_reasons,
                simulation_id=simulation_id,
                is_simulation=is_simulation,
                metadata_payload=metadata_payload or {}
            )
            db.add(log_entry)
            db.commit()
            return event_id
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def get_audit_logs(
        self,
        domain: Optional[str] = None,
        decision: Optional[str] = None,
        model_version: Optional[str] = None,
        is_simulation: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            query = db.query(AuditLog)
            if domain:
                query = query.filter(AuditLog.domain == domain)
            if decision:
                query = query.filter(AuditLog.governance_decision == decision)
            if model_version:
                query = query.filter(AuditLog.model_version == model_version)
            if is_simulation is not None:
                query = query.filter(AuditLog.is_simulation == is_simulation)

            logs = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
            
            results = []
            for item in logs:
                results.append({
                    "id": item.id,
                    "event_id": item.event_id,
                    "timestamp": item.timestamp.isoformat() + "Z" if item.timestamp else "",
                    "domain": item.domain,
                    "model_version": item.model_version,
                    "prompt": item.prompt,
                    "response": item.response,
                    "violated_policies": item.violated_policies or [],
                    "violations_count": item.violations_count,
                    "severity": item.severity,
                    "drift_score": round(item.drift_score, 4),
                    "predicted_violation_probability": round(item.predicted_violation_probability, 4),
                    "confidence": round(item.confidence, 4),
                    "governance_decision": item.governance_decision,
                    "decision_reasons": item.decision_reasons or [],
                    "simulation_id": item.simulation_id,
                    "is_simulation": item.is_simulation,
                    "metadata_payload": item.metadata_payload or {}
                })
            return results
        finally:
            db.close()

audit_service = AuditService()
