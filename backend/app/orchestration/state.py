from typing import TypedDict, Annotated, List, Union, Dict, Any
import operator
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    The state of the agent graph.
    """
    messages: Annotated[List[BaseMessage], operator.add]
    next_agent: str
    artifacts: Dict[str, Any] # Shared artifacts like code, specs, stories
    error: str
