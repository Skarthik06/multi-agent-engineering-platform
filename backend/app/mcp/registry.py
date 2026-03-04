from typing import Dict, Any, Type
from sqlalchemy.orm import Session
from .base import BaseTool
from ..db.models import AuditLog
import json
import traceback

class ToolRegistry:
    def __init__(self, db: Session = None):
        self._tools: Dict[str, BaseTool] = {}
        self.db = db

    def register_tool(self, tool: BaseTool):
        self._tools[tool.name] = tool
        print(f"Registered tool: {tool.name}", flush=True)

    def get_tool(self, name: str) -> BaseTool:
        return self._tools.get(name)
    
    def list_tools(self) -> Dict[str, Any]:
        return {
            name: tool.description
            for name, tool in self._tools.items()
        }

    def execute_tool(self, tool_name: str, input_data: Dict[str, Any], user_id: int = None) -> Dict[str, Any]:
        """
        Executes a tool by name, logs the action, and returns result.
        """
        tool = self.get_tool(tool_name)
        if not tool:
            return {"error": f"Tool '{tool_name}' not found."}

        try:
            # Execute
            result = tool.run(input_data)
            status = "success"
        except Exception as e:
            result = {"error": str(e), "traceback": traceback.format_exc()}
            status = "failure"

        # Log to Audit Table if DB session is available
        if self.db:
            try:
                log = AuditLog(
                    user_id=user_id,
                    action=f"execute_tool:{tool_name}",
                    details={
                        "input": input_data,
                        "result": result,
                        "status": status
                    }
                )
                self.db.add(log)
                self.db.commit()
            except Exception as e:
                print(f"Failed to write audit log: {e}", flush=True)

        return result
