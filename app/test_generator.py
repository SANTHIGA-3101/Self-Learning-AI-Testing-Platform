import ast
from pathlib import Path

def generate_tests(project: Path):
    generated = []
    for path in project.rglob("*.py"):
        if "test_" in path.name or path.name.startswith("test"):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        module = path.stem
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                # Safe generic smoke test: imports module and checks callable exists.
                generated.append({
                    "name": f"test_generated_{node.name}_is_callable",
                    "source_file": str(path.relative_to(project)),
                    "code": f"def test_generated_{node.name}_is_callable():\n    import {module}\n    assert callable(getattr({module}, '{node.name}'))\n",
                    "purpose": f"Smoke test for public function {node.name}."
                })
    return generated

def write_generated_tests(project: Path, tests):
    if not tests:
        return None
    target = project / "test_ai_generated.py"
    target.write_text("\n\n".join(t["code"] for t in tests), encoding="utf-8")
    return target
