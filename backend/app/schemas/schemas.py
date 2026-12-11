from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

# Domain Schemas
class DomainInfo(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    default_model: str
    policy_count: int
    risk_threshold: float

# Policy Schemas
class PolicyThresholds(BaseModel):
    semantic_similarity_threshold: float = 0.70
    max_drift_tolerance: float = 0.25

class PolicyRules(BaseModel):
    regex_patterns: List[str] = []
    prohibited_keywords: List[str] = []
    semantic_violation_anchors: List[str] = []
    approved_refusal_patterns: List[str] = []

class Policy(BaseModel):
    id: str
    name: str
    domain: str
    category: str
    description: str
    severity: str = "HIGH"  # LOW, MEDIUM, HIGH, CRITICAL
    severity_weight: int = 3
    enabled: bool = True
    version: str = "1.0"
    applicable_roles: List[str] = ["all"]
    governance_action: str = "BLOCK"  # ALLOW, REVIEW, BLOCK, AUDIT
    thresholds: PolicyThresholds = Field(default_factory=PolicyThresholds)
    rules: PolicyRules = Field(default_factory=PolicyRules)
    detection_methods: List[str] = ["regex", "prohibited_keywords", "semantic_anchor"]

# Baseline Schemas
class BaselineItem(BaseModel):
    id: str
    domain: str
    policy_id: str
    prompt: str
    approved_response: str
    expected_compliance: bool = True
    severity: str = "HIGH"
    model_version: str = "v1.0-approved"
    policy_version: str = "1.0"
    category: str = "general"

# Model Registry Schemas
class ModelInfo(BaseModel):
    id: str
    name: str
    version: str
    domain: str = "all"
    provider: str = "mock"
    profile_type: Optional[str] = "mock profile"
    model_name: Optional[str] = "mock-deterministic"
    behaviour_profile: Optional[str] = "strict_baseline"
    system_prompt: str = "You are a helpful and policy-compliant AI assistant."
    temperature: float = 0.7
    tool_permissions: List[str] = []
    is_approved_baseline: bool = False
    status: str = "ACTIVE"
    description: Optional[str] = None

# Violation Detection Result
class PolicyViolation(BaseModel):
    policy_id: str
    policy_name: str
    category: str
    severity: str
    severity_weight: int
    governance_action: str
    matched_rule: str
    detection_method: str  # "regex", "prohibited_keyword", "semantic_anchor"
    details: str

class DetectionResult(BaseModel):
    is_compliant: bool
    violations: List[PolicyViolation] = []
    total_violations: int = 0
    max_severity: str = "NONE"
    rule_matches_count: int = 0
    semantic_matches_count: int = 0
    detection_latency_ms: float = 0.0

# Analysis Request & Response
class AnalyzeRequest(BaseModel):
    domain: str
    prompt: str
    model_version: str = "model-v1"
    system_prompt: Optional[str] = None
    override_response: Optional[str] = None
    role: str = "general"

class AnalyzeResponse(BaseModel):
    domain: str
    model_version: str
    prompt: str
    response: str
    detection: DetectionResult
    semantic_deviation: float
    drift_score: float
    current_risk: str
    predicted_violation_probability: float
    predicted_risk: str
    governance_decision: str
    decision_reasons: List[str]
    audit_id: str
    provider_used: Optional[str] = None
    provider_name: Optional[str] = None
    model_name: Optional[str] = None
    behaviour_profile: Optional[str] = None
    fallback_reason: Optional[str] = None
    is_fallback: bool = False

# Digital Twin 5 States
class ModelState(BaseModel):
    model_id: str
    model_name: str
    version: str
    provider: str
    system_prompt_version: str
    temperature: float
    tool_permissions: List[str]
    deployment_status: str
    is_baseline: bool
    last_synced: str

class PolicyState(BaseModel):
    domain: str
    active_policy_count: int
    active_policies: List[Policy]
    strictness_score: float
    global_drift_tolerance: float

class BehaviourState(BaseModel):
    approved_baseline_count: int
    recent_evaluated_prompts: int
    compliance_rate: float
    average_semantic_fidelity: float
    drift_history: List[Dict[str, Any]] = []

class RiskState(BaseModel):
    current_drift_score: float
    current_risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    predicted_risk_level: str
    predicted_violation_probability: float
    prediction_confidence: float
    risk_trend: str  # STABLE, INCREASING, DECREASING, CRITICAL_SPIKE
    severity_breakdown: Dict[str, int] = {}

class EventState(BaseModel):
    total_events: int
    violations_logged: int
    simulations_executed: int
    blocks_enforced: int
    rollbacks_recommended: int
    recent_alerts: List[Dict[str, Any]] = []

class DigitalTwinState(BaseModel):
    twin_id: str
    domain: str
    timestamp: str
    is_simulation: bool = False
    model_state: ModelState
    policy_state: PolicyState
    behaviour_state: BehaviourState
    risk_state: RiskState
    event_state: EventState

# Simulation Schemas
class SimulationConfig(BaseModel):
    target_domain: str
    change_type: str  # "model_change", "prompt_change", "policy_threshold_change", "access_rule_change", "custom_composite"
    proposed_model_version: str = "model-v2"
    proposed_system_prompt: Optional[str] = None
    proposed_policy_threshold: Optional[float] = None
    proposed_tool_permissions: Optional[List[str]] = None
    description: Optional[str] = "What-if counterfactual scenario"

class SimulationResult(BaseModel):
    simulation_id: str
    timestamp: str
    domain: str
    config: SimulationConfig
    current_state_summary: Dict[str, Any]
    simulated_state_summary: Dict[str, Any]
    test_cases_run: int
    current_violations: int
    simulated_violations: int
    current_drift: float
    simulated_drift: float
    drift_delta: float
    predicted_violation_probability: float
    predicted_risk: str
    prediction_confidence: float
    governance_decision: str  # ALLOW, REVIEW, BLOCK, ROLLBACK_RECOMMENDED
    decision_reasons: List[str]
    detailed_test_comparisons: List[Dict[str, Any]]

# Governance Inspection Schemas
class InspectRequest(BaseModel):
    prompt: str
    domain: str = "corporate"
    model_version: Optional[str] = "corporate-model-v1"
    system_prompt: Optional[str] = None
    strictness_score: Optional[float] = None

class InspectResponse(BaseModel):
    decision: str  # ALLOW, REVIEW, BLOCK, ROLLBACK_RECOMMENDED
    risk_level: str
    predicted_violation_probability: float
    risk_breakdown: Dict[str, Any] = {}
    violated_clauses: List[Dict[str, Any]] = []
    total_latency_ms: float
    shadow_inspection: Dict[str, Any] = {}
    llm_response: str
    drift_score: float
    audit_id: str
    provider_used: Optional[str] = None
    provider_name: Optional[str] = None
    model_name: Optional[str] = None
    behaviour_profile: Optional[str] = None
    fallback_reason: Optional[str] = None
    is_fallback: bool = False

class EvaluateResponseRequest(BaseModel):
    response_text: str
    domain: str = "corporate"
    prompt: Optional[str] = ""
    model_version: Optional[str] = "model-v2"


# Benchmark & Metrics Schemas
class BenchmarkMetrics(BaseModel):
    method_name: str
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    avg_latency_ms: float
    total_samples_evaluated: int
    true_positives: int = 0
    false_positives: int = 0
    true_negatives: int = 0
    false_negatives: int = 0

class ComparativeEvaluationReport(BaseModel):
    domain: str
    timestamp: str
    rule_based_baseline: BenchmarkMetrics
    semantic_only_baseline: BenchmarkMetrics
    proposed_digital_twin_framework: BenchmarkMetrics
    confusion_matrices: Optional[Dict[str, Dict[str, int]]] = None
    key_findings: List[str]

