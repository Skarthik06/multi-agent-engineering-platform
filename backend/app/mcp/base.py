from abc import ABC, abstractmethod
from typing import Dict, Any, List
# encoding will be handled by files needing it

class BaseTool(ABC):
    name: str = "base_tool"
    description: str = "Base tool description"

    @abstractmethod
    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool logic.
        """
        pass

    def schema(self) -> Dict[str, Any]:
        """
        Returns the JSON schema for the tool input.
        By default, returns a generic schema. Subclasses should override or use Pydantic.
        """
        return {
            "type": "object",
            "properties": {
                "input": {"type": "string"}
            }
        }
