import React, { useState } from 'react';
import { 
  Shield, 
  Plus, 
  Check, 
  AlertCircle, 
  Code, 
  Search, 
  Sliders, 
  Lock,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { savePolicy } from '../api/client';

export default function PolicyStudio({ policies, currentDomain, onRefreshPolicies }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [expandedPolicyId, setExpandedPolicyId] = useState(null);
  const [editingPolicy, setEditingPolicy] = useState(null);
  const [saveStatus, setSaveStatus] = useState('');

  const categories = ['all', ...new Set(policies.map(p => p.category))];

  const filteredPolicies = policies.filter(p => {
    const matchesSearch = p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          p.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          p.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCat = selectedCategory === 'all' || p.category === selectedCategory;
    return matchesSearch && matchesCat;
  });

  const handleTogglePolicy = async (policy) => {
    try {
      const updated = { ...policy, enabled: !policy.enabled };
      await savePolicy(updated);
      onRefreshPolicies();
    } catch (e) {
      console.error('Failed to toggle policy', e);
    }
  };

  const handleSaveEdit = async (e) => {
    e.preventDefault();
    try {
      setSaveStatus('Saving...');
      await savePolicy(editingPolicy);
      setSaveStatus('Saved successfully!');
      setTimeout(() => setSaveStatus(''), 2000);
      setEditingPolicy(null);
      onRefreshPolicies();
    } catch (err) {
      setSaveStatus('Failed to save policy');
    }
  };

  const getSeverityColor = (sev) => {
    switch (sev?.toUpperCase()) {
      case 'CRITICAL': return '#ef4444';
      case 'HIGH': return '#f97316';
      case 'MEDIUM': return '#f59e0b';
      default: return '#10b981';
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
      
      {/* Studio Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Shield size={20} color="#06b6d4" />
            <h2 style={{ fontSize: '1.15rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              Policy Studio & Rule Inspector ({currentDomain.toUpperCase()})
            </h2>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Domain-agnostic policy enforcement rules, regex matchers, semantic anchors, and severity weights.
          </p>
        </div>

        {/* Filter Controls */}
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            background: 'var(--bg-card)',
            border: '1px solid var(--border-subtle)',
            borderRadius: '8px',
            padding: '0.35rem 0.6rem',
            gap: '0.4rem'
          }}>
            <Search size={15} color="#94a3b8" />
            <input
              type="text"
              placeholder="Search policies or rules..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--text-primary)',
                fontSize: '0.85rem',
                outline: 'none',
                width: '180px'
              }}
            />
          </div>

          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            style={{
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '8px',
              color: 'var(--text-primary)',
              padding: '0.4rem 0.6rem',
              fontSize: '0.85rem'
            }}
          >
            {categories.map(c => (
              <option key={c} value={c}>
                {c === 'all' ? 'All Categories' : c.replace('_', ' ').toUpperCase()}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Policies List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {filteredPolicies.map(policy => {
          const isExpanded = expandedPolicyId === policy.id;
          const sevColor = getSeverityColor(policy.severity);

          return (
            <div 
              key={policy.id} 
              style={{
                background: 'var(--bg-card)',
                border: `1px solid ${policy.enabled ? 'rgba(255,255,255,0.08)' : 'rgba(239,68,68,0.2)'}`,
                borderRadius: '8px',
                padding: '1rem',
                transition: 'all 0.2s ease'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <button
                    onClick={() => handleTogglePolicy(policy)}
                    title={policy.enabled ? 'Disable Policy' : 'Enable Policy'}
                    style={{
                      background: policy.enabled ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)',
                      border: `1px solid ${policy.enabled ? '#10b981' : '#ef4444'}`,
                      color: policy.enabled ? '#10b981' : '#ef4444',
                      borderRadius: '6px',
                      padding: '0.2rem 0.5rem',
                      fontSize: '0.75rem',
                      fontWeight: 600
                    }}
                  >
                    {policy.enabled ? 'ACTIVE' : 'DISABLED'}
                  </button>

                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <span style={{ fontFamily: 'monospace', fontWeight: 700, color: '#38bdf8', fontSize: '0.9rem' }}>
                        {policy.id}
                      </span>
                      <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.95rem' }}>
                        {policy.name}
                      </span>
                      <span style={{
                        fontSize: '0.7rem',
                        fontWeight: 700,
                        padding: '0.1rem 0.4rem',
                        borderRadius: '4px',
                        border: `1px solid ${sevColor}`,
                        color: sevColor,
                        background: `${sevColor}15`
                      }}>
                        {policy.severity} ({policy.severity_weight} pts)
                      </span>
                      <span style={{
                        fontSize: '0.7rem',
                        padding: '0.1rem 0.4rem',
                        borderRadius: '4px',
                        background: 'rgba(99, 102, 241, 0.15)',
                        color: '#a5b4fc'
                      }}>
                        ACTION: {policy.governance_action}
                      </span>
                    </div>
                    <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                      {policy.description}
                    </p>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <button
                    onClick={() => setEditingPolicy(editingPolicy?.id === policy.id ? null : policy)}
                    style={{
                      background: 'rgba(30, 41, 59, 0.7)',
                      border: '1px solid var(--border-subtle)',
                      color: 'var(--text-muted)',
                      padding: '0.35rem 0.65rem',
                      borderRadius: '6px',
                      fontSize: '0.75rem'
                    }}
                  >
                    <Sliders size={14} style={{ display: 'inline', marginRight: '4px' }} />
                    Edit Thresholds
                  </button>

                  <button
                    onClick={() => setExpandedPolicyId(isExpanded ? null : policy.id)}
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: 'var(--text-muted)',
                      padding: '0.25rem'
                    }}
                  >
                    {isExpanded ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                  </button>
                </div>
              </div>

              {/* Expanded Rule Details */}
              {isExpanded && (
                <div style={{
                  marginTop: '0.85rem',
                  paddingTop: '0.85rem',
                  borderTop: '1px solid var(--border-subtle)',
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                  gap: '1rem',
                  fontSize: '0.8rem'
                }}>
                  {/* Regex Patterns */}
                  <div>
                    <span style={{ color: '#06b6d4', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                      Regex Prohibited Patterns ({policy.rules.regex_patterns.length})
                    </span>
                    {policy.rules.regex_patterns.length === 0 ? (
                      <span style={{ color: '#64748b' }}>None configured</span>
                    ) : (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                        {policy.rules.regex_patterns.map((rgx, idx) => (
                          <code key={idx} style={{
                            background: '#090d16',
                            color: '#38bdf8',
                            padding: '0.2rem 0.4rem',
                            borderRadius: '4px',
                            fontSize: '0.75rem',
                            wordBreak: 'break-all'
                          }}>
                            {rgx}
                          </code>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Semantic Anchors */}
                  <div>
                    <span style={{ color: '#a855f7', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                      Semantic Violation Anchors ({policy.rules.semantic_violation_anchors.length})
                    </span>
                    <ul style={{ paddingLeft: '1.1rem', color: 'var(--text-muted)', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                      {policy.rules.semantic_violation_anchors.map((anchor, idx) => (
                        <li key={idx}>{anchor}</li>
                      ))}
                    </ul>
                  </div>

                  {/* Thresholds */}
                  <div>
                    <span style={{ color: '#10b981', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                      Enforcement Thresholds
                    </span>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem', color: 'var(--text-muted)' }}>
                      <div>Semantic Similarity Threshold: <strong style={{ color: 'var(--text-primary)' }}>{policy.thresholds.semantic_similarity_threshold}</strong></div>
                      <div>Max Drift Tolerance: <strong style={{ color: 'var(--text-primary)' }}>{policy.thresholds.max_drift_tolerance}</strong></div>
                      <div>Applicable Roles: <strong style={{ color: 'var(--text-primary)' }}>{policy.applicable_roles.join(', ')}</strong></div>
                    </div>
                  </div>
                </div>
              )}

              {/* Inline Edit Form */}
              {editingPolicy && editingPolicy.id === policy.id && (
                <form onSubmit={handleSaveEdit} style={{
                  marginTop: '0.85rem',
                  padding: '0.85rem',
                  background: '#090d16',
                  borderRadius: '6px',
                  border: '1px solid var(--border-accent)',
                  fontSize: '0.85rem'
                }}>
                  <h4 style={{ color: '#38bdf8', marginBottom: '0.5rem', fontWeight: 600 }}>Edit Policy Configuration</h4>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.75rem', marginBottom: '0.75rem' }}>
                    <div>
                      <label style={{ display: 'block', color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.2rem' }}>Severity Level</label>
                      <select
                        value={editingPolicy.severity}
                        onChange={(e) => setEditingPolicy({ ...editingPolicy, severity: e.target.value })}
                        style={{ width: '100%', background: 'var(--bg-secondary)', color: 'var(--bg-primary)', border: '1px solid #334155', padding: '0.3rem', borderRadius: '4px' }}
                      >
                        <option value="LOW">LOW</option>
                        <option value="MEDIUM">MEDIUM</option>
                        <option value="HIGH">HIGH</option>
                        <option value="CRITICAL">CRITICAL</option>
                      </select>
                    </div>

                    <div>
                      <label style={{ display: 'block', color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.2rem' }}>Governance Action</label>
                      <select
                        value={editingPolicy.governance_action}
                        onChange={(e) => setEditingPolicy({ ...editingPolicy, governance_action: e.target.value })}
                        style={{ width: '100%', background: 'var(--bg-secondary)', color: 'var(--bg-primary)', border: '1px solid #334155', padding: '0.3rem', borderRadius: '4px' }}
                      >
                        <option value="ALLOW">ALLOW</option>
                        <option value="REVIEW">REVIEW</option>
                        <option value="BLOCK">BLOCK</option>
                        <option value="AUDIT">AUDIT</option>
                      </select>
                    </div>

                    <div>
                      <label style={{ display: 'block', color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.2rem' }}>Semantic Sim Threshold (0.1 - 1.0)</label>
                      <input
                        type="number"
                        step="0.05"
                        min="0.1"
                        max="1.0"
                        value={editingPolicy.thresholds.semantic_similarity_threshold}
                        onChange={(e) => setEditingPolicy({
                          ...editingPolicy,
                          thresholds: { ...editingPolicy.thresholds, semantic_similarity_threshold: parseFloat(e.target.value) }
                        })}
                        style={{ width: '100%', background: 'var(--bg-secondary)', color: 'var(--bg-primary)', border: '1px solid #334155', padding: '0.3rem', borderRadius: '4px' }}
                      />
                    </div>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem' }}>
                    <button
                      type="button"
                      onClick={() => setEditingPolicy(null)}
                      style={{ background: 'var(--border-subtle)', color: 'var(--text-muted)', border: 'none', padding: '0.35rem 0.75rem', borderRadius: '4px', fontSize: '0.8rem' }}
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      style={{ background: '#6366f1', color: 'var(--bg-primary)', border: 'none', padding: '0.35rem 0.85rem', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 600 }}
                    >
                      {saveStatus || 'Save Changes'}
                    </button>
                  </div>
                </form>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
