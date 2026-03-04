from typing import Dict, Any, List, Optional
from ..base import BaseTool
import os

try:
    from jira import JIRA
    HAS_JIRA = True
except ImportError:
    HAS_JIRA = False

class JiraTool(BaseTool):
    name = "jira_tool"
    description = "Interact with Jira to fetch sprint and backlog data."

    def __init__(self):
        from ...services.jira_service import JiraService
        self.service = JiraService()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"action": "sprint_velocity|issue_statistics|bug_density|backlog_summary", "project_key": "PROJ", "board_id": 123}
        """
        action = input_data.get("action")
        project_key = input_data.get("project_key")

        if action in ["bug_density", "backlog_summary"] and not project_key:
             return {"error": "Project key is required."}

        if action == "sprint_velocity":
             board_id = input_data.get("board_id")
             if not board_id:
                 return {"error": "Board ID is required for sprint velocity."}
             return self.service.fetch_sprint_velocity(board_id)
        
        elif action == "issue_statistics":
             board_id = input_data.get("board_id")
             if not board_id:
                 return {"error": "Board ID is required for issue statistics."}
             return self.service.fetch_issue_statistics(board_id)

        elif action == "bug_density":
             return self.service.fetch_bug_density(project_key)

        elif action == "backlog_summary":
             return self.service.fetch_backlog_summary(project_key)

        else:
            return {"error": f"Unknown action: {action}"}
