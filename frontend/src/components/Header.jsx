import React from 'react';
import { 
  Building2, 
  ShieldAlert, 
  HeartPulse, 
  Landmark, 
  Sparkles, 
  RotateCcw, 
  Activity,
  Cpu,
  Layers
} from 'lucide-react';

const DOMAIN_ICONS = {
  corporate: Building2,
  government: ShieldAlert,
  healthcare: HeartPulse,
  banking: Landmark
};

export default function Header({ 
  domains, 
  currentDomain, 
  onSelectDomain, 
  onOpenDemo, 
  onResetState,
  twinState 
}) {
  const activeDomainInfo = domains.find(d => d.id === currentDomain) || {
    id: currentDomain,
    name: currentDomain.toUpperCase(),
    description: 'Configured Governance Domain'
  };

  const IconComp = DOMAIN_ICONS[currentDomain] || Layers;

  return (
    <header className="glass-panel" style={{ padding: '1rem 1.5rem', marginBottom: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        
        {/* Title & Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <div style={{
            width: '42px',
            height: '42px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #6366f1, #06b6d4)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 15px rgba(99, 102, 241, 0.4)'
          }}>
            <Cpu size={24} color="#ffffff" className="twin-pulse" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <h1 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                AI Governance Digital Twin
              </h1>
              <span style={{
                fontSize: '0.7rem',
                fontWeight: 600,
                background: 'rgba(99, 102, 241, 0.2)',
                color: '#818cf8',
                border: '1px solid rgba(99, 102, 241, 0.4)',
                padding: '0.15rem 0.45rem',
                borderRadius: '999px',
                letterSpacing: '0.05em'
              }}>
                PREDICTIVE FRAMEWORK v1.0
              </span>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Real-Time Policy Drift Detection & Governance of Evolving AI Models
            </p>
          </div>
        </div>

        {/* Domain Selector & Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          
          {/* Domain Selector Pill */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            background: 'var(--bg-card)',
            border: '1px solid var(--border-subtle)',
            borderRadius: '10px',
            padding: '0.35rem 0.6rem',
            gap: '0.5rem'
          }}>
            <IconComp size={18} color="#06b6d4" />
            <select
              value={currentDomain}
              onChange={(e) => onSelectDomain(e.target.value)}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--text-primary)',
                fontWeight: 600,
                fontSize: '0.9rem',
                cursor: 'pointer',
                outline: 'none',
                paddingRight: '0.5rem'
              }}
            >
              {domains.map(d => (
                <option key={d.id} value={d.id} style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>
                  {d.name}
                </option>
              ))}
            </select>
          </div>

          {/* Guided Demo Button */}
          <button
            onClick={onOpenDemo}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.3), rgba(6, 182, 212, 0.3))',
              border: '1px solid rgba(99, 102, 241, 0.5)',
              color: '#38bdf8',
              padding: '0.5rem 0.9rem',
              borderRadius: '8px',
              fontWeight: 600,
              fontSize: '0.85rem'
            }}
          >
            <Sparkles size={16} />
            9-Step Guided Demo
          </button>

          {/* Reset State Button */}
          <button
            onClick={onResetState}
            title="Reset Digital Twin to clean approved baseline state"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              background: 'rgba(30, 41, 59, 0.6)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-muted)',
              padding: '0.5rem 0.75rem',
              borderRadius: '8px',
              fontSize: '0.85rem'
            }}
          >
            <RotateCcw size={15} />
            Reset State
          </button>
        </div>

      </div>

      {/* Domain Subheader banner */}
      <div style={{
        marginTop: '0.75rem',
        paddingTop: '0.75rem',
        borderTop: '1px solid var(--border-subtle)',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        fontSize: '0.82rem',
        color: 'var(--text-muted)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>Active Domain Scope:</span>
          <span style={{ color: '#06b6d4', fontWeight: 600 }}>{activeDomainInfo.name}</span>
          <span>•</span>
          <span>{activeDomainInfo.description}</span>
        </div>

        {twinState && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: '#10b981', boxShadow: '0 0 8px #10b981' }} />
            <span style={{ fontSize: '0.75rem', color: '#10b981', fontWeight: 600 }}>TWIN SYNCHRONIZED</span>
            <span style={{ fontSize: '0.75rem', color: '#64748b' }}>({twinState.twin_id})</span>
          </div>
        )}
      </div>
    </header>
  );
}
