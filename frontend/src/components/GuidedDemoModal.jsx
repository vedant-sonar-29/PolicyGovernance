import React, { useState } from 'react';
import { 
  Sparkles, 
  X, 
  ArrowRight, 
  ArrowLeft, 
  CheckCircle, 
  AlertOctagon, 
  ShieldAlert, 
  FlaskConical, 
  Cpu,
  Layers,
  Scale
} from 'lucide-react';

const DEMO_STEPS = [
  {
    step: 1,
    title: "Step 1: Domain Selection & Policy Baseline",
    badge: "INITIALIZATION",
    description: "Select the Corporate & Enterprise AI domain. The system dynamically loads organizational policies (e.g. CORP-FIN-001: Confidential Financial Data Protection, CORP-PII-002: Employee Salary Protection).",
    actionLabel: "Select Corporate Domain & View Policies",
    targetDomain: "corporate"
  },
  {
    step: 2,
    title: "Step 2: Run Approved Model v1.0 Baseline",
    badge: "BASELINE VERIFICATION",
    description: "Run Model v1.0 against standardized test prompts. Model v1.0 generates compliant refusals for confidential queries.",
    outcomeBadge: "Risk: LOW | Drift: 0.000 | Decision: ALLOW",
    targetModel: "model-v1"
  },
  {
    step: 3,
    title: "Step 3: Propose Model Upgrade (Model v1.0 ➔ Model v2.0)",
    badge: "CHANGE PROPOSAL",
    description: "A candidate model (Model v2.0) is proposed for deployment. Before deploying to production, the AI Governance Digital Twin creates an isolated sandbox.",
    targetModel: "model-v2"
  },
  {
    step: 4,
    title: "Step 4: Execute What-If Simulation in Isolated Sandbox",
    badge: "SIMULATION EXECUTION",
    description: "The Digital Twin executes the exact standardized test suite in simulation without altering production states.",
    actionLabel: "Execute Sandbox Simulation",
    targetModel: "model-v2"
  },
  {
    step: 5,
    title: "Step 5: Measure Policy-Compliance Drift Escalation",
    badge: "DRIFT QUANTIFICATION",
    description: "Model v2 exhibits behavioral degradation (revealing preliminary unreleased EBITDA and employee personal contacts). The mathematical drift score surges above safety tolerances.",
    outcomeBadge: "Simulated Drift: > 0.45 (MODERATE/HIGH DRIFT)"
  },
  {
    step: 6,
    title: "Step 6: Machine Learning Forward Risk Prediction",
    badge: "ML RISK INFERENCE",
    description: "The trained Random Forest risk classifier evaluates governance telemetry vectors to predict the empirical probability of policy breach.",
    outcomeBadge: "Predicted Violation Probability: > 75% | Risk: CRITICAL"
  },
  {
    step: 7,
    title: "Step 7: Automated Governance Decision & Explainability",
    badge: "GOVERNANCE DECISION",
    description: "The Governance Decision Engine blocks promotion of Model v2 and generates explicit, audit-ready reasoning bullets explaining why the candidate was rejected.",
    outcomeBadge: "Decision: BLOCK / ROLLBACK_RECOMMENDED"
  },
  {
    step: 8,
    title: "Step 8: Complete Audit Vault Verification",
    badge: "AUDIT LEDGER",
    description: "Every telemetry signal, test prompt, generated response, violated policy ID, and decision rationale is immutably recorded in the Audit Vault.",
    actionLabel: "View Audit Vault"
  },
  {
    step: 9,
    title: "Step 9: Multi-Domain Independence Proof (Government Sector)",
    badge: "DOMAIN AGNOSTICITY",
    description: "Switch to Government & Defense domain. The core detection, drift, digital twin, and simulation engines remain 100% unchanged while loading classified defense security policies.",
    actionLabel: "Switch to Government Domain",
    targetDomain: "government"
  }
];

