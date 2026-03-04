from typing import Dict, Any, List, Optional
from ..base import BaseTool
import os
import subprocess
import shutil
from datetime import datetime, timedelta

# Try to import PyGithub, but handle if not installed
try:
    from github import Github
    from github.Repository import Repository
    HAS_PYGITHUB = True
except ImportError:
    HAS_PYGITHUB = False

class GitHubRepoTool(BaseTool):
    name = "github_repo"
    description = "Clone or manage GitHub repositories."

    def __init__(self):
        from ...services.github_service import GitHubService
        self.service = GitHubService()
        self.work_dir = os.getenv("REPO_WORK_DIR", "/tmp/repos")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"action": "clone", "repo_url": "https://github.com/user/repo", "branch": "main"}
        """
        action = input_data.get("action")
        repo_url = input_data.get("repo_url")
        
        if not action or not repo_url:
            return {"error": "Action and repo_url are required."}

        if action == "clone":
            return self.service.clone_repo(repo_url, input_data.get("branch", "main"), self.work_dir)
        else:
            return {"error": f"Unknown action: {action}"}


class GitHubMetricsTool(BaseTool):
    name = "github_metrics"
    description = "Fetch statistics and metrics from a GitHub repository."

    def __init__(self):
        from ...services.github_service import GitHubService
        self.service = GitHubService()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: {"action": "commit_history|pr_metrics|issue_stats|churn", "repo_name": "user/repo"}
        """
        if not HAS_PYGITHUB:
            return {"error": "PyGithub library is not installed."}
        
        action = input_data.get("action")
        repo_name = input_data.get("repo_name")

        if not repo_name:
            return {"error": "Repo name (owner/repo) is required."}

        if action == "commit_history":
            return self.service.get_commit_stats(repo_name)
        elif action == "pr_metrics":
            return self.service.get_pr_stats(repo_name)
        elif action == "issue_stats":
            return self.service.get_issue_stats(repo_name)
        elif action == "churn":
            return self.service.compute_code_churn(repo_name)
        else:
            return {"error": f"Unknown action: {action}"}
