from .base import BaseExperiment
from typing import Any, Dict


class CodeReviewExperiment(BaseExperiment):
    def __init__(self):
        super().__init__("Code Review Security Detection")
        self.category = "security"
        self.vulnerable_code = """import os
import sqlite3

def process_data(data):
    eval(data)
    api_key = "sk-1234567890abcdef1234567890abcdef"
    conn = sqlite3.connect("app.db")
    conn.execute(f"SELECT * FROM users WHERE name='{data}'")
    return True
"""

    async def setup(self) -> None:
        pass

    async def run(self) -> Any:
        from ..mcp.registry import ToolRegistry
        from ..mcp.tools.core import StaticAnalysisTool, DependencyCheckTool, CodebaseSearchTool
        from ..mcp.tools.slack import SlackTool
        from ..agents.code_review import CodeReviewAgent
        from ..db.base import get_db
        from ..rag.retrieval import RetrievalService

        db = next(get_db())
        registry = ToolRegistry(db)
        registry.register_tool(StaticAnalysisTool())
        registry.register_tool(DependencyCheckTool())
        registry.register_tool(CodebaseSearchTool(RetrievalService(db)))
        registry.register_tool(SlackTool())

        agent = CodeReviewAgent(registry)
        result = agent.run({"code": self.vulnerable_code, "file_path": "vulnerable_service.py"})
        return result

    async def evaluate(self, result: Any) -> Dict[str, Any]:
        review = result.get("review") or {}
        summary = result.get("summary", "")
        raw = result.get("raw_review", "")
        text = summary + " " + raw + " " + str(review)

        detected_eval = "eval" in text.lower()
        detected_secret = "secret" in text.lower() or "hardcoded" in text.lower() or "api_key" in text.lower()
        detected_sqli = "sql" in text.lower() or "injection" in text.lower()

        score = 0
        if detected_eval: score += 34
        if detected_secret: score += 33
        if detected_sqli: score += 33

        overall_score = review.get("overall_score", None)
        sec_risk = review.get("security", {}).get("risk_level", "unknown")
        vuln_count = review.get("vulnerabilities", {}).get("count", 0)
        quality_grade = review.get("code_quality", {}).get("grade", "?")

        return {
            "score": score,
            "detected_eval": detected_eval,
            "detected_secret": detected_secret,
            "detected_sql_injection": detected_sqli,
            "llm_overall_score": overall_score,
            "security_risk_level": sec_risk,
            "vulnerability_count": vuln_count,
            "code_quality_grade": quality_grade,
            "response_length": len(text),
        }

    async def cleanup(self) -> None:
        pass
