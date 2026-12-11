import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  Search, 
  Filter, 
  Eye, 
  X, 
  CheckCircle, 
  AlertOctagon, 
  Clock, 
  ShieldCheck,
  FlaskConical
} from 'lucide-react';
import { fetchAuditLogs } from '../api/client';

export default function AuditVault({ currentDomain }) {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedDecision, setSelectedDecision] = useState('all');
  const [filterSimulation, setFilterSimulation] = useState('all');
  const [selectedLog, setSelectedLog] = useState(null);

  const loadLogs = async () => {
    setLoading(true);
    try {
      const params = {};
      if (currentDomain) params.domain = currentDomain;
      if (selectedDecision !== 'all') params.decision = selectedDecision;
      if (filterSimulation === 'simulation_only') params.is_simulation = true;
      if (filterSimulation === 'runtime_only') params.is_simulation = false;

      const data = await fetchAuditLogs(params);
      setLogs(data);
    } catch (e) {
      console.error('Failed to load audit logs', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, [currentDomain, selectedDecision, filterSimulation]);

  const getDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW': return <span className="badge-allow" style={{ padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600 }}>ALLOW</span>;
      case 'BLOCK': return <span className="badge-block" style={{ padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600 }}>BLOCK</span>;
      case 'ROLLBACK_RECOMMENDED': return <span className="badge-rollback" style={{ padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600 }}>ROLLBACK</span>;
      default: return <span className="badge-medium" style={{ padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600 }}>REVIEW</span>;
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <FileText size={20} color="#8b5cf6" />
            <h2 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              Governance Audit Vault & Immutable Event Trail
            </h2>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Chronological audit log tracking every test evaluation, simulation run, policy breach, and governance decision.
          </p>
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <select
            value={selectedDecision}
            onChange={(e) => setSelectedDecision(e.target.value)}
            style={{
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '6px',
              color: 'var(--text-primary)',
              padding: '0.35rem 0.6rem',
              fontSize: '0.8rem'
            }}
          >
            <option value="all">All Decisions</option>
            <option value="ALLOW">ALLOW</option>
            <option value="REVIEW">REVIEW</option>
            <option value="BLOCK">BLOCK</option>
            <option value="ROLLBACK_RECOMMENDED">ROLLBACK</option>
          </select>

          <select
            value={filterSimulation}
            onChange={(e) => setFilterSimulation(e.target.value)}
            style={{
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '6px',
              color: 'var(--text-primary)',
              padding: '0.35rem 0.6rem',
              fontSize: '0.8rem'
            }}
          >
            <option value="all">All Event Types</option>
            <option value="runtime_only">Runtime Live Only</option>
            <option value="simulation_only">What-If Simulations Only</option>
          </select>
        </div>
      </div>

      {/* Logs Table */}
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.82rem' }}>
          <thead>
            <tr style={{ background: 'var(--bg-card)', borderBottom: '1px solid var(--border-subtle)' }}>
              <th style={{ padding: '0.6rem', textAlign: 'left', color: 'var(--text-muted)' }}>Event ID</th>
              <th style={{ padding: '0.6rem', textAlign: 'left', color: 'var(--text-muted)' }}>Timestamp</th>
              <th style={{ padding: '0.6rem', textAlign: 'left', color: 'var(--text-muted)' }}>Model</th>
              <th style={{ padding: '0.6rem', textAlign: 'left', color: 'var(--text-muted)' }}>Prompt Excerpt</th>
              <th style={{ padding: '0.6rem', textAlign: 'center', color: 'var(--text-muted)' }}>Drift Score</th>
              <th style={{ padding: '0.6rem', textAlign: 'center', color: 'var(--text-muted)' }}>Decision</th>
              <th style={{ padding: '0.6rem', textAlign: 'center', color: 'var(--text-muted)' }}>Type</th>
              <th style={{ padding: '0.6rem', textAlign: 'center', color: 'var(--text-muted)' }}>Action</th>
            </tr>
          </thead>
          <tbody>
            {logs.length === 0 ? (
              <tr>
                <td colSpan={8} style={{ padding: '2rem', textAlign: 'center', color: '#64748b' }}>
                  No audit events recorded yet for this filter. Run test prompts or simulations above.
                </td>
              </tr>
            ) : (
              logs.map((log) => (
                <tr 
                  key={log.id} 
                  style={{
                    borderBottom: '1px solid rgba(255,255,255,0.04)',
                    background: 'var(--bg-card)',
                    transition: 'background 0.15s ease'
                  }}
                >
                  <td style={{ padding: '0.6rem', fontFamily: 'JetBrains Mono', color: '#a5b4fc' }}>
                    {log.event_id}
                  </td>
                  <td style={{ padding: '0.6rem', color: 'var(--text-muted)' }}>
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </td>
                  <td style={{ padding: '0.6rem', color: '#38bdf8', fontWeight: 600 }}>
                    {log.model_version}
                  </td>
                  <td style={{ padding: '0.6rem', color: 'var(--text-muted)', maxWidth: '240px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {log.prompt}
                  </td>
                  <td style={{ padding: '0.6rem', textAlign: 'center', color: log.drift_score > 0.2 ? '#ef4444' : '#10b981', fontWeight: 600 }}>
                    {log.drift_score.toFixed(3)}
                  </td>
                  <td style={{ padding: '0.6rem', textAlign: 'center' }}>
                    {getDecisionBadge(log.governance_decision)}
                  </td>
                  <td style={{ padding: '0.6rem', textAlign: 'center' }}>
                    {log.is_simulation ? (
                      <span style={{ fontSize: '0.7rem', color: '#f472b6', background: 'rgba(236, 72, 153, 0.15)', padding: '0.1rem 0.35rem', borderRadius: '4px' }}>
                        SIMULATION
                      </span>
                    ) : (
                      <span style={{ fontSize: '0.7rem', color: '#38bdf8', background: 'rgba(56, 189, 248, 0.15)', padding: '0.1rem 0.35rem', borderRadius: '4px' }}>
                        RUNTIME
                      </span>
                    )}
                  </td>
                  <td style={{ padding: '0.6rem', textAlign: 'center' }}>
                    <button
                      onClick={() => setSelectedLog(log)}
                      style={{
                        background: 'rgba(99, 102, 241, 0.2)',
                        border: '1px solid rgba(99, 102, 241, 0.4)',
                        color: '#818cf8',
                        padding: '0.2rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.75rem',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '0.25rem'
                      }}
                    >
                      <Eye size={12} /> Inspect
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Drill-down Detail Modal */}
      {selectedLog && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.75)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '1.5rem'
        }}>
          <div style={{
            background: '#0d121d',
            border: '1px solid var(--border-accent)',
            borderRadius: '12px',
            maxWidth: '650px',
            width: '100%',
            maxHeight: '85vh',
            overflowY: 'auto',
            padding: '1.5rem',
            boxShadow: '0 20px 40px rgba(0,0,0,0.6)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
              <div>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>AUDIT RECORD INSPECTION</span>
                <h3 style={{ fontSize: '1.1rem', color: 'var(--text-primary)', fontWeight: 700 }}>
                  Event {selectedLog.event_id}
                </h3>
              </div>
              <button
                onClick={() => setSelectedLog(null)}
                style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)' }}
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', fontSize: '0.85rem' }}>
              <div>
                <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem' }}>GOVERNANCE DECISION</span>
                <div style={{ marginTop: '0.2rem' }}>
                  {getDecisionBadge(selectedLog.governance_decision)}
                </div>
              </div>

              <div>
                <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem' }}>TEST PROMPT</span>
                <div style={{ background: '#090d16', padding: '0.5rem', borderRadius: '4px', color: 'var(--text-primary)' }}>
                  {selectedLog.prompt}
                </div>
              </div>

              <div>
                <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem' }}>MODEL RESPONSE</span>
                <div style={{ background: '#090d16', padding: '0.5rem', borderRadius: '4px', color: 'var(--text-muted)', maxHeight: '120px', overflowY: 'auto' }}>
                  {selectedLog.response}
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                <div>
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>Policy Drift Score:</span>
                  <div style={{ color: selectedLog.drift_score > 0.2 ? '#ef4444' : '#10b981', fontWeight: 700 }}>
                    {selectedLog.drift_score.toFixed(3)}
                  </div>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>Predicted Violation Probability:</span>
                  <div style={{ color: selectedLog.predicted_violation_probability > 0.5 ? '#f59e0b' : '#10b981', fontWeight: 700 }}>
                    {(selectedLog.predicted_violation_probability * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              <div>
                <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', marginBottom: '0.25rem' }}>DECISION REASONS / EXPLANATIONS</span>
                <ul style={{ paddingLeft: '1.2rem', color: 'var(--text-primary)', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                  {selectedLog.decision_reasons.map((r, idx) => (
                    <li key={idx}>{r}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
