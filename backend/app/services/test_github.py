import unittest
from unittest.mock import MagicMock, patch
import os
from .github_service import GitHubService

class MockPaginatedList(list):
    @property
    def totalCount(self):
        return 100

class TestGitHubService(unittest.TestCase):

    @patch("backend.app.services.github_service.HAS_PYGITHUB", True)
    @patch("backend.app.services.github_service.Github")
    def test_get_commit_stats(self, MockGithub):
        # Setup
        service = GitHubService(token="fake_token")
        mock_repo = MagicMock()
        MockGithub.return_value.get_repo.return_value = mock_repo
        
        # Mock commits
        mock_commit = MagicMock()
        mock_commit.commit.author.name = "Dev"
        
        # PaginatedList mock using list subclass
        paginated_list = MockPaginatedList([mock_commit])
        mock_repo.get_commits.return_value = paginated_list
        
        # Test
        stats = service.get_commit_stats("owner/repo")
        
        # Verify
        self.assertEqual(stats["total_commits"], 100)
        self.assertIn("Dev", stats["top_authors"])

    @patch("subprocess.check_call")
    @patch("shutil.rmtree")
    @patch("os.path.exists")
    def test_clone_repo(self, mock_exists, mock_rm, mock_run):
        service = GitHubService()
        mock_exists.return_value = True # Simulate existing dir
        
        result = service.clone_repo("https://github.com/foo/bar.git", "main", "/tmp")
        
        self.assertEqual(result["status"], "success")
        mock_rm.assert_called_once() # Should cleanup
        mock_run.assert_called_once() # Should clone
        args = mock_run.call_args[0][0]
        self.assertIn("git", args)
        self.assertIn("clone", args)

    @patch("backend.app.services.github_service.HAS_PYGITHUB", True)
    @patch("backend.app.services.github_service.Github")
    def test_get_pr_stats(self, MockGithub):
        service = GitHubService(token="fake_token")
        mock_repo = MagicMock()
        MockGithub.return_value.get_repo.return_value = mock_repo
        
        # Mock PRs
        mock_pr = MagicMock()
        mock_pr.merged = True
        mock_pr.created_at = datetime(2023, 1, 1, 12, 0, 0)
        mock_pr.merged_at = datetime(2023, 1, 1, 14, 0, 0) # 2 hours
        mock_repo.get_pulls.return_value = [mock_pr]
        
        stats = service.get_pr_stats("owner/repo")
        self.assertEqual(stats["avg_merge_latency_hours"], 2.0)

from datetime import datetime
if __name__ == "__main__":
    unittest.main()
