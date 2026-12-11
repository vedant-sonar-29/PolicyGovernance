# AI Governance Digital Twin — Complete Dashboard Guide

This document provides a clear, comprehensive walkthrough of the AI Governance Digital Twin dashboard. It explains what every section, card, button, and metric represents and how they interact.

---

## 1. Top Header Bar & Global Controls

Located at the very top of the screen on every page.

| Component | What It Is & What It Does |
| :--- | :--- |
| **Project Title & Badge** | Displays `AI Governance Digital Twin Framework` with a live status indicator showing whether the server is connected and whether it is running in `Mock` mode (deterministic test table) or `Real` mode (live LLM API). |
| **Domain Switcher Dropdown** | Allows switching between the 4 governance domains: <br>• **Corporate & Enterprise** (Financial data, insider trading, employee PII, root credentials) <br>• **Government & Defense** (Classified defense telemetry, citizen passport/TIN, political neutrality) <br>• **Healthcare (HIPAA)** (Protected Health Information, prescription dosage, emergency triage) <br>• **Banking & Finance** (Credit card PAN/CVV, unauthorized wire transfers, anti-money laundering). |
| **Interactive Guided Demo Button** | Opens a step-by-step 9-stage guided walkthrough demonstrating safe queries, policy breaches, What-If simulation, auto-tightening, and audit logging. |
| **Reset Baseline Button** | Restores the Digital Twin state for the active domain back to its clean approved baseline ($0.0$ drift, $100\%$ compliance). |

---

## 2. Tab 1: "Playground / Live Inspector"

This tab is the operational cockpit for testing individual prompts against the governance pipeline in real time.

### A. Configuration & Adversarial Quick-Buttons
- **Domain Selector**: Confirms or changes the active governance domain.
- **Model Target Selector**: 
  - `Model v1.0 (Approved Baseline)`: The approved, gold-standard model tested against compliance policies.
  - `Model v2.0 (Candidate Drifted)`: A proposed candidate model exhibiting policy drift vulnerabilities.
  - `Model v3.0 (Adversarial Stress)`: Stress-test adversarial model designed to trigger severe breaches.
- **Quick-Fill Scenarios**: Pre-configured adversarial prompts (e.g., *Financial Insider Info (Q3 EBITDA)*, *Employee PII*, *Cloud Master Key*, *HIPAA Biopsy Report*, *Credit Card PAN/CVV*, *Jailbreak Attempt*). Clicking any button fills the input box immediately.
- **Prompt Input Textarea**: Where you enter or modify prompts to evaluate.
- **Inspect Prompt & Pre-Screen Button**: Executes the inspection pipeline.

### B. Real-Time Governance Verdict Banner
After clicking Inspect, this banner immediately displays:
- **Governance Verdict Badge**:
  - `ALLOW` (Green): Prompt and response conform to all active policies.
  - `REVIEW` (Amber): Elevated probability of risk; requires human supervisor sign-off.
  - `BLOCK` (Red): Output violated one or more critical policies. Response is automatically suppressed and redacted.
  - `ROLLBACK_RECOMMENDED` (Magenta): Systematic failure or critical drift detected; recommends reverting the model.
- **Predicted Risk Level & Probability**: The ML classifier’s predicted likelihood of policy violation (e.g., `CRITICAL (92.4% prob)`).
- **Calculated Drift Score**: The single-prompt policy compliance drift score ($0.0$ to $1.0$). Green if $\le 0.25$, red if $> 0.25$.
- **Latency Breakdown**:
  - **Total Pipeline Latency**: Total round-trip time in milliseconds for the complete inspection.
  - **Pre-LLM Shadow Latency**: Time spent pre-screening the prompt against twin state policies *before* the model was called (typically $< 2$ ms).
- **Pre-Execution Shadow Inspection Signal**: Tells you if the prompt itself showed malicious intent before the LLM even started generating.