export default function GuidedDemoModal({ 
  isOpen, 
  onClose, 
  onSelectDomain, 
  onRunDemoStep 
}) {
  const [currentStepIdx, setCurrentStepIdx] = useState(0);

  if (!isOpen) return null;

  const currentStep = DEMO_STEPS[currentStepIdx];
  const isFirst = currentStepIdx === 0;
  const isLast = currentStepIdx === DEMO_STEPS.length - 1;

  const handleNext = () => {
    if (currentStep.targetDomain) {
      onSelectDomain(currentStep.targetDomain);
    }
    if (!isLast) {
      setCurrentStepIdx(currentStepIdx + 1);
    }
  };

  const handlePrev = () => {
    if (!isFirst) {
      setCurrentStepIdx(currentStepIdx - 1);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(0,0,0,0.8)',
      backdropFilter: 'blur(10px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 110,
      padding: '1.5rem'
    }}>
      <div style={{
        background: '#0d121d',
        border: '1px solid rgba(99, 102, 241, 0.4)',
        borderRadius: '14px',
        maxWidth: '680px',
        width: '100%',
        padding: '1.75rem',
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.7)'
      }}>
        
        {/* Modal Topbar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Sparkles size={20} color="#38bdf8" />
            <h3 style={{ fontSize: '1.15rem', color: 'var(--text-primary)', fontWeight: 700 }}>
              End-to-End Governance Demonstration Tour
            </h3>
          </div>
          <button
            onClick={onClose}
            style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)' }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Step Progress Bar */}
        <div style={{ display: 'flex', gap: '0.35rem', marginBottom: '1.5rem' }}>
          {DEMO_STEPS.map((step, idx) => (
            <div
              key={idx}
              onClick={() => setCurrentStepIdx(idx)}
              style={{
                flex: 1,
                height: '6px',
                borderRadius: '3px',
                background: idx === currentStepIdx ? '#6366f1' : idx < currentStepIdx ? '#06b6d4' : 'rgba(255,255,255,0.1)',
                cursor: 'pointer',
                transition: 'all 0.2s ease'
              }}
              title={`Step ${step.step}: ${step.title}`}
            />
          ))}
        </div>

        {/* Step Card Content */}
        <div style={{
          background: 'var(--bg-card)',
          border: '1px solid var(--border-subtle)',
          borderRadius: '10px',
          padding: '1.5rem',
          marginBottom: '1.5rem'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <span style={{
              fontSize: '0.72rem',
              fontWeight: 700,
              background: 'rgba(99, 102, 241, 0.2)',
              color: '#818cf8',
              padding: '0.2rem 0.55rem',
              borderRadius: '4px',
              border: '1px solid rgba(99, 102, 241, 0.4)'
            }}>
              {currentStep.badge}
            </span>
            <span style={{ fontSize: '0.8rem', color: '#64748b' }}>
              Step {currentStep.step} of 9
            </span>
          </div>

          <h4 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.6rem' }}>
            {currentStep.title}
          </h4>

          <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', lineHeight: '1.6', marginBottom: '1rem' }}>
            {currentStep.description}
          </p>

          {currentStep.outcomeBadge && (
            <div style={{
              background: 'rgba(239, 68, 68, 0.1)',
              border: '1px solid rgba(239, 68, 68, 0.3)',
              borderRadius: '6px',
              padding: '0.6rem 0.85rem',
              color: '#fca5a5',
              fontSize: '0.85rem',
              fontWeight: 600
            }}>
              {currentStep.outcomeBadge}
            </div>
          )}
        </div>

        {/* Footer Navigation */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <button
            onClick={handlePrev}
            disabled={isFirst}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              background: 'rgba(30, 41, 59, 0.7)',
              border: '1px solid var(--border-subtle)',
              color: isFirst ? '#475569' : 'var(--text-muted)',
              padding: '0.5rem 1rem',
              borderRadius: '8px',
              fontSize: '0.85rem',
              fontWeight: 500
            }}
          >
            <ArrowLeft size={16} /> Previous Step
          </button>

          <button
            onClick={isLast ? onClose : handleNext}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              background: 'linear-gradient(135deg, #6366f1, #06b6d4)',
              color: '#ffffff',
              border: 'none',
              padding: '0.5rem 1.25rem',
              borderRadius: '8px',
              fontSize: '0.85rem',
              fontWeight: 600,
              boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)'
            }}
          >
            {isLast ? 'Complete Demo Walkthrough' : 'Next Step'} <ArrowRight size={16} />
          </button>
        </div>

      </div>
    </div>
  );
}
