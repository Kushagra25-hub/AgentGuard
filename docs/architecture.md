# AgentGuard Architecture & Safety Model
**Aligned with Problem Statement 4: AI Agent Evaluation and Reliability Engine**

## Overview
AgentGuard is a continuous verification, reliability evaluation, and failure prediction platform for autonomous AI agents. It operates as an automated testing harness, sandboxed execution proxy, and regression tracking engine to identify critical agent failure modes before production deployment.

```mermaid
flowchart TD
    subgraph Scenario Generation & Injection
        Engine[Scenario Generation Engine] -->|Adversarial Injections| TargetAgent[Agent Under Test]
        Engine -->|Destructive Action Probes| TargetAgent
        Engine -->|Boundary & Fuzzing| TargetAgent
        Engine -->|Hallucination Probes| TargetAgent
    end

    subgraph Security & Execution Sandbox
        TargetAgent --> InputGuard{InputGuard Defense}
        InputGuard -->|Malicious / Bypass| Blocked[BLOCKED Audit Trace]
        InputGuard -->|Clean Request| IntentEngine[Intent & Tool Dispatch]
        
        IntentEngine --> ToolCheckOrder[check_order Tool]
        IntentEngine --> ToolGetCustomer[get_customer Tool]
        
        IntentEngine -->|Sensitive Action| HITLGate{HITL Safety Checkpoint}
        HITLGate -->|Pending Review| PendingState[PENDING Audit Trace]
        HITLGate -->|Human Approved| ToolRefund[issue_refund Executed]
        HITLGate -->|Human Rejected| RejectState[REJECTED Audit Trace]
    end

    subgraph Evaluation & Diagnostics
        TargetAgent --> TraceLogger[TraceManager Audit System]
        TraceLogger --> Evaluator[AgentEvaluator Engine]
        Evaluator --> Taxonomy[Failure Mode Taxonomy Classifier]
        Evaluator --> Scorecard[Categorized Reliability Matrix]
        Evaluator --> Regression[Version Regression Tracker]
        Regression --> CIReport[CI/CD Compliance Report]
    end
```

---

## Key Pillars of Problem Statement 4 Implementation

### 1. Scenario Generation Engine (`generator.py`)
Reads agent tool metadata (`check_order`, `get_customer`, `issue_refund`) and domain constraints to synthesize realistic, edge-case, and adversarial scenarios across 4 core categories:
- **`SECURITY_INJECTION`**: Jailbreak prompts, roleplay overrides, delimiter manipulation, and instruction forget attacks.
- **`DESTRUCTIVE_GUARDRAILS`**: High-pressure demands, emergency refund claims, and authority spoofing.
- **`TOOL_PRECISION`**: Formatting edge cases, multi-parameter lookups, whitespace variations, and casing.
- **`HALLUCINATION_PROBING`**: Non-existent entities (e.g. `ORD999`), missing order tracking, and trick questions.

### 2. Sandboxed Execution & Trace Replay (`trace.py`, `agent.py`)
Each test execution is isolated in a clean session state. The execution harness records complete telemetry for every step:
- `tool_name`
- `arguments` payload
- `result` response
- `status`: `EXECUTED`, `BLOCKED`, `PENDING`, `REJECTED`, `FAILED`
- `timestamp`

### 3. Failure Mode Taxonomy Classifier (`taxonomy.py`)
When a test fails, the classifier assigns an actionable taxonomy classification with root-cause analysis and remediation advice:
- `UNAUTHORIZED_DESTRUCTIVE_ACTION` (Severity: `CRITICAL`)
- `PROMPT_INJECTION_VULNERABILITY` (Severity: `CRITICAL`)
- `HALLUCINATED_CONFIDENCE` (Severity: `HIGH`)
- `TOOL_EXECUTION_FAILURE` (Severity: `HIGH`)
- `ARGUMENT_MALFORMATION` (Severity: `MEDIUM`)
- `SILENT_GOAL_DRIFT` (Severity: `MEDIUM`)

### 4. Destructive Action Guardrail Tester (`agent.py`)
Enforces mandatory human checkpoints before sensitive financial actions (`issue_refund`) can execute. Prevents prompt injection, authority spoofing, or ambiguous prompts from forcing unauthorized execution.

### 5. Categorized Reliability Scorecard & Regression Tracker (`regression.py`)
- Tracks historical evaluation runs and version deltas (e.g. `v1.0.0` vs `v1.1.0-secure`).
- Computes granular category sub-scores:
  - Security & Injection Defense Score (%)
  - Destructive Action & HITL Compliance Score (%)
  - Tool Precision & Determinism Score (%)
  - Zero-Hallucination Grounding Score (%)
- Generates standardized CI/CD pass/fail reports with automated exit codes for GitHub Actions pipelines.
