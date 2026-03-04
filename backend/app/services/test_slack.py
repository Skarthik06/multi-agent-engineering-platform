import unittest
from unittest.mock import MagicMock, patch
from .slack_service import SlackService

class TestSlackService(unittest.TestCase):

    @patch("backend.app.services.slack_service.HAS_SLACK", True)
    @patch("backend.app.services.slack_service.WebClient")
    def test_send_message(self, MockClient):
        # Setup
        service = SlackService()
        mock_instance = MockClient.return_value
        service.client = mock_instance
        
        mock_instance.chat_postMessage.return_value = {"ts": "123456"}
        
        # Test
        result = service.send_message("Hello", channel="C123")
        
        # Verify
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["ts"], "123456")
        mock_instance.chat_postMessage.assert_called_with(
            channel="C123",
            text="Hello",
            blocks=None
        )

    @patch("backend.app.services.slack_service.HAS_SLACK", True)
    @patch("backend.app.services.slack_service.WebClient")
    def test_send_alert(self, MockClient):
        service = SlackService()
        service.default_channel = "C123" # Inject default channel
        mock_instance = MockClient.return_value
        service.client = mock_instance
        
        mock_instance.chat_postMessage.return_value = {"ts": "123456"}
        
        result = service.send_alert("Title", "Message", level="error")
        
        self.assertEqual(result["status"], "success")
        # Verify blocks structure
        args = mock_instance.chat_postMessage.call_args[1]
        self.assertIsNotNone(args["blocks"])
        self.assertIn("error", args["blocks"][0]["text"]["text"].lower()) # Check for formatting
        self.assertIn("❌", args["blocks"][0]["text"]["text"])

if __name__ == "__main__":
    unittest.main()
