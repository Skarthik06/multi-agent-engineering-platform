import os
import logging
from typing import Dict, Any, List, Optional

try:
    from slack_sdk import WebClient
    from slack_sdk.errors import SlackApiError
    HAS_SLACK = True
except ImportError:
    WebClient = None
    SlackApiError = None
    HAS_SLACK = False

logger = logging.getLogger(__name__)

class SlackService:
    def __init__(self):
        self.token = os.getenv("SLACK_BOT_TOKEN")
        self.default_channel = os.getenv("SLACK_CHANNEL_ID")
        
        if HAS_SLACK and self.token:
            self.client = WebClient(token=self.token)
        else:
            self.client = None

    def _check_connection(self):
        if not HAS_SLACK: return {"error": "Slack SDK not installed"}
        if not self.client: return {"error": "Slack token not configured"}
        return None

    def send_message(self, text: str, channel: str = None, blocks: List[Dict] = None) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        
        target_channel = channel or self.default_channel
        if not target_channel:
            return {"error": "No channel specified and no default channel configured"}

        try:
            response = self.client.chat_postMessage(
                channel=target_channel,
                text=text,
                blocks=blocks
            )
            return {"status": "success", "ts": response["ts"]}
        except SlackApiError as e:
            logger.error(f"Slack API Error: {e.response['error']}")
            return {"error": f"Slack API Error: {e.response['error']}"}
        except Exception as e:
            logger.error(f"Slack Error: {str(e)}")
            return {"error": str(e)}

    def send_alert(self, title: str, message: str, level: str = "info", details: Dict = None):
        """Send a formatted alert with color coding based on level."""
        colors = {
            "info": "#36a64f", # Green
            "warning": "#ffcc00", # Yellow
            "error": "#ff0000", # Red
            "critical": "#ff0000" 
        }
        
        icon = {
             "info": "ℹ️",
             "warning": "⚠️",
             "error": "❌",
             "critical": "🚨"
        }
        
        # Using blocks for better formatting
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"{icon.get(level, '')} {title} [{level.upper()}]"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": message
                }
            }
        ]
        
        if details:
            fields = []
            for k, v in details.items():
                fields.append({"type": "mrkdwn", "text": f"*{k}:*\n{v}"})
            
            # Add fields in chunks of 2 (Slack limit/formatting) - wait, section allows up to 10 fields
            if fields:
                 blocks.append({
                    "type": "section",
                    "fields": fields[:10] 
                })

        return self.send_message(text=f"{title}: {message}", blocks=blocks)
