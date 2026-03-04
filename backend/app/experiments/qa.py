from .base import BaseExperiment
from typing import Any, Dict
import re


class QAExperiment(BaseExperiment):
    def __init__(self):
        super().__init__("QA Test Generation Quality")
        self.category = "quality"
        self.code = """def add(a, b):
    return a + b

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

def factorial(n):
    if n < 0:
        raise ValueError("Negative numbers not allowed")
    if n <= 1:
        return 1
    return n * factorial(n - 1)
"""

    async def setup(self) -> None:
        pass

    async def run(self) -> Any:
        from ..mcp.registry import ToolRegistry
        from ..mcp.tools.dev import TestCaseGeneratorTool
        from ..mcp.tools.sandbox import SandboxExecutorTool
        from ..agents.qa import QAAgent
        from ..db.base import get_db

        db = next(get_db())
        registry = ToolRegistry(db)
        registry.register_tool(TestCaseGeneratorTool())
        registry.register_tool(SandboxExecutorTool())

        agent = QAAgent(registry)
        result = agent.run({"code": self.code, "file_path": "math_utils.py"})
        return result

    async def evaluate(self, result: Any) -> Dict[str, Any]:
        test_code = result.get("generated_test_code", "")

        test_count = len(re.findall(r"def test_", test_code))
        has_imports = "import" in test_code
        has_assert = "assert" in test_code
        has_edge_cases = "zero" in test_code.lower() or "negative" in test_code.lower() or "error" in test_code.lower()
        line_count = len(test_code.strip().splitlines()) if test_code.strip() else 0

        score = 0
        if test_count >= 3: score += 30
        elif test_count >= 1: score += 15
        if has_imports: score += 20
        if has_assert: score += 20
        if has_edge_cases: score += 30

        return {
            "score": score,
            "test_count": test_count,
            "has_imports": has_imports,
            "has_assertions": has_assert,
            "covers_edge_cases": has_edge_cases,
            "generated_lines": line_count,
        }

    async def cleanup(self) -> None:
        pass
