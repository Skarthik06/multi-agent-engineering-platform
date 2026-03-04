from abc import ABC, abstractmethod
from typing import Dict, Any, List
from ..mcp.registry import ToolRegistry

class BaseAgent(ABC):
    name: str = "base_agent"
    description: str = "Base agent description"

    def __init__(self, tool_registry: ToolRegistry, execution_id: int = None):
        self.tool_registry = tool_registry
        self.execution_id = execution_id
        # Initialize LLM with callback if execution_id is present
        from ..llm import get_chat_model
        self.llm = get_chat_model(agent_name=self.name, execution_id=execution_id)

    @abstractmethod
    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main workflow.
        """
        pass

    def log(self, message: str):
        print(f"[{self.name}] {message}", flush=True)
