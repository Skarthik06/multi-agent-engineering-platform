from typing import Dict, Any, List
from ..base import BaseTool
import subprocess
import tempfile
import os

class SandboxExecutorTool(BaseTool):
    name = "sandbox_executor"
    description = "Execute code in a sandboxed environment."

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"code": "string", "language": "string"}
        """
        code = input_data.get("code")
        language = input_data.get("language", "python")
        
        if not code:
            return {"error": "Code is required."}

        # For prototype, we use a simple subprocess with timeout
        # In production, this MUST use Docker or Firecracker
        if language == "python":
            try:
                # write code to temp file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                    f.write(code)
                    temp_path = f.name
                
                # run it
                result = subprocess.run(
                    ["python", temp_path],
                    capture_output=True,
                    text=True,
                    timeout=5 # 5 seconds max
                )
                
                os.unlink(temp_path)
                
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "exit_code": result.returncode
                }
            except subprocess.TimeoutExpired:
                 return {"error": "Execution timed out."}
            except Exception as e:
                 return {"error": str(e)}
        
        return {"error": f"Language {language} not supported in sandbox yet."}
