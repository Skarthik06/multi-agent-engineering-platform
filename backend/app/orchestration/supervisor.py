from typing import Literal
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
import os
import json

from ..llm import get_chat_model

class SupervisorAgent:
    def __init__(self, execution_id: int = None):
        self.llm = get_chat_model(agent_name="supervisor", execution_id=execution_id)
    
    def route(self, state: dict) -> Literal["ScrumMaster", "APIIntegration", "CodeReviewer", "QA", "FINISH"]:
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        system_prompt = (
            "You are a software engineering supervisor managing a team of agents:\n"
            "1. ScrumMaster: Plans sprints, breaks down features.\n"
            "2. APIIntegration: Parses API specs, generates clients.\n"
            "3. CodeReviewer: Reviews code for bugs/security.\n"
            "4. QA: Generates and runs tests.\n\n"
            "Given the conversation, decide who should act next.\n"
            "If the user asks for a feature, send to ScrumMaster.\n"
            "If the user provides an API spec, send to APIIntegration.\n"
            "If the user provides code to check, send to CodeReviewer.\n"
            "If code has been reviewed or generated and needs testing, send to QA.\n"
            "If the task is complete, return FINISH.\n"
            "Return ONLY the name of the agent or FINISH."
        )

        if not self.llm:
            # Simple heuristic fallback
            lower_msg = last_message.lower()
            
            # Check for completion from agents
            if last_message.startswith("Scrum Master:"):
                return "FINISH"
            if last_message.startswith("API Agent:"):
                return "FINISH"
            if last_message.startswith("QA Agent:"):
                return "FINISH"
            if last_message.startswith("Code Reviewer:"):
                return "QA"

            # Check for initial trigger — order matters! Most specific first.
            # Code review keywords (high priority — "review", "bug", "security", code-like content)
            if "review" in lower_msg or "bug" in lower_msg or "security" in lower_msg or "vulnerability" in lower_msg:
                return "CodeReviewer"
            # If it looks like code (has imports, def, class), treat as code review
            elif ("def " in last_message or "class " in last_message or "import " in last_message) and "review" not in lower_msg:
                return "CodeReviewer"
            # Sprint/feature planning
            elif "sprint" in lower_msg or "plan" in lower_msg or "feature" in lower_msg or "stories" in lower_msg:
                return "ScrumMaster"
            # Test generation
            elif "test" in lower_msg or "qa" in lower_msg:
                return "QA"
            # API integration — only if explicitly about API specs, not just code containing "api"
            elif ("api spec" in lower_msg or "openapi" in lower_msg or "swagger" in lower_msg or "generate client" in lower_msg):
                return "APIIntegration"
            else:
                return "CodeReviewer"  # Default: if unclear, assume code review

        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="messages"),
            ])
            
            chain = prompt | self.llm
            result = chain.invoke({"messages": messages})
            
            if isinstance(result.content, list):
                content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in result.content]).strip()
            else:
                content = result.content.strip()
            
            # Simple validation
            allowed = ["ScrumMaster", "APIIntegration", "CodeReviewer", "QA", "FINISH"]
            for a in allowed:
                if a in content:
                    return a
            return "FINISH"
        except Exception as e:
            print(f"Supervisor Error: {e}")
            return "FINISH"
