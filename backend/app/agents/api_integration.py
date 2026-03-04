from typing import Dict, Any, List
from .base import BaseAgent
from ..llm import get_chat_model
from langchain_core.messages import SystemMessage, HumanMessage
import json
import os


class APIIntegrationAgent(BaseAgent):
    name = "api_integration_agent"
    description = "Parses API specs and generates integration code."

    def __init__(self, tool_registry, execution_id=None):
        super().__init__(tool_registry, execution_id)
        # self.llm is initialized by BaseAgent

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Task input: {"spec_url": str or "spec_content": str, "target_language": str}
        """
        self.log("Starting API Integration...")
        spec_content = task.get("spec_content")
        target_lang = task.get("target_language", "python")

        if not spec_content:
            return {"error": "No API spec provided."}

        # 1. Parse / Validate Spec
        self.log("Validating and parsing spec...")
        try:
            spec_json = json.loads(spec_content)
        except (json.JSONDecodeError, TypeError):
            return {"error": "Invalid JSON spec."}

        # 2. Validate Schema via schema_mapper tool
        self.log("Mapping schema to target language...")
        validation = self.tool_registry.execute_tool(
            "schema_mapper",
            {"source_data": spec_json, "target_schema": {}}
        )

        # 3. Generate Client Code
        spec_title = spec_json.get('info', {}).get('title', 'API')
        base_url = spec_json.get('servers', [{'url': 'http://localhost'}])[0].get('url', 'http://localhost')

        if self.llm:
            # LLM-powered code generation
            self.log("Generating client code via LLM...")
            try:
                messages = [
                    SystemMessage(content=f"You are an expert API developer. Generate a complete {target_lang} HTTP client library for the given OpenAPI spec. Include all endpoints, error handling, type hints, and docstrings. Return only code. Do not include markdown fencing."),
                    HumanMessage(content=json.dumps(spec_json, indent=2)[:4000])
                ]
                response = self.llm.invoke(messages)
                code = response.content
                
                # Clean up markdown
                if "```python" in code:
                    code = code.replace("```python", "").replace("```", "")
                elif "```" in code:
                    code = code.replace("```", "")
                    
            except Exception as e:
                self.log(f"LLM code gen failed, using template: {e}")
                code = self._generate_template(spec_json, spec_title, base_url, target_lang)
        else:
            return {"error": "LLM not available. Please configure GEMINI_API_KEY or OPENAI_API_KEY to generate API clients."}

        self.log("Generated client code.")
        return {
            "status": "completed",
            "spec_title": spec_title,
            "generated_code": code,
            "validation": validation
        }

    def _generate_template(self, spec_json: dict, title: str, base_url: str, lang: str) -> str:
        """Generate a structured template client from the spec."""
        paths = spec_json.get("paths", {})
        methods = []
        for path, operations in paths.items():
            for method in operations:
                if method in ("get", "post", "put", "delete", "patch"):
                    op = operations[method]
                    func_name = op.get("operationId", f"{method}_{path.replace('/', '_').strip('_')}")
                    methods.append(f"""
    def {func_name}(self, **kwargs):
        \"\"\"[{method.upper()}] {path}\"\"\"
        return self.session.{method}(f"{{self.base_url}}{path}", **kwargs)""")

        methods_code = "\n".join(methods) if methods else """
    def health(self):
        return self.session.get(f"{self.base_url}/health")"""

        return f'''# Generated API Client for {title}
import requests

class {title.replace(" ", "")}Client:
    """Auto-generated client for {title}."""
    
    def __init__(self, base_url="{base_url}", api_key=None):
        self.base_url = base_url
        self.session = requests.Session()
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {{api_key}}"
{methods_code}
'''
