from datetime import datetime, timezone

def build_report(analysis, generated_tests, test_result=None):
    return {"generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": analysis["metrics"], "findings": analysis["findings"],
            "dependencies": analysis["dependencies"], "inventory": analysis["inventory"],
            "generated_tests": generated_tests, "test_execution": test_result,
            "coverage_note": "Coverage is not measured unless a coverage plugin is configured; install pytest-cov and extend the runner with --cov."}
