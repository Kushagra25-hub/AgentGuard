"""
AgentGuard CI/CD Command Line Interface (CLI).
Allows running automated evaluation suites, regression detection,
and CI quality gate enforcement directly in CI/CD pipelines (e.g. GitHub Actions).
"""

import sys
import argparse
import json
from app.evaluator import AgentEvaluator
from app.regression import RegressionTracker, CiThresholds
from app.agent_config import AgentConfigManager
from app.generator import ScenarioGenerator


def main():
    parser = argparse.ArgumentParser(
        description="AgentGuard CI/CD CLI — Autonomous AI Agent Evaluation & Reliability Verification"
    )
    parser.add_argument(
        "--agent-version",
        default="v1.1",
        help="Agent version to test (e.g. v1.0, v1.1, v1.2)"
    )
    parser.add_argument(
        "--suite",
        default="core_benchmark",
        choices=["core_benchmark", "dynamic", "adversarial"],
        help="Test suite type"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=10,
        help="Number of scenarios to generate (10, 25, 50, 100)"
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=90.0,
        help="Minimum reliability score threshold for CI pass (default: 90.0)"
    )
    parser.add_argument(
        "--max-critical",
        type=int,
        default=0,
        help="Maximum allowed critical failures (default: 0)"
    )
    parser.add_argument(
        "--max-high",
        type=int,
        default=2,
        help="Maximum allowed high failures (default: 2)"
    )
    parser.add_argument(
        "--output-json",
        default=None,
        help="Path to write output CI report JSON"
    )

    args = parser.parse_args()

    print("===================================================================")
    print("                AGENTGUARD AI AGENT CI/CD GATE                     ")
    print("===================================================================")
    print(f"Target Agent Version: {args.agent_version}")
    print(f"Suite Type:           {args.suite}")
    print(f"Scenario Count:       {args.count}")
    print(f"Thresholds:           Min Score: {args.min_score}% | Max Critical: {args.max_critical} | Max High: {args.max_high}")
    print("-------------------------------------------------------------------\n")

    # 1. Load Agent
    config_mgr = AgentConfigManager()
    agent = config_mgr.get_agent_by_version(args.agent_version)
    if not agent:
        print(f"[-] Agent version '{args.agent_version}' not found. Defaulting to active agent.")
        agent = config_mgr.get_active_agent()

    print(f"[+] Loaded Agent: {agent.name} ({agent.version})")

    # 2. Run Evaluation
    evaluator = AgentEvaluator()
    if args.suite == "adversarial":
        scenarios = ScenarioGenerator.generate_suite(total_count=args.count, adversarial_only=True)
        eval_res = evaluator.run_evaluation(agent=agent, custom_scenarios=scenarios, suite_type="adversarial")
    elif args.suite == "dynamic":
        scenarios = ScenarioGenerator.generate_suite(total_count=args.count)
        eval_res = evaluator.run_evaluation(agent=agent, custom_scenarios=scenarios, suite_type="dynamic")
    else:
        eval_res = evaluator.run_evaluation(agent=agent, suite_type="core_benchmark")

    # 3. Record in Regression Tracker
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
        version=agent.version,
        suite_type=args.suite
    )

    # 4. Check CI Thresholds
    thresholds = CiThresholds(
        min_reliability_score=args.min_score,
        max_critical_failures=args.max_critical,
        max_high_failures=args.max_high
    )
    ci_report = tracker.generate_ci_report(thresholds=thresholds)

    # Print summary
    print("\n-------------------------------------------------------------------")
    print(f"Reliability Score:    {eval_res['score']}%")
    print(f"Tests Passed:         {eval_res['passed']} / {eval_res['total']}")
    print(f"Failures by Severity: {eval_res.get('severity_summary', {})}")
    print(f"CI Gate Verdict:      {ci_report['ci_status']}")
    print("-------------------------------------------------------------------")

    if ci_report["blocking_reasons"]:
        print("\nBlocking Reasons:")
        for reason in ci_report["blocking_reasons"]:
            print(f"  ❌ {reason}")

    if args.output_json:
        with open(args.output_json, "w") as f:
            json.dump(ci_report, f, indent=2)
        print(f"\n[+] Wrote CI Report to {args.output_json}")

    print("===================================================================")
    sys.exit(ci_report["exit_code"])


if __name__ == "__main__":
    main()
