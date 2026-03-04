from typing import Dict, Any, List
from ..base import BaseTool
from ...llm import get_chat_model
from langchain_core.messages import SystemMessage, HumanMessage
import json

class TestCaseGeneratorTool(BaseTool):
    name = "test_case_generator"
    description = "Generate unit tests for a code chunk."

    def __init__(self, execution_id: int = None):
        self.llm = get_chat_model(agent_name=self.name, execution_id=execution_id)

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"code": "string", "language": "string"}
        """
        code = input_data.get("code")
        language = input_data.get("language", "python")
        
        if not code:
            return {"error": "Code is required."}

        if not self.llm:
            return {"error": "LLM not available. Please configure GEMINI_API_KEY or OPENAI_API_KEY to generate tests."}

        try:
             messages = [
                SystemMessage(content=f"You are an expert QA engineer. Write a unit test for the following {language} code using standard libraries (unittest/pytest). Return only code. Do not include markdown fencing."),
                HumanMessage(content=code)
             ]
             response = self.llm.invoke(messages)
             content = response.content
             
             if "```python" in content:
                 content = content.replace("```python", "").replace("```", "")
             elif "```" in content:
                 content = content.replace("```", "")

             return {"test_code": content.strip()}
        except Exception as e:
            return {"error": str(e)}

class SchemaMapperTool(BaseTool):
    name = "schema_mapper"
    description = "Map JSON data to a target schema."

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"source_data": dict, "target_schema": dict}
        """
        # specialized mapping logic or LLM based
        # For prototype, we just return source_data wrapped
        return {"mapped_data": input_data.get("source_data")}
