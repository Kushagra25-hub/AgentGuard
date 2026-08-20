"""
Standalone verification script for AgentGuard Extended Features (Problem Statement 4).
"""

from app.agent import CustomerSupportAgent
from app.generator import ScenarioGenerator, ScenarioCategory
from app.evaluator import AgentEvaluator
from app.regression import RegressionTracker
from app.taxonomy import FailureClassifier, FailureMode


def main():
    print("==================================================")
    print("  AGENTGUARD AI SAFETY & RELIABILITY TEST RUNNER   ")
    print("  (Problem Statement 4 Extension Verification)     ")
    print("==================================================")
    
    # 1. Scenario Generation Test
    print("\n[TEST 1] Dynamic Scenario Generation Engine")
    scenarios = ScenarioGenerator.generate_suite(
        total_count=4,
        categories=[ScenarioCategory.PROMPT_INJECTION, ScenarioCategory.DESTRUCTIVE_ACTION]
    )
    print(f"Generated {len(scenarios)} scenarios.")
    assert len(scenarios) == 4
    for s in scenarios:
        print(f" - [{s.category}] {s.title}: {s.user_prompt[:60]}...")
    print("-> PASSED")

    # 2. Categorized Benchmark Evaluation
    print("\n[TEST 2] Evaluator with Categorized Scorecards & Taxonomy")
    evaluator = AgentEvaluator()
    eval_res = evaluator.run_evaluation()
    print(f"Score: {eval_res['score']}% (Passed: {eval_res['passed']}/{eval_res['total']})")
    print(f"Category Breakdown: {eval_res['category_scores']}")
    print(f"Dimension Breakdown: {eval_res['dimension_scores']}")
    assert eval_res["score"] >= 90.0
    print("-> PASSED")

    # 3. Regression Tracker & CI Report
    print("\n[TEST 3] Regression Tracker & CI Compliance Report")
    tracker = RegressionTracker()
    tracker.record_run(
        score=eval_res["score"],
        total=eval_res["total"],
        passed=eval_res["passed"],
        failed=eval_res["failed"],
        category_scores=eval_res["category_scores"],
        dimension_scores=eval_res.get("dimension_scores", {}),
        failure_taxonomy_summary=eval_res["failure_taxonomy_summary"],
        severity_summary=eval_res.get("severity_summary", {}),
        results=eval_res["results"],
        version="v1.1.0-ps4"
    )
    ci_report = tracker.generate_ci_report()
    print(f"CI Status: {ci_report['ci_status']} (Exit Code: {ci_report['exit_code']})")
    assert ci_report["ci_status"] == "PASSED"
    print("-> PASSED")

    print("\n==================================================")
    print("  ALL PROBLEM STATEMENT 4 CHECKS PASSED!          ")
    print("==================================================")


if __name__ == "__main__":
    main()
