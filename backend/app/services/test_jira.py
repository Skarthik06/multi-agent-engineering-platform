import unittest
from unittest.mock import MagicMock, patch
from .jira_service import JiraService

class TestJiraService(unittest.TestCase):

    @patch("backend.app.services.jira_service.HAS_JIRA", True)
    @patch("backend.app.services.jira_service.JIRA")
    def test_fetch_sprint_velocity(self, MockJira):
        # Setup
        service = JiraService()
        mock_jira_instance = MockJira.return_value
        service.jira = mock_jira_instance # Inject mock
        
        # Mock sprints
        mock_sprint = MagicMock()
        mock_sprint.id = 101
        mock_sprint.name = "Sprint 1"
        mock_jira_instance.sprints.return_value = [mock_sprint]
        
        # Mock issues in sprint
        mock_issue = MagicMock()
        mock_issue.fields.customfield_10026 = 5.0
        mock_jira_instance.search_issues.return_value = [mock_issue, mock_issue] # 10 points
        
        # Test
        result = service.fetch_sprint_velocity(1)
        
        # Verify
        self.assertEqual(result["average_velocity"], 10.0)
        self.assertEqual(len(result["velocity_history"]), 1)
        self.assertEqual(result["velocity_history"][0]["points"], 10.0)

    @patch("backend.app.services.jira_service.HAS_JIRA", True)
    @patch("backend.app.services.jira_service.JIRA")
    def test_fetch_bug_density(self, MockJira):
        service = JiraService()
        mock_jira_instance = MockJira.return_value
        service.jira = mock_jira_instance
        
        # Mock totals
        # search_issues returns a ResultList-like object with .total
        mock_bugs = MagicMock()
        mock_bugs.total = 2
        mock_total = MagicMock()
        mock_total.total = 10
        
        # Side effect for sequential calls?
        # 1st call: bugs, 2nd call: total
        mock_jira_instance.search_issues.side_effect = [mock_bugs, mock_total]
        
        result = service.fetch_bug_density("PROJ")
        
        self.assertEqual(result["bug_count_30d"], 2)
        self.assertEqual(result["total_issues_30d"], 10)
        self.assertEqual(result["bug_density_percent"], 20.0)

if __name__ == "__main__":
    unittest.main()
