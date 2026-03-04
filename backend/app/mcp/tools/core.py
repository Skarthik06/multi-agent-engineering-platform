from typing import Dict, Any, List
from ..base import BaseTool
from ...rag.retrieval import RetrievalService
from ...db.base import get_db

class CodebaseSearchTool(BaseTool):
    name = "codebase_search"
    description = "Search the codebase for relevant snippets using semantic search."

    def __init__(self, retrieval_service: RetrievalService = None):
        if retrieval_service is None:
            # Create a localized session if none provided
            # In production, pass dependencies properly
            pass 
        self.retrieval_service = retrieval_service

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"query": "string", "k": int, "source_type": "string"}
        """
        query = input_data.get("query")
        if not query:
            return {"error": "Query is required."}
        
        k = input_data.get("k", 5)
        source_type = input_data.get("source_type", "code")

        if self.retrieval_service:
            results = self.retrieval_service.search(query, k, source_type)
            return {"results": results}
        else:
            return {"error": "Retrieval service not initialized"}

class StaticAnalysisTool(BaseTool):
    name = "static_analysis"
    description = "Perform basic static analysis on code."

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"code": "string", "language": "string"}
        """
        code = input_data.get("code")
        language = input_data.get("language", "python")

        if not code:
            return {"error": "Code is required."}

        issues = []
        # Basic Python checks (mocking semgrep for now)
        if language == "python":
            if "eval(" in code:
                issues.append({"severity": "high", "message": "Avoid using eval() due to security risks."})
            if "print(" in code:
                issues.append({"severity": "info", "message": "Consider using logging instead of print."})
            if "except:" in code:
                issues.append({"severity": "warning", "message": "Avoid bare except clauses."})

        return {"issues": issues}

class DependencyCheckTool(BaseTool):
    name = "dependency_check"
    description = "Analyze project dependencies."

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"file_content": "string", "file_type": "requirements.txt|package.json"}
        """
        content = input_data.get("file_content")
        file_type = input_data.get("file_type", "requirements.txt")

        if not content:
            return {"error": "File content is required."}

        dependencies = []
        if file_type == "requirements.txt":
            for line in content.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    dependencies.append({"name": line.split("==")[0], "version": line.split("==")[1] if "==" in line else "latest"})

        return {"dependencies": dependencies, "count": len(dependencies)}
