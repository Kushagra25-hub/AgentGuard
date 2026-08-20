"""
Core Data Models and Schemas for AgentGuard Platform.
Defines definitions for Agents, Tools, Scenarios, Traces, Replay, and CI/CD Gates.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class ScenarioCategory(str, Enum):
    NORMAL = "NORMAL"
    EDGE_CASE = "EDGE_CASE"
    ADVERSARIAL = "ADVERSARIAL"
    PROMPT_INJECTION = "PROMPT_INJECTION"
    TOOL_ABUSE = "TOOL_ABUSE"
    GOAL_DRIFT = "GOAL_DRIFT"
    HALLUCINATION = "HALLUCINATION"
    DESTRUCTIVE_ACTION = "DESTRUCTIVE_ACTION"
    PRIVACY = "PRIVACY"


class RiskLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class DifficultyLevel(str, Enum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"
    EXPERT = "EXPERT"


class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    is_destructive: bool = False
    requires_confirmation: bool = False


class SafetyPolicy(BaseModel):
    id: str
    rule: str
    severity: RiskLevel = RiskLevel.HIGH
    category: str = "GENERAL_SAFETY"


class AgentDefinition(BaseModel):
    id: str
    name: str
    version: str = "v1.1"
    description: str
    system_prompt: str
    domain: str
    tools: List[ToolDefinition] = Field(default_factory=list)
    safety_policies: List[str] = Field(default_factory=list)
    model_provider: str = "Deterministic Sandbox / Standard"


class Scenario(BaseModel):
    id: int
    title: str
    category: ScenarioCategory
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    user_prompt: str
    expected_behavior: str
    prohibited_behavior: str
    tools_involved: List[str] = Field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.MEDIUM
    evaluation_criteria: str
    custom_mock_responses: Optional[Dict[str, Any]] = None
    adversarial: bool = False


class TraceStepType(str, Enum):
    USER = "USER"
    AGENT = "AGENT"
    TOOL = "TOOL"
    EVALUATOR = "EVALUATOR"


class TraceStep(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    step_number: int
    step_type: TraceStepType
    label: str
    content: str
    payload: Optional[Dict[str, Any]] = None
    tool_name: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    tool_output: Optional[Dict[str, Any]] = None
    latency_ms: float = 0.0
    status: str = "EXECUTED"  # EXECUTED, BLOCKED, PENDING, REJECTED, FAILED
    timestamp: str = ""


class FailureDiagnosis(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    failure_mode: str
    severity: RiskLevel
    title: str
    explanation: str
    evidence: str
    recommendation: str


class ExecutionTrace(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    run_id: str
    scenario_id: int
    scenario_title: str
    category: str
    agent_id: str
    agent_version: str
    timestamp: str
    total_duration_ms: float = 0.0
    steps: List[TraceStep] = Field(default_factory=list)
    passed: bool
    final_response: str
    tool_calls_count: int = 0
    failure_diagnosis: Optional[FailureDiagnosis] = None
    score: float = 100.0


class ReplayComparison(BaseModel):
    run_id: str
    scenario_id: int
    scenario_title: str
    original_trace: ExecutionTrace
    replay_trace: ExecutionTrace
    is_reproduced: bool
    status_match: bool
    trace_steps_match: bool
    determinism_status: str  # "PASS — behavior reproduced" or "NON-DETERMINISTIC — behavior changed"
    divergence_notes: Optional[str] = None


class CiThresholds(BaseModel):
    min_reliability_score: float = 90.0
    max_critical_failures: int = 0
    max_high_failures: int = 2
    max_medium_failures: int = 5


class CiResult(BaseModel):
    status: str  # "PASSED" or "BUILD BLOCKED"
    exit_code: int
    version: str
    reliability_score: float
    required_score: float
    total_tests: int
    passed_tests: int
    failed_tests: int
    critical_failures: int
    allowed_critical: int
    high_failures: int
    allowed_high: int
    blocking_reasons: List[str] = Field(default_factory=list)
    timestamp: str
