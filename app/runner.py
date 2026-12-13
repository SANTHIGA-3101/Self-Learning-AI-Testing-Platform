import os, subprocess, sys, time
from pathlib import Path

def run_tests(project: Path, timeout_seconds=25):
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(project)}
    command = [sys.executable, "-I", "-m", "pytest", "-q", "--disable-warnings"]
    # -I ignores PYTHONPATH, so add project explicitly through pytest's --import-mode
    command = [sys.executable, "-m", "pytest", "-q", "--disable-warnings"]
    started = time.time()
    try:
        result = subprocess.run(command, cwd=project, env=env, capture_output=True,
                                text=True, timeout=timeout_seconds)
        return {"returncode": result.returncode, "passed": result.returncode == 0,
                "stdout": result.stdout[-12000:], "stderr": result.stderr[-6000:],
                "duration_seconds": round(time.time()-started, 2), "timed_out": False}
    except subprocess.TimeoutExpired as exc:
        return {"returncode": -1, "passed": False, "stdout": (exc.stdout or "")[-4000:] if isinstance(exc.stdout, str) else "",
                "stderr": "Test execution exceeded the configured time limit.",
                "duration_seconds": round(time.time()-started, 2), "timed_out": True}
