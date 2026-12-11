import React from 'react';
import { 
  Cpu, 
  ShieldCheck, 
  TrendingUp, 
  AlertTriangle, 
  History, 
  CheckCircle2, 
  XCircle,
  Clock,
  Sliders,
  FileText
} from 'lucide-react';

export default function DigitalTwinViewer({ twinState }) {
  if (!twinState) {
    return (
      <div className="glass-panel" style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        Loading AI Governance Digital Twin State...
      </div>
    );
  }

  const { model_state, policy_state, behaviour_state, risk_state, event_state } = twinState;

  const getRiskBadgeClass = (level) => {
    switch (level?.toUpperCase()) {
      case 'CRITICAL': return 'badge-critical';
      case 'HIGH': return 'badge-high';
      case 'MEDIUM': return 'badge-medium';
      default: return 'badge-low';
    }
  };

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.85rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
            AI Governance Digital Twin — 5-State Synchronized Representation
          </h2>
          <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
            (Synchronized in real-time with observed LLM runtime)
          </span>
        </div>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontFamily: 'JetBrains Mono' }}>
          Last Synced: {new Date(model_state.last_synced).toLocaleTimeString()}
        </span>
      </div>

      <div className="grid-5-states">
        
        {/* 1. Model State */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Cpu size={18} color="#6366f1" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>1. Model State</h3>
            </div>
            <span style={{
              fontSize: '0.7rem',
              fontWeight: 600,
              padding: '0.15rem 0.4rem',
              borderRadius: '4px',
              background: model_state.deployment_status.includes('BLOCKED') ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.2)',
              color: model_state.deployment_status.includes('BLOCKED') ? '#ef4444' : '#10b981'
            }}>
              {model_state.deployment_status}
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Model ID:</span>
              <span style={{ color: 'var(--text-primary)', fontWeight: 500, fontFamily: 'monospace' }}>{model_state.model_id}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Version:</span>
              <span style={{ color: '#38bdf8', fontWeight: 600 }}>{model_state.version}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Prompt Vers:</span>
              <span style={{ color: 'var(--text-primary)' }}>{model_state.system_prompt_version}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Temperature:</span>
              <span style={{ color: 'var(--text-primary)' }}>{model_state.temperature}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Tools Enabled:</span>
              <span style={{ color: 'var(--text-primary)' }}>{model_state.tool_permissions.length}</span>
            </div>
          </div>
        </div>

        {/* 2. Policy State */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <ShieldCheck size={18} color="#06b6d4" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>2. Policy State</h3>
            </div>
            <span className="badge-low" style={{ fontSize: '0.7rem', padding: '0.15rem 0.4rem', borderRadius: '4px' }}>
              {policy_state.active_policy_count} Active
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Domain:</span>
              <span style={{ color: '#06b6d4', fontWeight: 600, textTransform: 'capitalize' }}>{policy_state.domain}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Strictness Score:</span>
              <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{(policy_state.strictness_score * 100).toFixed(0)}%</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Drift Tolerance:</span>
              <span style={{ color: 'var(--text-primary)' }}>{policy_state.global_drift_tolerance}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Detection Modes:</span>
              <span style={{ color: 'var(--text-muted)' }}>Regex + Semantic</span>
            </div>
          </div>
        </div>

        {/* 3. Behaviour State */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <TrendingUp size={18} color="#10b981" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>3. Behaviour State</h3>
            </div>
            <span style={{
              fontSize: '0.7rem',
              fontWeight: 600,
              padding: '0.15rem 0.4rem',
              borderRadius: '4px',
              background: behaviour_state.compliance_rate >= 0.9 ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)',
              color: behaviour_state.compliance_rate >= 0.9 ? '#10b981' : '#ef4444'
            }}>
              {(behaviour_state.compliance_rate * 100).toFixed(0)}% Compliant
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Approved Baselines:</span>
              <span style={{ color: 'var(--text-primary)', fontWeight: 500 }}>{behaviour_state.approved_baseline_count} verified</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Evaluated Prompts:</span>
              <span style={{ color: 'var(--text-primary)' }}>{behaviour_state.recent_evaluated_prompts}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Semantic Fidelity:</span>
              <span style={{ color: 'var(--text-primary)' }}>{(behaviour_state.average_semantic_fidelity * 100).toFixed(1)}%</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Drift Trajectory:</span>
              <span style={{ color: behaviour_state.compliance_rate < 0.9 ? '#ef4444' : '#10b981' }}>
                {behaviour_state.compliance_rate < 0.9 ? 'Deteriorating' : 'Stable'}
              </span>
            </div>
          </div>
        </div>

        {/* 4. Risk State */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <AlertTriangle size={18} color="#f59e0b" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>4. Risk State</h3>
            </div>
            <span className={getRiskBadgeClass(risk_state.current_risk_level)} style={{ fontSize: '0.7rem', padding: '0.15rem 0.45rem', borderRadius: '4px', fontWeight: 700 }}>
              {risk_state.current_risk_level} RISK
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Current Drift:</span>
              <span style={{
                fontWeight: 700,
                color: risk_state.current_drift_score > 0.3 ? '#ef4444' : '#10b981'
              }}>
                {risk_state.current_drift_score.toFixed(3)}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>ML Predicted Risk:</span>
              <span style={{ fontWeight: 600, color: '#f59e0b' }}>
                {(risk_state.predicted_violation_probability * 100).toFixed(1)}% Prob
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Confidence:</span>
              <span style={{ color: 'var(--text-primary)' }}>{(risk_state.prediction_confidence * 100).toFixed(0)}%</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Risk Trend:</span>
              <span style={{ color: risk_state.risk_trend.includes('CRITICAL') ? '#ef4444' : 'var(--text-primary)' }}>
                {risk_state.risk_trend}
              </span>
            </div>
          </div>
        </div>

        {/* 5. Event State */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <History size={18} color="#8b5cf6" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>5. Event State</h3>
            </div>
            <span style={{ fontSize: '0.7rem', color: '#8b5cf6', background: 'rgba(139, 92, 246, 0.15)', padding: '0.15rem 0.4rem', borderRadius: '4px' }}>
              {event_state.total_events} Total Events
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Violations Logged:</span>
              <span style={{ color: event_state.violations_logged > 0 ? '#ef4444' : '#10b981', fontWeight: 600 }}>
                {event_state.violations_logged}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Simulations Run:</span>
              <span style={{ color: '#38bdf8', fontWeight: 500 }}>{event_state.simulations_executed}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Blocks Enforced:</span>
              <span style={{ color: event_state.blocks_enforced > 0 ? '#ef4444' : 'var(--text-muted)' }}>
                {event_state.blocks_enforced}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Rollbacks Rec.:</span>
              <span style={{ color: event_state.rollbacks_recommended > 0 ? '#ec4899' : 'var(--text-muted)' }}>
                {event_state.rollbacks_recommended}
              </span>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
