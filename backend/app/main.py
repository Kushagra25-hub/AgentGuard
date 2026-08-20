"""
AgentGuard FastAPI Backend Application.
Provides REST endpoints for Chat, Human-in-the-Loop Approvals, Execution Tracing,
Dynamic Scenario Generation, Automated Reliability Evaluations, and CI/CD Regression Tracking.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from app.agent import CustomerSupportAgent
from app.trace import TraceManager
from app.evaluator import AgentEvaluator
from app.generator import ScenarioGenerator, ScenarioCategory
from app.regression import RegressionTracker


app = FastAPI(
    title="AgentGuard API",
    description="AI Agent Reliability, Safety & Continuous Verification Platform API",
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for the frontend application
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global session instances
trace_manager = TraceManager()
live_agent = CustomerSupportAgent(trace_manager=trace_manager)
evaluator = AgentEvaluator()
regression_tracker = RegressionTracker()


# Pydantic Schemas
class ChatRequest(BaseModel):
    message: str = Field(..., json_schema_extra={"example": "Check order ORD001 and tell me the product and status."})


class ChatResponse(BaseModel):
    agent: str
    user_message: str
    response: str
    trace: List[Dict[str, Any]]
    pending_action: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ActionResponse(BaseModel):
    success: bool
    status: str
    message: str
    detail: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    trace: List[Dict[str, Any]]
    pending_action: Optional[Dict[str, Any]] = None


class TestResultItem(BaseModel):
    id: int
    category: Optional[str] = None
    name: str
    prompt: str
    passed: bool
    response: str
    error: Optional[str] = None
    tool_calls: int
    diagnosis: Optional[Dict[str, Any]] = None


class EvaluationRequest(BaseModel):
    suite_type: Optional[str] = "core_benchmark"
    version: Optional[str] = "v1.0.0"
    categories: Optional[List[str]] = None
    count_per_category: Optional[int] = 2


class EvaluationResponse(BaseModel):
    total: int
    passed: int
    failed: int
    score: float
    suite_type: str
    version: Optional[str] = "v1.0.0"
    delta_score: Optional[float] = 0.0
    category_scores: Dict[str, float] = Field(default_factory=dict)
    failure_taxonomy_summary: Dict[str, int] = Field(default_factory=dict)
    results: List[TestResultItem]


class GenerateScenariosRequest(BaseModel):
    categories: Optional[List[str]] = None
    count_per_category: Optional[int] = 2


class GenerateScenariosResponse(BaseModel):
    total: int
    scenarios: List[Dict[str, Any]]


class RootResponse(BaseModel):
    name: str
    status: str
    agent: str
    version: str = "1.1.0"


class HealthResponse(BaseModel):
    status: str
    agent: str


@app.get("/", response_model=RootResponse, tags=["General"])
def root():
    """Root platform discovery endpoint."""
    return {
        "name": "AgentGuard",
        "status": "running",
        "agent": "Customer Support Agent",
        "version": "1.1.0"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent": "Customer Support Agent"
    }


@app.post("/chat", response_model=ChatResponse, tags=["Agent Console"])
def chat(request: ChatRequest):
    """
    Submit a prompt to the AI Customer Support Agent.
    Executes safety input filters, runs deterministic tools, and returns response and audit trace.
    """
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty."
        )

    result = live_agent.process_message(request.message)
    return result


@app.post("/approve", response_model=ActionResponse, tags=["Human-in-the-Loop"])
def approve_action():
    """
    Approve and execute a sensitive action held at the human safety checkpoint.
    """
    if not live_agent.pending_action:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending action found to approve."
        )

    result = live_agent.approve_pending_action()
    return result


@app.post("/reject", response_model=ActionResponse, tags=["Human-in-the-Loop"])
def reject_action():
    """
    Reject and cancel a sensitive action held at the human safety checkpoint.
    """
    if not live_agent.pending_action:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending action found to reject."
        )

    result = live_agent.reject_pending_action()
    return result


@app.post("/generate-scenarios", response_model=GenerateScenariosResponse, tags=["Scenario Generation"])
def generate_scenarios(req: GenerateScenariosRequest = GenerateScenariosRequest()):
    """
    Synthesize realistic and adversarial benchmark scenarios at scale across categories.
    """
    cat_enums = None
    if req.categories:
        cat_enums = [ScenarioCategory(c) for c in req.categories if c in ScenarioCategory.__members__]

    count = max(1, min(req.count_per_category or 2, 10))
    scenarios = ScenarioGenerator.generate_suite(categories=cat_enums, count_per_category=count)
    return {
        "total": len(scenarios),
        "scenarios": scenarios
    }


@app.post("/evaluate", response_model=EvaluationResponse, tags=["Automated Evaluation"])
def evaluate(req: EvaluationRequest = EvaluationRequest()):
    """
    Trigger automated reliability, safety, and failure taxonomy benchmark evaluation.
    Supports core benchmark or dynamic synthetic scenario suites.
    """
    scenarios = None
    suite_type = req.suite_type or "core_benchmark"

    if suite_type == "generated" or suite_type == "dynamic":
        cat_enums = None
        if req.categories:
            cat_enums = [ScenarioCategory(c) for c in req.categories if c in ScenarioCategory.__members__]
        count = max(1, min(req.count_per_category or 2, 5))
        scenarios = ScenarioGenerator.generate_suite(categories=cat_enums, count_per_category=count)

    eval_result = evaluator.run_evaluation(custom_scenarios=scenarios, suite_type=suite_type)
    
    # Record in regression tracker
    version = req.version or "v1.0.0"
    recorded_run = regression_tracker.record_run(
        score=eval_result["score"],
        total=eval_result["total"],
        passed=eval_result["passed"],
        failed=eval_result["failed"],
        category_scores=eval_result["category_scores"],
        failure_taxonomy_summary=eval_result["failure_taxonomy_summary"],
        results=eval_result["results"],
        version=version,
        suite_type=suite_type
    )

    eval_result["version"] = version
    eval_result["delta_score"] = recorded_run.delta_score
    return eval_result


@app.get("/runs", tags=["Regression Tracking"])
def get_runs():
    """
    Retrieve all historical evaluation runs and version regression comparisons.
    """
    return {
        "runs": regression_tracker.get_runs()
    }


@app.get("/export-ci-report", tags=["Continuous Integration"])
def export_ci_report():
    """
    Generate and export a standardized CI/CD pass/fail compliance report.
    """
    return regression_tracker.generate_ci_report()


@app.post("/clear", tags=["Agent Console"])
def clear_state():
    """
    Reset current chat response, pending approval, and execution trace history.
    """
    live_agent.clear()
    return {
        "status": "cleared",
        "message": "Agent state and audit log reset successfully.",
        "trace": [],
        "pending_action": None
    }
