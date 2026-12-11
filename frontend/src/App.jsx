import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import PlaygroundInspector from './components/PlaygroundInspector';
import TwinDriftAnalytics from './components/TwinDriftAnalytics';
import AuditBenchmarks from './components/AuditBenchmarks';
import WhatIfSimulationWorkbench from './components/WhatIfSimulationWorkbench';
import PolicyStudio from './components/PolicyStudio';
import GuidedDemoModal from './components/GuidedDemoModal';
import { 
  fetchDomains, 
  fetchPolicies, 
  fetchDigitalTwin, 
  resetDemoState 
} from './api/client';
import { 
  Terminal, 
  TrendingUp, 
  Scale, 
  FlaskConical, 
  ShieldCheck, 
  Info 
} from 'lucide-react';

export default function App() {
  const [domains, setDomains] = useState([]);
  const [currentDomain, setCurrentDomain] = useState('corporate');
  const [policies, setPolicies] = useState([]);
  const [twinState, setTwinState] = useState(null);
  const [activeTab, setActiveTab] = useState('playground'); // playground, analytics, benchmarks, simulate, policies
  const [isDemoOpen, setIsDemoOpen] = useState(false);
  const [notification, setNotification] = useState('');

  // Initial load
  useEffect(() => {
    const init = async () => {
      try {
        const domList = await fetchDomains();
        setDomains(domList);
        await reloadDomainData(currentDomain);
      } catch (err) {
        console.error('Initialization error:', err);
      }
    };
    init();
  }, []);

  const reloadDomainData = async (domainId) => {
    try {
      const [polList, twin] = await Promise.all([
        fetchPolicies(domainId),
        fetchDigitalTwin(domainId)
      ]);
      setPolicies(polList);
      setTwinState(twin);
    } catch (err) {
      console.error('Error reloading domain data', err);
    }
  };

  const handleSelectDomain = (domainId) => {
    setCurrentDomain(domainId);
    reloadDomainData(domainId);
    showNotice(`Switched governance domain to ${domainId.toUpperCase()}`);
  };

  const handleResetState = async () => {
    try {
      await resetDemoState(currentDomain);
      await reloadDomainData(currentDomain);
      showNotice(`Digital Twin reset to clean approved baseline for ${currentDomain.toUpperCase()}`);
    } catch (err) {
      console.error('Reset failed', err);
    }
  };

  const handleTelemetryUpdate = async () => {
    const twin = await fetchDigitalTwin(currentDomain);
    setTwinState(twin);
  };

  const showNotice = (msg) => {
    setNotification(msg);
    setTimeout(() => setNotification(''), 3500);
  };

  const TABS = [
    { id: 'playground', label: 'Playground / Live Inspector', icon: Terminal, primary: true },
    { id: 'analytics', label: 'Twin & Drift Analytics', icon: TrendingUp, primary: true },
    { id: 'benchmarks', label: 'Audit & Benchmarks', icon: Scale, primary: true },
    { id: 'simulate', label: 'What-If Simulation Sandbox', icon: FlaskConical, primary: false },
    { id: 'policies', label: `Policy Studio (${policies.length})`, icon: ShieldCheck, primary: false }
  ];

  return (
    <div className="app-container">
      
      {/* Header */}
      <Header
        domains={domains}
        currentDomain={currentDomain}
        onSelectDomain={handleSelectDomain}
        onOpenDemo={() => setIsDemoOpen(true)}
        onResetState={handleResetState}
        twinState={twinState}
      />

      {/* Notification Toast */}
      {notification && (
        <div style={{
          background: 'rgba(6, 182, 212, 0.1)',
          border: '1px solid #06b6d4',
          color: '#0369a1',
          padding: '0.6rem 1rem',
          borderRadius: '8px',
          marginBottom: '1rem',
          fontSize: '0.85rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          boxShadow: '0 4px 12px rgba(6, 182, 212, 0.2)'
        }}>
          <Info size={16} />
          <span>{notification}</span>
        </div>
      )}

      {/* Navigation Tabs Bar */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        borderBottom: '1px solid var(--border-subtle)',
        paddingBottom: '0.75rem',
        marginBottom: '1.5rem',
        overflowX: 'auto',
        gap: '0.75rem'
      }}>
        {/* Core 3 Tabs */}
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          {TABS.filter(t => t.primary).map(tab => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  background: isActive ? 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.15))' : 'var(--bg-secondary)',
                  border: `1px solid ${isActive ? '#6366f1' : 'var(--border-subtle)'}`,
                  color: isActive ? '#6366f1' : 'var(--text-muted)',
                  padding: '0.65rem 1.15rem',
                  borderRadius: '8px',
                  fontSize: '0.88rem',
                  fontWeight: isActive ? 700 : 500,
                  whiteSpace: 'nowrap',
                  boxShadow: isActive ? '0 2px 8px rgba(99, 102, 241, 0.15)' : 'none',
                  transition: 'all 0.15s ease'
                }}
              >
                <Icon size={17} color={isActive ? '#6366f1' : 'var(--text-muted)'} />
                {tab.label}
              </button>
            );
          })}
        </div>

        {/* Secondary Extended Tools */}
        <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginRight: '0.2rem' }}>
            Extended Tools:
          </span>
          {TABS.filter(t => !t.primary).map(tab => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  background: isActive ? 'rgba(99, 102, 241, 0.1)' : 'transparent',
                  border: `1px solid ${isActive ? 'var(--border-accent)' : 'var(--border-subtle)'}`,
                  color: isActive ? 'var(--accent-indigo)' : 'var(--text-muted)',
                  padding: '0.45rem 0.85rem',
                  borderRadius: '6px',
                  fontSize: '0.8rem',
                  fontWeight: isActive ? 600 : 500,
                  whiteSpace: 'nowrap',
                  transition: 'all 0.15s ease'
                }}
              >
                <Icon size={14} />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Active Tab View */}

      {/* Tab 1: Playground / Live Inspector */}
      {activeTab === 'playground' && (
        <PlaygroundInspector
          currentDomain={currentDomain}
          onSelectDomain={handleSelectDomain}
          onInspectionComplete={handleTelemetryUpdate}
        />
      )}

      {/* Tab 2: Twin & Drift Analytics */}
      {activeTab === 'analytics' && (
        <TwinDriftAnalytics
          currentDomain={currentDomain}
          twinState={twinState}
          onRefreshTwin={handleTelemetryUpdate}
        />
      )}

      {/* Tab 3: Audit & Benchmarks */}
      {activeTab === 'benchmarks' && (
        <AuditBenchmarks
          currentDomain={currentDomain}
        />
      )}

      {/* Extended Tool 1: What-If Simulation Sandbox */}
      {activeTab === 'simulate' && (
        <WhatIfSimulationWorkbench
          currentDomain={currentDomain}
          twinState={twinState}
          onSimulationRun={handleTelemetryUpdate}
        />
      )}

      {/* Extended Tool 2: Policy Studio */}
      {activeTab === 'policies' && (
        <PolicyStudio
          policies={policies}
          currentDomain={currentDomain}
          onRefreshPolicies={() => reloadDomainData(currentDomain)}
        />
      )}

      {/* Interactive Guided Demonstration Modal */}
      <GuidedDemoModal
        isOpen={isDemoOpen}
        onClose={() => setIsDemoOpen(false)}
        onSelectDomain={handleSelectDomain}
        onRunDemoStep={() => {}}
      />

    </div>
  );
}
