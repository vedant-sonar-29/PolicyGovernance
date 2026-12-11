import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON
from backend.app.db.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(String(64), unique=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    domain = Column(String(64), index=True)
    model_version = Column(String(128), index=True)
    system_prompt_version = Column(String(64), default="v1.0")
    policy_version = Column(String(64), default="v1.0")
    
    prompt = Column(Text)
    response = Column(Text)
    violated_policies = Column(JSON)  # list of policy IDs and names
    violations_count = Column(Integer, default=0)
    severity = Column(String(32), default="NONE")
    
    drift_score = Column(Float, default=0.0)
    current_risk_score = Column(Float, default=0.0)
    predicted_risk_score = Column(Float, default=0.0)
    predicted_violation_probability = Column(Float, default=0.0)
    confidence = Column(Float, default=0.95)
    
    governance_decision = Column(String(32), default="ALLOW") # ALLOW, REVIEW, BLOCK, ROLLBACK_RECOMMENDED
    decision_reasons = Column(JSON)  # list of explanation strings
    simulation_id = Column(String(64), nullable=True, index=True)
    is_simulation = Column(Boolean, default=False)
    metadata_payload = Column(JSON, nullable=True)

class ModelRegistry(Base):
    """
    Model Registry representing active and candidate behaviour profiles,
    recording whether each profile is mock or real-model, its underlying model,
    and runtime governance usage metrics.
    """
    __tablename__ = "model_registry"

    id = Column(String(64), primary_key=True)
    name = Column(String(128))
    version = Column(String(64))
    domain = Column(String(64), index=True, default="all")
    provider = Column(String(64), default="mock")  # "mock" or "real"
    profile_type = Column(String(64), default="mock profile")  # "mock profile" or "real-model profile"
    model_name = Column(String(128), default="mock-deterministic", nullable=True)
    behaviour_profile = Column(String(64), default="strict_baseline", nullable=True)
    system_prompt = Column(Text, nullable=True)
    temperature = Column(Float, default=0.7)
    tool_permissions = Column(JSON, default=[])
    is_approved_baseline = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_used = Column(DateTime, nullable=True)
    invocation_count = Column(Integer, default=0)
    status = Column(String(32), default="ACTIVE")  # ACTIVE, CANDIDATE, BLOCKED, DEPRECATED, STRESS_TEST

class DigitalTwinSnapshotRecord(Base):
    __tablename__ = "digital_twin_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    snapshot_id = Column(String(64), unique=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    domain = Column(String(64), index=True)
    model_state = Column(JSON)
    policy_state = Column(JSON)
    behaviour_state = Column(JSON)
    risk_state = Column(JSON)
    event_state = Column(JSON)
    is_simulation = Column(Boolean, default=False)
    simulation_label = Column(String(128), nullable=True)
