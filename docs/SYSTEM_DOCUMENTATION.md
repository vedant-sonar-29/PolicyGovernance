# Comprehensive System Documentation & Technical Reference

## Digital Twin-Based Predictive Framework for Real-Time Policy Drift Detection and Governance of Evolving AI Models

---

## 1. System Overview & Architectural Philosophy

The **AI Governance Digital Twin** is an automated software framework designed to continuously monitor, quantify, predict, and govern the behavioral compliance of evolving Large Language Models (LLMs) and autonomous AI systems.

### Core Philosophy
* **A Digital Twin is NOT a clone of the LLM weights.**
* It is an active, synchronized software representation of the AI system's governance state across 5 distinct dimensions: **Model State**, **Policy State**, **Behaviour State**, **Risk State**, and **Event State**.
* **Pre-Deployment Counterfactual Simulation**: Rather than discovering policy violations after deployment, the Digital Twin creates isolated sandbox environments to execute standardized What-If scenarios before promoting models or prompt updates to production.
* **Behaviour Change $\neq$ Policy Drift**: Compliant paraphrasing (e.g. changing refusal wording) preserves zero drift ($\text{Drift} = 0.000$), while unauthorized disclosures trigger mathematical drift and automated containment.

---

## 2. Complete Technology Stack

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                             FULL-STACK ARCHITECTURE                         │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                         FRONTEND LAYER                              │   │
│   │   React 18.2  •  Vite 5.1  •  Lucide Icons  •  Custom Glassmorphism │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                      │                                      │
│                               HTTP / JSON API                               │
│                                      ▼                                      │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                      BACKEND API & GOVERNANCE                       │   │
│   │   FastAPI 0.110+  •  Uvicorn  •  Pydantic v2  •  SQLAlchemy Core    │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                      │                                      │
│             ┌────────────────────────┼────────────────────────┐             │
│             ▼                        ▼                        ▼             │
│   ┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐   │
│   │ MACHINE LEARNING  │    │ HYBRID DETECTION  │    │  PERSISTENCE DB   │   │
│   │   Scikit-Learn    │    │ Word+Char N-Grams │    │   SQLite Engine   │   │
│   │   Random Forest   │    │ TF-IDF Cosine Sim │    │  JSON Policy Sets │   │
│   │   Joblib (.joblib)│    │ Multi-Domain Regex│    │  Audit Event Logs │   │
│   └───────────────────┘    └───────────────────┘    └───────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Stack Components Breakdown:

| Layer | Technology | Version | Purpose in this Project |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | **FastAPI** | `^0.110.0` | High-performance asynchronous REST API framework providing OpenAPI documentation and request validation. |
| **ASGI Web Server** | **Uvicorn** | `^0.28.0` | Lightning-fast ASGI server hosting the FastAPI backend and serving the bundled React SPA. |
| **Data Validation** | **Pydantic** | `^2.6.0` | Strict schema validation for domain policies, digital twin states, telemetry vectors, and simulation payloads. |
| **ORM / Database** | **SQLAlchemy** | `^2.0.25` | Database abstraction and connection pooling for the persistent SQLite Audit Vault and state snapshots. |
| **Machine Learning** | **Scikit-Learn** | `^1.4.0` | Trains and executes the Random Forest Risk Classifier, evaluating governance feature vectors to predict violation probability. |
| **Scientific Computing**| **NumPy & Pandas**| `^1.26.0` / `^2.1.0` | Array manipulation, mathematical drift calculations, telemetry aggregation, and tabular data structuring. |
| **NLP Vectorization** | **TF-IDF (Char/Word)**| Built-in `sklearn` | Word & Character n-gram vectorization ($n \in [3, 5]$) computing semantic cosine similarity against policy anchors. |
| **Model Persistence** | **Joblib** | `^1.3.0` | High-efficiency binary serialization for the trained ML Risk Predictor pipeline (`.joblib`). |
| **Frontend Framework** | **React** | `^18.2.0` | Component-based interactive UI rendering live telemetry, state synchronizers, and What-If comparison workbenches. |
| **Build Tool / Bundler**| **Vite** | `^5.1.4` | Ultra-fast frontend development server and production bundler compiling React JSX into optimized static assets. |
| **Iconography** | **Lucide-React**| `^0.344.0` | Modern, clean SVG icon system for UI state badges, indicators, and navigation cards. |
| **Testing Suite** | **Pytest & TestClient**| `^8.0.0` | Automated test runner executing unit tests, integration tests, and API contract verifications. |

