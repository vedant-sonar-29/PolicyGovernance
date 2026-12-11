const API_BASE = '/api';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchDomains() {
  const res = await fetch(`${API_BASE}/domains`);
  return res.json();
}

export async function fetchPolicies(domain) {
  const res = await fetch(`${API_BASE}/policies?domain=${domain}`);
  return res.json();
}

export async function savePolicy(policy) {
  const res = await fetch(`${API_BASE}/policies`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(policy)
  });
  return res.json();
}

export async function fetchModels(domain) {
  const res = await fetch(`${API_BASE}/models?domain=${domain}`);
  return res.json();
}

export async function fetchDigitalTwin(domain) {
  const res = await fetch(`${API_BASE}/digital-twin?domain=${domain}`);
  return res.json();
}

// NOTE: GET /api/drift and GET /api/risk are available backend endpoints
// for external monitoring integration. Not consumed by the dashboard UI.

export async function analyzePrompt(payload) {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function inspectGovernance(payload) {
  const res = await fetch(`${API_BASE}/governance/inspect`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function fetchDriftStatus(domain) {
  const res = await fetch(`${API_BASE}/drift/status?domain=${domain}`);
  return res.json();
}

export async function runSimulation(config) {
  const res = await fetch(`${API_BASE}/simulate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config)
  });
  return res.json();
}

export async function fetchAuditLogs(params = {}) {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/audit?${query}`);
  return res.json();
}

export async function fetchBenchmarks(domain) {
  const res = await fetch(`${API_BASE}/benchmarks?domain=${domain}`);
  return res.json();
}

export async function runBenchmarkEvaluation(domain) {
  const res = await fetch(`${API_BASE}/evaluation/run-benchmark?domain=${domain}`, {
    method: 'POST'
  });
  return res.json();
}

export async function resetDemoState(domain) {
  const res = await fetch(`${API_BASE}/demo/reset${domain ? `?domain=${domain}` : ''}`, {
    method: 'POST'
  });
  return res.json();
}

