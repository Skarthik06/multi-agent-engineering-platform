import os
from datetime import datetime, timedelta
from typing import Dict, Any, List
try:
    from github import Github, Repository
    from github.GithubException import GithubException
    HAS_PYGITHUB = True
except ImportError:
    Github = None
    Repository = None
    GithubException = None
    HAS_PYGITHUB = False

class GitHubService:
    def __init__(self, token: str = None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        if self.token and HAS_PYGITHUB:
            self.g = Github(self.token)
        else:
            self.g = None

    def _parse_repo_name(self, name_or_url: str) -> str:
        """Extract 'owner/repo' from a URL or return as is."""
        if "github.com" in name_or_url:
            # Handle https://github.com/owner/repo or git@github.com:owner/repo.git
            parts = name_or_url.replace(".git", "").split("/")
            return f"{parts[-2]}/{parts[-1]}"
        return name_or_url

    def _get_repo(self, repo_name: str):
        if not HAS_PYGITHUB:
            return None, "PyGithub not installed."
        if not self.g:
            return None, "GitHub token not configured."
        
        full_name = self._parse_repo_name(repo_name)
        try:
            return self.g.get_repo(full_name), None
        except Exception as e:
            return None, str(e)

    def get_commit_stats(self, repo_name: str, days: int = 30) -> Dict[str, Any]:
        repo, error = self._get_repo(repo_name)
        if error: return {"error": error}
        
        since = datetime.now() - timedelta(days=days)
        commits = repo.get_commits(since=since)
        
        total = commits.totalCount
        authors = {}
        
        # Sample first 100 for author stats to avoid rate limits on huge repos
        for c in commits[:100]:
            author = c.commit.author.name
            authors[author] = authors.get(author, 0) + 1
            
        return {
            "period_days": days,
            "total_commits": total,
            "active_authors": len(authors),
            "top_authors": dict(sorted(authors.items(), key=lambda x: x[1], reverse=True)[:5])
        }

    def get_pr_stats(self, repo_name: str) -> Dict[str, Any]:
        repo, error = self._get_repo(repo_name)
        if error: return {"error": error}

        pulls = repo.get_pulls(state='all', sort='created', direction='desc')
        
        total_analyzed = 0
        merged_count = 0
        latencies = []
        
        # Analyze last 50 PRs
        for pr in pulls[:50]:
            total_analyzed += 1
            if pr.merged and pr.merged_at and pr.created_at:
                merged_count += 1
                hours = (pr.merged_at - pr.created_at).total_seconds() / 3600
                latencies.append(hours)
        
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        
        return {
            "analyzed_count": total_analyzed,
            "merged_count": merged_count,
            "avg_merge_latency_hours": round(avg_latency, 2)
        }

    def get_issue_stats(self, repo_name: str) -> Dict[str, Any]:
        repo, error = self._get_repo(repo_name)
        if error: return {"error": error}

        # Open issues
        open_issues = repo.get_issues(state='open')
        total_open = open_issues.totalCount
        
        # Closed issues (last 30 days)
        since = datetime.now() - timedelta(days=30)
        closed_issues = repo.get_issues(state='closed', since=since)
        total_closed = closed_issues.totalCount
        
        # Calculate velocity (issues closed per day)
        velocity = total_closed / 30
        
        return {
            "open_issues": total_open,
            "closed_last_30d": total_closed,
            "resolution_velocity_daily": round(velocity, 2)
        }

    def compute_code_churn(self, repo_name: str) -> Dict[str, Any]:
        """
        Estimate churn by looking at additions/deletions in recent commits.
        Using last 20 commits.
        """
        repo, error = self._get_repo(repo_name)
        if error: return {"error": error}

        commits = repo.get_commits()
        additions = 0
        deletions = 0
        count = 0
        
        for c in commits[:20]:
            stats = c.stats
            additions += stats.additions
            deletions += stats.deletions
            count += 1
            
        return {
            "analyzed_commits": count,
            "total_additions": additions,
            "total_deletions": deletions,
            "churn_ratio": round(deletions / additions, 2) if additions > 0 else 0
        }

    def clone_repo(self, repo_url: str, branch: str, work_dir: str) -> Dict[str, Any]:
        """Clone a repository using git CLI."""
        import subprocess
        import shutil
        
        repo_name = repo_url.split("/")[-1].replace(".git", "")
        target_path = os.path.join(work_dir, repo_name)

        if os.path.exists(target_path):
             # For now, simplistic approach: remove and re-clone
            try:
                shutil.rmtree(target_path)
            except Exception as e:
                return {"error": f"Failed to clean existing directory: {str(e)}"}

        try:
             # Use subprocess for cloning to avoid complex git library dependencies for now
            subprocess.check_call(["git", "clone", "-b", branch, repo_url, target_path])
            return {"status": "success", "path": target_path, "message": f"Cloned {repo_url} to {target_path}"}
        except subprocess.CalledProcessError as e:
            return {"error": f"Git clone failed: {str(e)}"}
        except Exception as e:
            return {"error": f"An unexpected error occurred: {str(e)}"}
