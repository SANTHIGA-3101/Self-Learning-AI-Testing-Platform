# Self-Learning AI System for Intelligent Software Testing and Bug Detection

A runnable MVP implementing the uploaded specification: project upload, source/dependency inspection, static checks, heuristic AI-style review, test generation, isolated test execution, fix suggestions, quality reporting, and a developer dashboard.

## Requirements
- Python 3.10+
- Install: `pip install -r requirements.txt`
- Run: `uvicorn app.main:app --reload`
- Open: http://127.0.0.1:8000

## How to use
1. Upload a ZIP containing a Python project, or use the included `sample_defective_project.zip`.
2. Review findings, severity, generated tests and suggested fixes.
3. Click **Run tests** to execute tests in an isolated temporary copy with a timeout and restricted environment.
4. Download the JSON quality report.

## Safety
- Uploaded files are size-limited and ZIP path traversal is rejected.
- Test execution is opt-in, time-limited, performed in a temporary directory, and launched with Python isolated mode where available.
- This MVP is not a hardened multi-tenant sandbox. For untrusted workloads, run the service inside a locked-down container/VM with no network, read-only base filesystem, CPU/memory/process limits, and a non-root account.
- The platform never edits uploaded production source automatically. Fixes are suggestions only.
- LLM integration is optional and intentionally not required for the app to work. Configure an approved model adapter before sending code to an external model.

## Implemented modules
- `app/analyzer.py`: source parsing, dependency discovery, static checks, duplication and maintainability indicators.
- `app/test_generator.py`: generates additional pytest tests for simple functions.
- `app/runner.py`: controlled pytest execution with timeout.
- `app/reporting.py`: quality and coverage report assembly.
- `app/main.py`: FastAPI upload/API/dashboard.
- `sample_defective_project/`: deliberately defective demonstration project and failing tests.

## Current limitations
Language support is strongest for Python. Other file types are inventoried, but deep static analysis/test generation is not implemented for them. Coverage is reported when pytest-cov is available. Heuristic findings are recommendations, not proof of defects.
