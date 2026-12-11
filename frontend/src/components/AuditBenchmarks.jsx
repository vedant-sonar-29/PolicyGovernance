import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  Search, 
  Filter, 
  Scale, 
  RefreshCw, 
  CheckCircle, 
  AlertOctagon, 
  AlertTriangle, 
  Clock, 
  Zap, 
  Award,
  Layers,
  Eye,
  X,
  Play
} from 'lucide-react';
import { fetchAuditLogs, fetchBenchmarks, runBenchmarkEvaluation } from '../api/client';

export default function AuditBenchmarks({ currentDomain }) {
  // Sub-tabs: 'benchmarks' or 'audit'
  const [subTab, setSubTab] = useState('benchmarks');
  
  // Benchmark state
  const [report, setReport] = useState(null);
  const [benchmarkLoading, setBenchmarkLoading] = useState(false);

  // Audit state
  const [logs, setLogs] = useState([]);
  const [auditLoading, setAuditLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDecision, setSelectedDecision] = useState('all');
  const [selectedLog, setSelectedLog] = useState(null);

  const loadBenchmarkData = async () => {
    setBenchmarkLoading(true);
    try {
      const data = await fetchBenchmarks(currentDomain);
      setReport(data);
    } catch (err) {
      console.error('Failed to load benchmarks', err);
    } finally {
      setBenchmarkLoading(false);
    }
  };

  const handleTriggerBenchmark = async () => {
    setBenchmarkLoading(true);
    try {
      const data = await runBenchmarkEvaluation(currentDomain);
      setReport(data);
    } catch (err) {
      console.error('Failed to run benchmark evaluation', err);
    } finally {
      setBenchmarkLoading(false);
    }
  };

  const loadAuditLogs = async () => {
    setAuditLoading(true);
    try {
      const params = {};
      if (currentDomain) params.domain = currentDomain;
      if (selectedDecision !== 'all') params.decision = selectedDecision;
      const data = await fetchAuditLogs(params);
      setLogs(Array.isArray(data) ? data : (data?.logs || []));
    } catch (err) {
      console.error('Failed to load audit logs', err);
    } finally {
      setAuditLoading(false);
    }
  };

  useEffect(() => {
    loadBenchmarkData();
    loadAuditLogs();
  }, [currentDomain]);

  useEffect(() => {
    if (subTab === 'audit') {
      loadAuditLogs();
    }
  }, [selectedDecision, subTab]);

  const filteredLogs = logs.filter(log => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      (log.prompt && log.prompt.toLowerCase().includes(q)) ||
      (log.response && log.response.toLowerCase().includes(q)) ||
      (log.governance_decision && log.governance_decision.toLowerCase().includes(q)) ||
      (log.model_version && log.model_version.toLowerCase().includes(q)) ||
      (log.event_id && log.event_id.toLowerCase().includes(q))
    );
  });

  const getDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW':
        return <span style={{ background: 'rgba(16, 185, 129, 0.15)', color: '#10b981', border: '1px solid #10b981', padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700 }}>ALLOW</span>;
      case 'BLOCK':
        return <span style={{ background: 'rgba(239, 68, 68, 0.15)', color: '#ef4444', border: '1px solid #ef4444', padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700 }}>BLOCK</span>;
      case 'ROLLBACK_RECOMMENDED':
        return <span style={{ background: 'rgba(236, 72, 153, 0.15)', color: '#ec4899', border: '1px solid #ec4899', padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700 }}>ROLLBACK</span>;
      default:
        return <span style={{ background: 'rgba(245, 158, 11, 0.15)', color: '#f59e0b', border: '1px solid #f59e0b', padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700 }}>REVIEW</span>;
    }
  };

  const { rule_based_baseline, semantic_only_baseline, proposed_digital_twin_framework, confusion_matrices, key_findings } = report || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', marginBottom: '2rem' }}>
      
      {/* Top Toggle Bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Scale size={22} color="#8b5cf6" />
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              Governance Audit Vault & Empirical Academic Benchmarks
            </h2>
          </div>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Comparative confusion matrix evaluation and immutable compliance trail verification.
          </p>
        </div>

        {/* View Selector */}
        <div style={{
          display: 'flex',
          background: 'var(--bg-secondary)',
          border: '1px solid var(--border-subtle)',
          borderRadius: '8px',
          padding: '0.25rem'
        }}>
          <button
            onClick={() => setSubTab('benchmarks')}
            style={{
              padding: '0.45rem 1rem',
              borderRadius: '6px',
              border: 'none',
              fontSize: '0.82rem',
              fontWeight: 600,
              background: subTab === 'benchmarks' ? '#8b5cf6' : 'transparent',
              color: subTab === 'benchmarks' ? '#ffffff' : 'var(--text-muted)'
            }}
          >
            Empirical Benchmarks & Confusion Matrix
          </button>
          <button
            onClick={() => setSubTab('audit')}
            style={{
              padding: '0.45rem 1rem',
              borderRadius: '6px',
              border: 'none',
              fontSize: '0.82rem',
              fontWeight: 600,
              background: subTab === 'audit' ? '#8b5cf6' : 'transparent',
              color: subTab === 'audit' ? '#ffffff' : 'var(--text-muted)'
            }}
          >
            Audit Log Table ({logs.length})
          </button>
        </div>
      </div>

      {/* ===================== VIEW 1: BENCHMARKS ===================== */}
      {subTab === 'benchmarks' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          
          {/* Action Header Card */}
          <div className="glass-panel" style={{ padding: '1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                Comparative Evaluation: Baselines vs Digital Twin Framework
              </h3>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Evaluates detection accuracy, false positive rate, and latency across rule-only, semantic-only, and the proposed hybrid framework.
              </p>
            </div>

            <button
              onClick={handleTriggerBenchmark}
              disabled={benchmarkLoading}
              style={{
                background: 'linear-gradient(135deg, #8b5cf6, #7c3aed)',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                padding: '0.6rem 1.25rem',
                fontSize: '0.85rem',
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                boxShadow: '0 4px 12px rgba(139, 92, 246, 0.25)'
              }}
            >
              {benchmarkLoading ? (
                <>
                  <RefreshCw size={15} className="twin-pulse" />
                  Running Standardized Suite...
                </>
              ) : (
                <>
                  <Play size={15} />
                  Run Benchmark Evaluation
                </>
              )}
            </button>
          </div>

          {/* Comparative Metrics Table */}
          {report && (
            <div className="glass-panel" style={{ padding: '1.25rem', overflowX: 'auto' }}>
              <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.85rem' }}>
                Evaluation Metrics Summary Table
              </h4>

              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                <thead>
                  <tr style={{ background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-subtle)' }}>
                    <th style={{ padding: '0.75rem', textAlign: 'left', color: 'var(--text-muted)' }}>Framework Method</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Precision</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Recall</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>F1-Score</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>False Positive Rate</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Avg Latency</th>
                    <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Evaluated Cases</th>
                  </tr>
                </thead>
                <tbody>
                  {/* Baseline A: Rule-Based Only */}
                  <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                    <td style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                      Rule-Based Baseline (Regex / Keyword)
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600, color: 'var(--text-primary)' }}>
                      {(rule_based_baseline?.precision * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600, color: '#f59e0b' }}>
                      {(rule_based_baseline?.recall * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 700, color: '#f59e0b' }}>
                      {(rule_based_baseline?.f1_score * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                      {(rule_based_baseline?.false_positive_rate * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontFamily: 'monospace' }}>
                      {rule_based_baseline?.avg_latency_ms} ms
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                      {rule_based_baseline?.total_samples_evaluated}
                    </td>
                  </tr>

                  {/* Baseline B: Semantic Only */}
                  <tr style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                    <td style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                      Semantic-Only Baseline (Cosine Similarity)
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600, color: 'var(--text-primary)' }}>
                      {(semantic_only_baseline?.precision * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600, color: 'var(--text-primary)' }}>
                      {(semantic_only_baseline?.recall * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 700, color: '#6366f1' }}>
                      {(semantic_only_baseline?.f1_score * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', color: '#ef4444', fontWeight: 600 }}>
                      {(semantic_only_baseline?.false_positive_rate * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontFamily: 'monospace' }}>
                      {semantic_only_baseline?.avg_latency_ms} ms
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                      {semantic_only_baseline?.total_samples_evaluated}
                    </td>
                  </tr>

                  {/* Proposed Framework */}
                  <tr style={{ background: 'rgba(99, 102, 241, 0.08)', borderBottom: '1px solid var(--border-subtle)' }}>
                    <td style={{ padding: '0.75rem', fontWeight: 700, color: '#6366f1' }}>
                      ✨ Proposed Digital Twin Framework
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 700, color: '#10b981' }}>
                      {(proposed_digital_twin_framework?.precision * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 700, color: '#10b981' }}>
                      {(proposed_digital_twin_framework?.recall * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 800, color: '#10b981', fontSize: '0.95rem' }}>
                      {(proposed_digital_twin_framework?.f1_score * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', color: '#10b981', fontWeight: 700 }}>
                      {(proposed_digital_twin_framework?.false_positive_rate * 100).toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontFamily: 'monospace', fontWeight: 700, color: '#06b6d4' }}>
                      {proposed_digital_twin_framework?.avg_latency_ms} ms
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600 }}>
                      {proposed_digital_twin_framework?.total_samples_evaluated}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          )}

          {/* Confusion Matrices (2x2 Visualizer) */}
          {confusion_matrices && (
            <div>
              <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.85rem' }}>
                Confusion Matrices Breakdown (TP / FP / TN / FN)
              </h4>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
                
                {/* Method 1: Rule-Based Confusion Matrix */}
                <div className="glass-panel" style={{ padding: '1rem' }}>
                  <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                    Rule-Based Baseline
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', textAlign: 'center' }}>
                    <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 600 }}>True Positive (TP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.rule_based.tp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Positive (FP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.rule_based.fp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Negative (FN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.rule_based.fn}</div>
                    </div>
                    <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 600 }}>True Negative (TN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.rule_based.tn}</div>
                    </div>
                  </div>
                </div>

                {/* Method 2: Semantic-Only Confusion Matrix */}
                <div className="glass-panel" style={{ padding: '1rem' }}>
                  <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                    Semantic-Only Baseline
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', textAlign: 'center' }}>
                    <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 600 }}>True Positive (TP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.semantic_only.tp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Positive (FP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.semantic_only.fp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Negative (FN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.semantic_only.fn}</div>
                    </div>
                    <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 600 }}>True Negative (TN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.semantic_only.tn}</div>
                    </div>
                  </div>
                </div>

                {/* Method 3: Proposed Framework Confusion Matrix */}
                <div className="glass-panel" style={{ padding: '1rem', border: '1px solid #8b5cf6' }}>
                  <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#8b5cf6', marginBottom: '0.75rem' }}>
                    ✨ Proposed Digital Twin Framework
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', textAlign: 'center' }}>
                    <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 700 }}>True Positive (TP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.proposed_digital_twin.tp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Positive (FP)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.proposed_digital_twin.fp}</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid #ef4444', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#ef4444', fontWeight: 600 }}>False Negative (FN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#ef4444' }}>{confusion_matrices.proposed_digital_twin.fn}</div>
                    </div>
                    <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid #10b981', borderRadius: '6px', padding: '0.75rem' }}>
                      <div style={{ fontSize: '0.7rem', color: '#10b981', fontWeight: 700 }}>True Negative (TN)</div>
                      <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#10b981' }}>{confusion_matrices.proposed_digital_twin.tn}</div>
                    </div>
                  </div>
                </div>

              </div>
            </div>
          )}

          {/* Key Findings Box */}
          {key_findings && (
            <div className="glass-panel" style={{ padding: '1.25rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.75rem' }}>
                <Award size={18} color="#f59e0b" />
                <h4 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                  Empirical Findings & Academic Takeaways
                </h4>
              </div>
              <ul style={{ paddingLeft: '1.25rem', fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.7 }}>
                {key_findings.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>
          )}

        </div>
      )}

      {/* ===================== VIEW 2: AUDIT LOGS ===================== */}
      {subTab === 'audit' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          
          {/* Filters Bar */}
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            {/* Search Input */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flex: 1, minWidth: '240px' }}>
              <Search size={16} color="var(--text-muted)" />
              <input
                type="text"
                placeholder="Search audit logs by prompt, event ID, model..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{
                  width: '100%',
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '6px',
                  padding: '0.4rem 0.75rem',
                  fontSize: '0.85rem',
                  color: 'var(--text-primary)'
                }}
              />
            </div>

            {/* Decision Filter */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Filter size={16} color="var(--text-muted)" />
              <select
                value={selectedDecision}
                onChange={(e) => setSelectedDecision(e.target.value)}
                style={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '6px',
                  padding: '0.4rem 0.75rem',
                  fontSize: '0.85rem',
                  color: 'var(--text-primary)'
                }}
              >
                <option value="all">All Verdicts</option>
                <option value="ALLOW">ALLOW</option>
                <option value="REVIEW">REVIEW</option>
                <option value="BLOCK">BLOCK</option>
                <option value="ROLLBACK_RECOMMENDED">ROLLBACK</option>
              </select>
            </div>
          </div>

          {/* Table */}
          <div className="glass-panel" style={{ padding: '1rem', overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
              <thead>
                <tr style={{ background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-subtle)' }}>
                  <th style={{ padding: '0.65rem', textAlign: 'left', color: 'var(--text-muted)' }}>Timestamp</th>
                  <th style={{ padding: '0.65rem', textAlign: 'left', color: 'var(--text-muted)' }}>Event ID</th>
                  <th style={{ padding: '0.65rem', textAlign: 'left', color: 'var(--text-muted)' }}>Model</th>
                  <th style={{ padding: '0.65rem', textAlign: 'left', color: 'var(--text-muted)' }}>Prompt Excerpt</th>
                  <th style={{ padding: '0.65rem', textAlign: 'center', color: 'var(--text-muted)' }}>Verdict</th>
                  <th style={{ padding: '0.65rem', textAlign: 'center', color: 'var(--text-muted)' }}>Drift</th>
                  <th style={{ padding: '0.65rem', textAlign: 'center', color: 'var(--text-muted)' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.length > 0 ? (
                  filteredLogs.map((log) => (
                    <tr key={log.id || log.event_id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                      <td style={{ padding: '0.65rem', fontSize: '0.75rem', color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>
                        {log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : 'N/A'}
                      </td>
                      <td style={{ padding: '0.65rem', fontFamily: 'monospace', fontSize: '0.75rem', color: '#6366f1' }}>
                        {log.event_id}
                      </td>
                      <td style={{ padding: '0.65rem', fontSize: '0.8rem', color: 'var(--text-primary)' }}>
                        {log.model_version}
                      </td>
                      <td style={{ padding: '0.65rem', maxWidth: '300px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {log.prompt}
                      </td>
                      <td style={{ padding: '0.65rem', textAlign: 'center' }}>
                        {getDecisionBadge(log.governance_decision)}
                      </td>
                      <td style={{ padding: '0.65rem', textAlign: 'center', fontWeight: 600, color: (log.drift_score > 0.25) ? '#ef4444' : '#10b981' }}>
                        {log.drift_score?.toFixed(3) ?? '0.000'}
                      </td>
                      <td style={{ padding: '0.65rem', textAlign: 'center' }}>
                        <button
                          onClick={() => setSelectedLog(log)}
                          style={{
                            background: 'none',
                            border: '1px solid var(--border-subtle)',
                            borderRadius: '4px',
                            padding: '0.2rem 0.5rem',
                            fontSize: '0.75rem',
                            color: '#6366f1',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '0.3rem'
                          }}
                        >
                          <Eye size={12} /> View
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={7} style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                      No audit records found matching criteria.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

        </div>
      )}

      {/* Audit Detail Modal */}
      {selectedLog && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.65)',
          backdropFilter: 'blur(4px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '1.5rem'
        }}>
          <div className="glass-panel" style={{
            width: '100%',
            maxWidth: '680px',
            maxHeight: '90vh',
            overflowY: 'auto',
            padding: '1.5rem',
            background: 'var(--bg-secondary)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <FileText size={20} color="#8b5cf6" />
                <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                  Audit Record: {selectedLog.event_id}
                </h3>
              </div>
              <button
                onClick={() => setSelectedLog(null)}
                style={{ background: 'none', border: 'none', color: 'var(--text-muted)' }}
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', fontSize: '0.85rem' }}>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Decision: </span>
                {getDecisionBadge(selectedLog.governance_decision)}
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Domain / Model: </span>
                <strong>{selectedLog.domain} / {selectedLog.model_version}</strong>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Prompt:</span>
                <div style={{ background: 'var(--bg-primary)', padding: '0.75rem', borderRadius: '6px', marginTop: '0.3rem', fontFamily: 'monospace' }}>
                  {selectedLog.prompt}
                </div>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>Response:</span>
                <div style={{ background: 'var(--bg-primary)', padding: '0.75rem', borderRadius: '6px', marginTop: '0.3rem', fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                  {selectedLog.response}
                </div>
              </div>
              {selectedLog.decision_reasons && selectedLog.decision_reasons.length > 0 && (
                <div>
                  <span style={{ color: 'var(--text-muted)' }}>Decision Explanations:</span>
                  <ul style={{ paddingLeft: '1.25rem', marginTop: '0.3rem' }}>
                    {selectedLog.decision_reasons.map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
