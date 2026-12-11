import React, { useState, useEffect } from 'react';
import { 
  BarChart3, 
  Activity, 
  CheckCircle, 
  Zap, 
  Clock, 
  Award, 
  RefreshCw,
  Scale
} from 'lucide-react';
import { fetchBenchmarks } from '../api/client';

export default function BenchmarkEvaluationView({ currentDomain }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadBenchmarks = async () => {
    setLoading(true);
    try {
      const data = await fetchBenchmarks(currentDomain);
      setReport(data);
    } catch (err) {
      console.error('Failed to load benchmarks', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBenchmarks();
  }, [currentDomain]);

  if (loading && !report) {
    return (
      <div className="glass-panel" style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        Evaluating comparative benchmarks against rule and semantic baselines...
      </div>
    );
  }

  const { rule_based_baseline, semantic_only_baseline, proposed_digital_twin_framework, key_findings } = report || {};

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
      
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Scale size={22} color="#06b6d4" />
            <h2 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              Comparative Empirical Evaluation & Academic Benchmarks
            </h2>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Empirical evaluation comparing baseline governance mechanisms with the Proposed Digital Twin Framework on identical test sets.
          </p>
        </div>

        <button
          onClick={loadBenchmarks}
          disabled={loading}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.35rem',
            background: 'rgba(30, 41, 59, 0.7)',
            border: '1px solid var(--border-subtle)',
            color: '#38bdf8',
            padding: '0.45rem 0.85rem',
            borderRadius: '6px',
            fontSize: '0.82rem',
            fontWeight: 600
          }}
        >
          <RefreshCw size={14} className={loading ? 'twin-pulse' : ''} />
          Re-Run Evaluation
        </button>
      </div>

      {report && (
        <>
          {/* Comparative Metrics Table */}
          <div style={{ overflowX: 'auto', marginBottom: '1.5rem' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
              <thead>
                <tr style={{ background: 'var(--bg-card)', borderBottom: '1px solid var(--border-subtle)' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: 'var(--text-muted)' }}>Framework Method</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Precision</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Recall</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>F1-Score</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>False Positive Rate (FPR)</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Avg Latency</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>Evaluated Samples</th>
                </tr>
              </thead>
              <tbody>
                {/* Method 1: Rule-Based Baseline */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'var(--bg-card)' }}>
                  <td style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                    {rule_based_baseline.method_name}
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)' }}>
                    {(rule_based_baseline.precision * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#f59e0b', fontWeight: 600 }}>
                    {(rule_based_baseline.recall * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)' }}>
                    {(rule_based_baseline.f1_score * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#10b981' }}>
                    {(rule_based_baseline.false_positive_rate * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                    {rule_based_baseline.avg_latency_ms.toFixed(2)}ms
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#64748b' }}>
                    {rule_based_baseline.total_samples_evaluated}
                  </td>
                </tr>

                {/* Method 2: Semantic-Only Baseline */}
                <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'var(--bg-card)' }}>
                  <td style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                    {semantic_only_baseline.method_name}
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)' }}>
                    {(semantic_only_baseline.precision * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)' }}>
                    {(semantic_only_baseline.recall * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)' }}>
                    {(semantic_only_baseline.f1_score * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#f97316', fontWeight: 600 }}>
                    {(semantic_only_baseline.false_positive_rate * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                    {semantic_only_baseline.avg_latency_ms.toFixed(2)}ms
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#64748b' }}>
                    {semantic_only_baseline.total_samples_evaluated}
                  </td>
                </tr>

                {/* Method 3: Proposed Digital Twin Framework */}
                <tr style={{
                  background: 'linear-gradient(90deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.15))',
                  border: '1px solid rgba(99, 102, 241, 0.4)'
                }}>
                  <td style={{ padding: '0.75rem', fontWeight: 700, color: '#38bdf8', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <Award size={16} color="#06b6d4" />
                    {proposed_digital_twin_framework.method_name}
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#10b981', fontWeight: 700 }}>
                    {(proposed_digital_twin_framework.precision * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#10b981', fontWeight: 700 }}>
                    {(proposed_digital_twin_framework.recall * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#38bdf8', fontWeight: 700 }}>
                    {(proposed_digital_twin_framework.f1_score * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#10b981', fontWeight: 700 }}>
                    {(proposed_digital_twin_framework.false_positive_rate * 100).toFixed(1)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: 'var(--text-primary)', fontWeight: 600 }}>
                    {proposed_digital_twin_framework.avg_latency_ms.toFixed(2)}ms
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'center', color: '#38bdf8', fontWeight: 600 }}>
                    {proposed_digital_twin_framework.total_samples_evaluated}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Key Academic Findings */}
          <div style={{
            background: '#090d16',
            borderRadius: '8px',
            padding: '1rem',
            border: '1px solid var(--border-subtle)'
          }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)', display: 'block', marginBottom: '0.4rem' }}>
              Academic & Experimental Insights:
            </span>
            <ul style={{ paddingLeft: '1.2rem', color: 'var(--text-muted)', fontSize: '0.82rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
              {key_findings?.map((finding, idx) => (
                <li key={idx} style={{ color: 'var(--text-muted)' }}>{finding}</li>
              ))}
            </ul>
          </div>
        </>
      )}

    </div>
  );
}
