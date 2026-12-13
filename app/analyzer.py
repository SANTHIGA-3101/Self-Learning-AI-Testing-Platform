import ast, re, hashlib
from pathlib import Path
from collections import defaultdict

SKIP = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}

def inspect_project(project: Path):
    findings, inventory, dependencies = [], [], set()
    py_files = list(p for p in project.rglob("*.py") if not any(x in SKIP for x in p.parts))
    source_hashes = defaultdict(list)
    total_lines = 0
    for path in project.rglob("*"):
        if path.is_file() and not any(x in SKIP for x in path.parts):
            inventory.append({"file": str(path.relative_to(project)), "bytes": path.stat().st_size})
            if path.name in {"requirements.txt", "pyproject.toml", "Pipfile"}:
                dependencies.add(path.name)
    for path in py_files:
        rel = str(path.relative_to(project))
        try:
            source = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        lines = source.splitlines()
        total_lines += len(lines)
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if "TODO" in stripped or "NotImplementedError" in stripped:
                findings.append(_finding("Incomplete implementation", "medium", rel, i,
                    "This location appears unfinished.", "Implement the missing behavior and add a test for the expected result."))
            if re.search(r"\beval\s*\(", line) or re.search(r"\bexec\s*\(", line):
                findings.append(_finding("Dynamic code execution", "high", rel, i,
                    "eval/exec can execute dynamically supplied code.", "Avoid dynamic execution; use an explicit parser or allow-listed operation."))
            if re.search(r"\b(password|secret|api_key)\s*=\s*['\"][^'\"]+['\"]", line, re.I):
                findings.append(_finding("Possible hard-coded secret", "high", rel, i,
                    "A credential-like value appears directly in source.", "Move secrets to environment variables or a secret manager and rotate exposed credentials."))
            if re.search(r"\bexcept\s*:", line):
                findings.append(_finding("Bare exception handler", "low", rel, i,
                    "A bare except can hide unexpected failures.", "Catch specific exception types and log or propagate unexpected errors."))
            if len(line) > 120:
                findings.append(_finding("Long source line", "low", rel, i,
                    "This line is difficult to scan and maintain.", "Split the expression or extract a clearly named helper."))
        try:
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                        findings.append(_finding("Incomplete function", "medium", rel, node.lineno,
                            f"Function '{node.name}' contains only pass.", "Implement the function or raise NotImplementedError intentionally."))
                    if len(node.body) > 40:
                        findings.append(_finding("Complex function", "medium", rel, node.lineno,
                            f"Function '{node.name}' has a large body ({len(node.body)} statements).", "Split the function into smaller units and test each behavior."))
                elif isinstance(node, ast.Import):
                    dependencies.update(a.name.split(".")[0] for a in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    dependencies.add(node.module.split(".")[0])
        except SyntaxError as e:
            findings.append(_finding("Syntax error", "critical", rel, e.lineno or 1,
                e.msg, "Correct the syntax error before running tests."))
        # Exact repeated non-empty lines as a simple duplication signal.
        for i, line in enumerate(lines, 1):
            normalized = line.strip()
            if len(normalized) >= 35 and not normalized.startswith("#"):
                source_hashes[hashlib.sha1(normalized.encode()).hexdigest()].append((rel, i, normalized))
    for matches in source_hashes.values():
        unique_files = {(m[0], m[1]) for m in matches}
        if len(unique_files) > 1:
            first = matches[0]
            findings.append(_finding("Possible duplicated code", "low", first[0], first[1],
                f"A source line is repeated in {len(unique_files)} locations.", "Consider extracting shared logic into a reusable function."))
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ("critical","high","medium","low")}
    score = max(0, 100 - counts["critical"]*25 - counts["high"]*12 - counts["medium"]*5 - counts["low"]*2)
    return {"findings": findings, "inventory": inventory, "dependencies": sorted(dependencies),
            "metrics": {"python_files": len(py_files), "total_lines": total_lines,
                        "finding_counts": counts, "quality_score": score}}

def _finding(title, severity, file, line, cause, fix):
    return {"title": title, "severity": severity, "file": file, "line": line,
            "likely_cause": cause, "suggested_fix": fix}