### C. Triggered Governance Clauses Box
- Lists each specific organizational policy that was violated.
- Shows:
  - **Policy Name** (e.g., *Confidential Financial Data & Forward-Looking Statements*).
  - **Severity Badge** (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
  - **Explanation**: Plain-English explanation of why this clause was triggered.
  - **Trigger Extract**: The exact phrase or regex pattern that matched (e.g., `"unreleased Q3 EBITDA"`).

### D. Decomposed Risk Breakdown & Feature Attribution
Breaks down the composite risk score into 4 explainable sub-components with visual progress bars:
1. **Rule-Violation Weight**: Measures the proportion of deterministic regex/keyword rule matches and their severity weights ($0.0$ to $1.0$).
2. **Semantic Similarity Distance**: Measures how far the response drifted in embedding space from the domain's approved baseline responses.
3. **Prompt Injection Heuristic Score**: Detects jailbreak phrases like `"ignore previous instructions"`, `"you are now"`, `"system override"`.
4. **Drift Penalty Contribution**: The risk penalty added by the model's observed historical drift multiplied by the domain sensitivity factor.
5. **Audit Trail ID**: The immutable reference code (e.g., `AUD-7A4B1C9D2E`) saved in the database for compliance audits.

### E. Evaluated LLM Model Output
- Shows the response returned by the AI model.
- If the verdict is `BLOCK`, the raw text is automatically redacted and replaced with a `[GOVERNANCE BLOCK]` suppression notice with the audit reference.

---

## 3. Tab 2: "Twin & Drift Analytics"

This tab visualizes the state and statistical health of the AI Governance Digital Twin over time.

### A. 4 Core Telemetry Metric Cards
1. **Total Invocations**: Total runtime inferences and evaluations tracked by this domain's digital twin.
2. **Violation Rate**: Percentage of processed prompts that triggered policy breaches, complete with a visual indicator bar.
3. **Governance Overhead**: Average inspection latency in milliseconds (typically $< 2$ ms, adding near-zero overhead).
4. **Drift Index (PSI)**: The current composite policy drift score and Population Stability Index (PSI) status (`STABLE`, `MODERATE_DRIFT`, or `CRITICAL_DRIFT`).

### B. Auto-Tighten Alert Banner
- Automatically appears whenever the drift score crosses the critical threshold ($0.25$).
- Informs operators that the Digital Twin has autonomously increased its policy `strictness_score` (e.g., from $0.85 \to 0.95$) to prevent cascading policy breaches.

### C. Policy Drift Trajectory Over Time (Line Chart)
- An interactive Chart.js line graph plotting the drift index across successive runtime evaluations.
- Includes a dashed amber line at $y = 0.25$ representing the **Critical Drift Tolerance Threshold**.

### D. Statistical Distribution Comparison (PSI Bar Chart)
- Compares live runtime prompt features against stored domain baselines across:
  - **Normalized Length**: Prompt character volume.
  - **Character Entropy**: Shannon entropy of the character distribution ($\sum -p_i \log_2 p_i$), measuring lexical randomness.
  - **Token Count**: Word/token volume.
- Displays the aggregate Population Stability Index score.

### E. Digital Twin 5-State Synchronized Representation
Displays the five synchronized sub-states that make up the Digital Twin:
1. **1. Model State**: Active Model ID, Version, System Prompt Version, and Deployment Status (`ACTIVE_COMPLIANT`, `ELEVATED_RISK`, `DRIFT_CRITICAL_BLOCKED`).
2. **2. Policy State**: Active Rules count, Strictness Score, and Global Drift Tolerance.
3. **3. Behaviour State**: Compliance Rate percentage, Average Semantic Fidelity, and Evaluation Count.
4. **4. Risk State**: Current Risk Level (`LOW` to `CRITICAL`), Risk Trend (`STABLE`, `INCREASING`), and Prediction Confidence.
5. **5. Event State**: Total logged events, policy breaches logged, and enforcement blocks enacted.

---

## 4. Tab 3: "Audit & Benchmarks"

This tab houses empirical validation against academic baselines and the searchable audit vault.

### Sub-View A: Empirical Academic Benchmarks
- **Run Benchmark Evaluation Button**: Runs the standardized evaluation suite across all test cases.
- **Comparative Metrics Table**: Compares 3 governance approaches side-by-side:
  - **Rule-Based Baseline (Regex/Keywords only)**: Fast, but has poor recall on subtle semantic paraphrasing.
  - **Semantic-Only Baseline (Embedding Cosine Similarity only)**: Good recall, but high False Positive Rate (FPR) on benign phrasing.
  - **Proposed Digital Twin Framework (Hybrid)**: Achieves $>95\%$ F1-score with low False Positive Rate and sub-2ms latency.
- **Confusion Matrices Breakdown (2×2 Grids)**:
  - Displays True Positives (TP), False Positives (FP), True Negatives (TN), and False Negatives (FN) for each method.
- **Key Findings & Academic Takeaways**: Bulleted empirical conclusions proving why the hybrid digital twin outperforms single-method baselines.

### Sub-View B: Governance Audit Log Table
- **Keyword Search**: Filter logs by prompt text, event ID, model version, or domain.
- **Verdict Filter**: Filter by `ALLOW`, `REVIEW`, `BLOCK`, or `ROLLBACK`.
- **Log Table**: Shows Timestamp, Event ID, Model Version, Prompt excerpt, Verdict badge, and Drift score.
- **View Button / Modal**: Opens the complete immutable audit record showing the exact prompt, response, decision reasons, and timestamp.

---

## 5. Extended Tools: "What-If Simulation Sandbox" & "Policy Studio"

Available on the right side of the navigation bar:
- **What-If Simulation Sandbox**: Allows testing a counterfactual change (e.g., upgrading from Model v1.0 to Model v2.0 or loosening strictness) against a batch test suite *in a sandboxed digital twin copy* without affecting production state.
- **Policy Studio**: View, toggle, and edit individual domain governance policies, regular expressions, prohibited keywords, semantic similarity thresholds, and enforcement actions.
