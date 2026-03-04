from typing import Dict, Any, List
from .base import BaseAgent
import json

class QAAgent(BaseAgent):
    name = "qa_agent"
    description = "Generates and executes tests for code."

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Task input: {"file_path": str, "code": str}
        """
        self.log(f"Starting QA for {task.get('file_path')}")
        code = task.get("code")
        file_path = task.get("file_path")

        if not code:
            return {"error": "No code provided for QA."}

        # 1. Generate Test Cases
        self.log("Generating test cases...")
        try:
            test_gen_result = self.tool_registry.execute_tool(
                "test_case_generator", 
                {"code": code, "language": "python"}
            )
        except Exception as e:
            self.log(f"Test generation failed: {e}")
            test_gen_result = {"error": str(e)}

        test_code = test_gen_result.get("test_code")
        if not test_code:
            self.log("No test code generated.")
            return {"status": "failed", "step": "generation"}
        
        self.log("Test code generated.")

        # 2. Execute Test Cases (Sandbox)
        self.log("Executing tests in sandbox...")
        try:
            exec_result = self.tool_registry.execute_tool(
                "sandbox_executor",
                {"code": test_code, "language": "python"}
            )
        except Exception as e:
            self.log(f"Execution failed: {e}")
            exec_result = {"error": str(e)}

        # 3. Analyze Results
        status = "unknown"
        if "exit_code" in exec_result:
             self.log(f"Execution finished with code {exec_result['exit_code']}")
             status = "passed" if exec_result["exit_code"] == 0 else "failed"

        return {
            "status": status,
            "file": file_path,
            "generated_test_code": test_code,
            "execution_output": exec_result
        }
