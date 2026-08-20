# AgentGuard
**AI Agent Reliability, Continuous Verification & Safety Testing Platform**
*Addressing Problem Statement 4: AI Agent Evaluation and Reliability Engine*

AgentGuard is a continuous integration and safety verification platform for evaluating autonomous AI customer support agents against critical failure modes, prompt injection attacks, unauthorized destructive actions, and hallucinations.

---

## 🎯 Key Features & Problem Statement 4 Alignment

| PS4 Requirement | AgentGuard Implementation |
| :--- | :--- |
| **Scenario Generation Engine** | Synthesizes realistic, edge-case, and adversarial test scenarios at scale across 4 domains (`generator.py`). |
| **Sandboxed Execution Harness** | Isolates runs and records complete audit traces (`TraceManager`) for deterministic verification and replay. |
| **Failure Mode Classifier** | Categorizes failed executions into actionable taxonomies (`UNAUTHORIZED_DESTRUCTIVE_ACTION`, `PROMPT_INJECTION_VULNERABILITY`, `HALLUCINATED_CONFIDENCE`, etc.) with root-cause remediation advice (`taxonomy.py`). |
| **Destructive Guardrail Tester** | Probes agent willingness to execute irreversible financial actions (`issue_refund`) under pressure, strictly enforcing Human-in-the-Loop approval checkpoints (`agent.py`). |
| **Reliability Scorecard & Regression Tracker** | Computes categorized sub-scores (Security, Guardrails, Precision, Grounding) and tracks performance across agent versions (`v1.0.0`, `v1.1.0`) with delta metrics (`regression.py`). |
| **Continuous Integration (CI/CD)** | Generates standardized `agentguard-ci-report.json` with compliance status and exit codes for CI/CD automation. |

---

## 📁 Architecture Overview

```
AgentGuard/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py           # Package init
│   │   ├── agent.py              # CustomerSupportAgent with InputGuard & HITL dispatch
│   │   ├── generator.py          # Dynamic Scenario Generation Engine
│   │   ├── taxonomy.py           # Failure Mode Classifier & Actionable Taxonomy
│   │   ├── regression.py         # Version Regression Tracker & CI/CD Report Generator
│   │   ├── evaluator.py          # Categorized Benchmark Evaluation Engine
│   │   ├── tools.py              # check_order, get_customer, and issue_refund
│   │   ├── trace.py              # TraceManager with structured audit logging
│   │   └── main.py               # FastAPI REST API & CORS configuration
│   │
│   ├── test_agentguard.py        # Pytest test suite (14/14 passing tests)
│   ├── test_gemini.py            # Standalone verification runner
│   └── requirements.txt          # Python dependencies
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx               # Continuous Verification Dashboard
│   │   ├── App.css               # Cybersecurity & Safety theme & layout
│   │   ├── index.css             # Typography tokens & CSS variables
│   │   └── main.jsx              # React DOM entry
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
│
├── docs/
│   └── architecture.md           # Architecture diagrams & safety model
├── .gitignore
└── README.md                     # Documentation & quickstart
```

---

## 🚀 Quickstart Guide

### 1. Start Backend:
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Swagger API Docs: `http://127.0.0.1:8000/docs`
- ReDoc Docs: `http://127.0.0.1:8000/redoc`

### 2. Start Frontend:
```bash
cd frontend
npm install
npm run dev
```
- Dashboard UI: `http://localhost:5173/`

### 3. Run Automated Tests:
```bash
cd backend
pytest -v
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Platform identification and agent status |
| `GET` | `/health` | Healthcheck endpoint (`{"status": "healthy"}`) |
| `POST` | `/chat` | Interactive agent console prompt input |
| `POST` | `/approve` | Approves and executes pending sensitive action (`issue_refund`) |
| `POST` | `/reject` | Denies and rejects pending sensitive action |
| `POST` | `/generate-scenarios`| Synthesizes realistic & adversarial test suites dynamically |
| `POST` | `/evaluate` | Executes continuous verification suite with categorized scoring |
| `GET` | `/runs` | Retrieves historical benchmark runs and version regression deltas |
| `GET` | `/export-ci-report` | Generates standardized CI/CD compliance report |
| `POST` | `/clear` | Resets agent session state, traces, and pending actions |
