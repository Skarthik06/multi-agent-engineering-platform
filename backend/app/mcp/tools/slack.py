from typing import Dict, Any
from ..base import BaseTool

class SlackTool(BaseTool):
    name = "slack_tool"
    description = "Send notifications to Slack."

    def __init__(self):
        from ...services.slack_service import SlackService
        self.service = SlackService()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"message": "Hello", "channel": "C123", "title": "Optional Title", "level": "info|warning|error"}
        """
        message = input_data.get("message")
        if not message:
            return {"error": "Message is required."}
            
        channel = input_data.get("channel")
        title = input_data.get("title")
        level = input_data.get("level", "info")
        
        if title:
            return self.service.send_alert(title, message, level=level)
        else:
            return self.service.send_message(message, channel=channel)