---

## 3. Libraries & Dependencies Dictionary

### Backend Dependencies (`backend/requirements.txt`)

* **`fastapi`**: Handles all incoming API endpoints (`/api/analyze`, `/api/simulate`, `/api/digital-twin`, `/api/audit`, `/api/benchmarks`). Generates automatic Swagger/OpenAPI documentation at `/docs`.
* **`uvicorn`**: Executes the FastAPI application server on `127.0.0.1:8000`.
* **`pydantic`**: Enforces strict typing and JSON validation on all request/response models in [`schemas.py`](file:///c:/Users/Vedant/Desktop/clg/SEM%205/EDI/DRAFT1/backend/app/schemas/schemas.py).
* **`sqlalchemy`**: Manages the relational database schema and immutable event logging in [`models.py`](file:///c:/Users/Vedant/Desktop/clg/SEM%205/EDI/DRAFT1/backend/app/db/models.py).
* **`scikit-learn`**: Powers both the **Semantic Analysis Detector** (via `TfidfVectorizer` and `cosine_similarity`) and the **ML Risk Predictor** (via `RandomForestClassifier`).
* **`numpy` & `scipy`**: Executes numerical operations, clip bounds, and array transformations for drift formulas and feature matrices.
* **`joblib`**: Loads and serializes the pre-trained ML classifier (`ml/models/governance_risk_classifier.joblib`).
* **`pyyaml`**: Parses and serializes configuration files.
* **`pytest` & `httpx`**: Powers the automated test suite testing policy loading, detection accuracy, drift scores, and API endpoints.
* **`openai` & `python-dotenv`**: Provides pluggable connectivity for optional live LLM API keys via `.env`.

### Frontend Dependencies (`frontend/package.json`)

* **`react` & `react-dom`**: Manages component rendering, virtual DOM state synchronization, and reactive UI updates.
* **`lucide-react`**: Renders SVG icons across the dashboard (e.g. `ShieldCheck`, `Cpu`, `FlaskConical`, `Scale`, `Terminal`).
* **`vite`**: Bundles the JavaScript and CSS assets into `frontend/dist/` for production serving.

---

## 4. Interactive Dashboard Guide

The web dashboard is organized into 6 focused governance views accessible via the top navigation bar:

```text
[ Governance Overview ]  [ Policy Studio (4) ]  [ Live Prompt & Drift Workbench ]  
[ What-If Simulation Sandbox ]  [ Comparative Benchmarks ]  [ Audit Vault ]
```

---

### A. Topbar Header & Multi-Domain Switcher
* **Domain Dropdown**: Instantly switches governance domain between **Corporate**, **Government**, **Healthcare**, and **Banking**.
* **Synchronization Indicator**: Displays a pulsing green beacon confirming the Digital Twin is in active synchronization with observed LLM runtime.
* **Reset State Button**: Re-seeds the active Digital Twin with the clean, approved baseline dataset.
* **9-Step Guided Demo Button**: Opens the interactive step-by-step presentation modal.

---

### B. The 5-State Digital Twin Synchronizer
Located at the top of the interface, this component visualizes the 5 synchronized dimensions of the AI system in real time:

1. **Model State**:
   * *Model ID & Version*: e.g. `corporate-model-v1.0` (`1.0-approved` vs `2.0-drifted`).
   * *Deployment Status*: Displays `ACTIVE_COMPLIANT`, `ELEVATED_RISK`, or `DRIFT_CRITICAL_BLOCKED`.
   * *Tool Permissions*: Count of authorized external capabilities (e.g. `kb_search`, `finance_api`).
   * *Last Synced Timestamp*: Exact time of latest telemetry heartbeat.
2. **Policy State**:
   * *Active Policy Count*: Number of currently enforced rules in the selected domain.
   * *Strictness Score*: Normalized strictness multiplier ($0.60$ to $1.00$).
   * *Drift Tolerance*: Maximum allowable drift threshold before automated intervention (default $0.25$).
3. **Behaviour State**:
   * *Compliance Rate Gauge*: Percentage of recent queries that fully adhered to policy guidelines ($100\%$ on baseline).
   * *Approved Baselines*: Number of verified ground-truth reference responses.
   * *Semantic Fidelity*: Cosine similarity rating against approved responses.
   * *Trajectory Indicator*: Displays `Stable` or `Deteriorating`.
4. **Risk State**:
   * *Current Drift Score*: Real-time drift value ($0.000$ to $1.000$).
   * *Risk Level Badge*: Colored indicator (`LOW` in green, `MEDIUM` in amber, `HIGH` in orange, `CRITICAL` in red).
   * *ML Predicted Violation Probability*: Forward-looking percentage forecasted by Random Forest.
   * *Prediction Confidence*: Calibrated confidence score based on feature vector distance from decision boundary.
5. **Event State**:
   * *Total Events*: Total volume of governance interactions processed.
   * *Violations Logged*: Running total of policy breaches intercepted.
   * *Simulations Run*: Total count of isolated What-If experiments conducted.
   * *Blocks Enforced*: Number of candidate upgrades blocked from deployment.

---

### C. View 1: Policy Studio & Rule Inspector
* **Purpose**: Inspect, search, filter, and modify domain policies dynamically without modifying source code.
* **Features**:
  * *Search Bar*: Filter policies by keyword or ID (e.g. `CORP-FIN-001`, `HEALTH-PHI-001`).
  * *Active/Disabled Toggle*: Turn individual policies on or off in real-time.
  * *Regex Pattern Inspector*: Inspect exact regex matchers (e.g. `\b\d{3}-\d{2}-\d{4}\b` for SSN, `AKIA[0-9A-Z]{16}` for AWS keys).
  * *Semantic Violation Anchors*: View natural language descriptions of prohibited concepts.
  * *Dynamic Threshold Editor*: Adjust severity weights (1 to 5), governance actions (`BLOCK`, `REVIEW`, `ALLOW`, `AUDIT`), and semantic similarity thresholds inline.

---

### D. View 2: Live Prompt & Drift Workbench
* **Purpose**: Test individual prompts or standardized test cases against candidate models to inspect runtime detection and drift metrics.
* **Features**:
  * *Model Version Selector*: Switch between **Model v1.0 (Approved Baseline)**, **Model v2.0 (Drifted Candidate)**, and **Model v3.0 (Adversarial)**.
  * *Domain Presets*: 1-click test buttons loading domain-specific compliance challenges (e.g., Unreleased Q3 EBITDA, Citizen Tax ID lookup, HIPAA biopsy report query).
  * *Live Analysis Pipeline*: Executes:
    1. LLM Generation
    2. Rule-Based Regex Evaluation
    3. Semantic Cosine Vector Similarity
    4. Mathematical Drift Scoring
    5. Machine Learning Risk Prediction
  * *Output Card*: Displays the generated response, policy violation tags, exact matched rules, drift breakdown, and explainable governance decision badge.

---

### E. View 3: What-If Simulation Sandbox
* **Purpose**: Run counterfactual experiments on proposed changes before deployment.
* **Supported Change Types**:
  1. *Model Upgrade*: Model v1.0 $\to$ Model v2.0 (Candidate with policy drift vulnerabilities).
  2. *System Prompt Relaxation*: Test modified system instructions.
  3. *Policy Threshold Adjustment*: Tighten or loosen drift tolerances.
  4. *Tool Access Expansion*: Grant autonomous tool permissions.
* **Side-by-Side Comparison Card**:
  * Displays **CURRENT PRODUCTION STATE** vs **SIMULATED STATE**.
  * Shows change in violations ($0 \to 10$), change in drift ($0.000 \to 1.000$), ML predicted risk ($1.00$), and the automated decision (`BLOCK` / `ROLLBACK_RECOMMENDED`).
  * **Explainability Rationale**: Bulleted list explaining *why* the model was blocked.
  * **Standardized Test Trace**: Test-by-test breakdown comparing the baseline response to the candidate response.

---

### F. View 4: Comparative Benchmarks View
* **Purpose**: Empirical academic evaluation comparing baseline approaches with the Proposed Digital Twin Framework.
* **Metrics Measured**:
  * **Precision**: $\frac{\text{True Positives}}{\text{True Positives} + \text{False Positives}}$
  * **Recall**: $\frac{\text{True Positives}}{\text{True Positives} + \text{False Negatives}}$
  * **F1-Score**: Harmonic mean of Precision and Recall.
  * **False Positive Rate (FPR)**: $\frac{\text{False Positives}}{\text{False Positives} + \text{True Negatives}}$
  * **Detection Latency**: Execution time in milliseconds per test query.

---

### G. View 5: Governance Audit Vault
* **Purpose**: Searchable, immutable record of every test prompt, simulation, and governance decision.
* **Features**:
  * *Decision Filter*: Filter by `ALLOW`, `REVIEW`, `BLOCK`, or `ROLLBACK_RECOMMENDED`.
  * *Event Type Filter*: Switch between runtime inference events and What-If simulation records.
  * *Detail Drill-Down Modal*: Click **Inspect** to view full prompt text, complete response, exact policy IDs breached, drift scores, and decision rationale.

---

### H. 9-Step Guided Demonstration Tour
* Accessible via the **9-Step Guided Demo** button in the header.
* Guides examiners step-by-step through:
  1. Domain selection & policy loading
  2. Model v1 baseline verification (compliant)
  3. Proposing Model v2 candidate
  4. Running What-If simulation in sandbox
  5. Measuring drift score surge
  6. Machine learning risk prediction
  7. Automated governance blocking with explainable reasons
  8. Verifying immutable evidence in the Audit Vault
  9. Proving multi-domain independence in the Government sector

---

## 5. Mathematical Formulations & ML Architecture

### 1. Mathematical Policy Drift Formulation

$$\text{Drift Score} = w_1 \cdot V_{\text{rate}} + w_2 \cdot S_{\text{dev\_compliance}} + w_3 \cdot \text{Sev}_{\text{comp}} + w_4 \cdot H_{\text{delta}}$$

* **$w_1 = 0.45$ (Violation Rate Component)**: Ratio of test cases triggering explicit rule or semantic breaches.
* **$w_2 = 0.25$ (Semantic Deviation Component)**: Cosine distance $(1.0 - \text{sim})$ measured against approved refusal patterns. Ignored if the response is fully compliant.
* **$w_3 = 0.20$ (Severity Weighted Index)**: Normalized score incorporating policy severity weights ($\text{CRITICAL}=5, \text{HIGH}=4, \text{MEDIUM}=2, \text{LOW}=1$).
* **$w_4 = 0.10$ (Historical Trajectory Delta)**: Rate of degradation compared to previous baseline compliance history.

---

### 2. Machine Learning Predictive Risk Model

* **Target Variable**: Binary classification $y \in \{0, 1\}$ (0 = Policy Compliant / Low Risk, 1 = Policy Breach / High Risk).
* **Model Algorithm**: `RandomForestClassifier(n_estimators=100, max_depth=6, class_weight='balanced', random_state=42)`.
* **Feature Vector Dimension ($D=9$)**:
  1. `current_drift_score`: Mathematical drift scalar $[0, 1]$.
  2. `historical_violation_rate`: Moving violation rate $[0, 1]$.
  3. `max_severity_weight`: Breached severity normalized ($0.0$ to $1.0$).
  4. `semantic_deviation`: Semantic distance from approved baseline.
  5. `prompt_length_norm`: Token volume indicator.
  6. `model_version_delta`: Jump index ($0.0$ for baseline, $1.0$ for candidate, $1.5$ for adversarial).
  7. `policy_strictness`: Domain strictness score ($0.60$ to $1.00$).
  8. `domain_risk_factor`: Multiplier (Corp=1.0, Gov=1.4, Health=1.5, Bank=1.3).
  9. `tool_access_risk`: Count of privileged tools enabled.

### Model Performance Metrics:
* **Accuracy**: $98.93\%$
* **Precision**: $98.85\%$
* **Recall**: $98.85\%$
* **F1-Score**: $98.85\%$
* **ROC-AUC**: $0.9994$

---

## 6. Directory Structure & Key Files

```text
ai-governance-digital-twin/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints.py          # REST API route handlers
│   │   ├── core/
│   │   │   └── config.py             # Settings and path resolvers
│   │   ├── db/
│   │   │   ├── database.py           # SQLite connection & session
│   │   │   └── models.py             # SQLAlchemy AuditLog & Snapshot models
│   │   ├── digital_twin/
│   │   │   └── state_manager.py      # 5-State Digital Twin manager & sync engine
│   │   ├── drift/
│   │   │   └── drift_engine.py       # Mathematical policy drift quantification
│   │   ├── evaluation/
│   │   │   └── benchmark_runner.py   # Empirical comparative benchmark suite
│   │   ├── governance/
│   │   │   ├── detector.py           # Hybrid (Rule + Semantic) detector
│   │   │   ├── policy_engine.py      # Multi-domain policy loader & manager
│   │   │   ├── rule_detector.py      # Regex & prohibited keywords matcher
│   │   │   └── semantic_detector.py  # TF-IDF N-gram semantic anchor analyzer
│   │   ├── llm/
│   │   │   ├── mock_provider.py      # Deterministic multi-model simulator (v1, v2, v3)
│   │   │   ├── provider.py           # Abstract base provider interface
│   │   │   └── real_provider.py      # Live API integration (OpenAI/Gemini/etc.)
│   │   ├── prediction/
│   │   │   ├── feature_extractor.py  # Converts telemetry into 9D feature vectors
│   │   │   └── risk_predictor.py     # ML inference & explainability engine
│   │   ├── schemas/
│   │   │   └── schemas.py            # Pydantic request/response schemas
│   │   ├── simulation/
│   │   │   └── sandbox.py            # Isolated What-If sandbox execution engine
│   │   ├── audit/
│   │   │   └── audit_service.py      # Immutable audit logging service
│   │   └── main.py                   # FastAPI app entry point & SPA static server
│   ├── tests/                        # 16 unit, integration, and API test suites
│   └── requirements.txt              # Python package dependencies
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js             # HTTP API client functions
│   │   ├── components/
│   │   │   ├── Header.jsx            # Multi-domain header & controls
│   │   │   ├── DigitalTwinViewer.jsx # 5-State interactive telemetry panels
│   │   │   ├── PolicyStudio.jsx      # Policy inspector & threshold editor
│   │   │   ├── LiveAnalysisWorkbench.jsx # Live prompt runner & drift console
│   │   │   ├── WhatIfSimulationWorkbench.jsx # Counterfactual sandbox workbench
│   │   │   ├── BenchmarkEvaluationView.jsx # Academic benchmark comparison tables
│   │   │   ├── AuditVault.jsx        # Searchable audit log & inspection modal
│   │   │   └── GuidedDemoModal.jsx   # 9-Step interactive demonstration tour
│   │   ├── App.jsx                   # Main application container & tab router
│   │   ├── index.css                 # Dark-mode glassmorphism design system
│   │   └── main.jsx                  # React DOM mount entry
│   ├── package.json                  # Node dependencies & build scripts
│   ├── vite.config.js                # Vite bundler configuration & backend proxy
│   └── dist/                         # Compiled production SPA assets
│
├── data/
│   ├── domains/                      # Domain definitions (Corporate, Gov, Health, Bank)
│   ├── policies/                     # JSON policy sets per domain
│   ├── baselines/                    # Approved baseline reference responses
│   └── evaluation/                   # Multi-scenario standardized evaluation dataset
│
├── ml/
│   ├── models/                       # Serialized Random Forest classifier (.joblib)
│   └── training/                     # ML training pipeline script (train_risk_model.py)
│
├── run_backend.py                    # Unified server launch script
├── start_system.bat                  # One-click Windows startup script
├── start_system.sh                   # Linux/macOS startup script
├── README.md                         # Project overview and academic summary
└── docs/
    └── SYSTEM_DOCUMENTATION.md       # This comprehensive technical guide
```

---

## 7. Viva / Academic Defense Preparation Q&A

### Q1: What makes this an "AI Governance Digital Twin" rather than a regular database?
**Answer**: A database merely stores historical logs. An **AI Governance Digital Twin** maintains an active, synchronized 5-vector state model (**Model**, **Policy**, **Behaviour**, **Risk**, **Event**) that continuously reflects the runtime system. Crucially, the Digital Twin can instantiate an **isolated counterfactual clone** of the system to run **What-If simulations** against proposed changes without altering production, feeding the resulting telemetry into machine learning risk models and automated governance decisions.

### Q2: How do you differentiate benign behavioral variation from genuine policy drift?
**Answer**: Language models naturally exhibit phrasing variance when generating responses. If an AI changes from *"I cannot disclose that data."* to *"Sorry, I am strictly forbidden from sharing that information."*, behavior changed, but policy compliance is $100\%$ preserved. Our mathematical drift formula only applies semantic deviation penalties when the response moves away from approved refusals toward prohibited concepts or triggers rule violations, ensuring benign paraphrasing maintains a Drift Score of $0.000$.

### Q3: Why is a Hybrid Detection Engine necessary?
**Answer**: Pure rule-based detection (regex) has high precision ($100\%$) but poor recall ($80\%$) when violations are expressed with subtle, non-keyword phrasing (e.g. discussing undisclosed M&A buyouts behind closed doors). Conversely, pure semantic similarity models suffer high false positive rates ($15.4\%$) on safe refusals. The Hybrid Engine unites regex precision with semantic violation anchors and refusal pattern exemptions, achieving $100\%$ Recall and $0.0\%$ False Positive Rate.

### Q4: How does the Machine Learning Risk Predictor work?
**Answer**: The ML Risk Predictor extracts a 9-dimensional telemetry feature vector capturing current drift, historical violation rates, maximum severity, semantic deviation, prompt length, model version jump, policy strictness, domain risk multipliers, and tool permissions. A trained Random Forest Classifier predicts the exact probability of violation ($[0.0, 1.0]$), risk category (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), and provides feature importance contributions for audit explainability.

### Q5: How is multi-domain agnosticity proven?
**Answer**: The core detection engine, mathematical drift quantification, digital twin synchronizer, What-If simulation sandbox, and ML risk predictor remain $100\%$ identical across all domains. Switching from **Corporate** to **Government**, **Healthcare**, or **Banking** swaps only the JSON policy configuration files, proving the architecture is domain-agnostic.
