import os
from typing import Dict, Any, List
try:
    from jira import JIRA
    HAS_JIRA = True
except ImportError:
    JIRA = None
    HAS_JIRA = False

class JiraService:
    def __init__(self):
        self.server = os.getenv("JIRA_SERVER")
        self.email = os.getenv("JIRA_EMAIL")
        self.token = os.getenv("JIRA_API_TOKEN")
        
        if HAS_JIRA and self.server and self.email and self.token:
            self.jira = JIRA(server=self.server, basic_auth=(self.email, self.token))
        else:
            self.jira = None

    def _check_connection(self):
        if not HAS_JIRA: return {"error": "Jira library not installed"}
        if not self.jira: return {"error": "Jira credentials not configured"}
        return None

    def fetch_sprint_velocity(self, board_id: int) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        
        try:
            sprints = self.jira.sprints(board_id, state="closed", maxResults=5)
            velocities = []
            
            for sprint in sprints:
                # Calculate velocity from Done issues
                # Note: JIRA API complex for history, using custom field for points usually (customfield_10026 is standard-ish)
                issues = self.jira.search_issues(f'sprint = {sprint.id} AND status = Done')
                points = sum([getattr(i.fields, 'customfield_10026', 0) or 0 for i in issues])
                velocities.append({"sprint": sprint.name, "points": points})
                
            avg = sum(v["points"] for v in velocities) / len(velocities) if velocities else 0
            return {
                "velocity_history": velocities,
                "average_velocity": round(avg, 2)
            }
        except Exception as e:
            return {"error": str(e)}

    def fetch_issue_statistics(self, board_id: int) -> Dict[str, Any]:
        """Get stats for current active sprint."""
        err = self._check_connection()
        if err: return err

        try:
            sprints = self.jira.sprints(board_id, state="active")
            if not sprints: return {"error": "No active sprint found"}
            
            sprint = sprints[0]
            issues = self.jira.search_issues(f'sprint = {sprint.id}')
            
            total = len(issues)
            by_status = {}
            for i in issues:
                st = i.fields.status.name
                by_status[st] = by_status.get(st, 0) + 1
                
            return {
                "active_sprint": sprint.name,
                "total_issues": total,
                "status_breakdown": by_status
            }
        except Exception as e:
            return {"error": str(e)}

    def fetch_bug_density(self, project_key: str) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        
        try:
            # bugs / total issues in last 30 days
            bugs = self.jira.search_issues(f'project = {project_key} AND issuetype = Bug AND created >= -30d').total
            total = self.jira.search_issues(f'project = {project_key} AND created >= -30d').total
            
            density = (bugs / total) * 100 if total > 0 else 0
            return {
                "bug_count_30d": bugs,
                "total_issues_30d": total,
                "bug_density_percent": round(density, 2)
            }
        except Exception as e:
            return {"error": str(e)}

    def fetch_backlog_summary(self, project_key: str) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        
        try:
            issues = self.jira.search_issues(f'project = {project_key} AND statusCategory != Done', maxResults=50)
            return {
                "backlog_count": len(issues),
                "high_priority": len([i for i in issues if getattr(i.fields.priority, 'name', '') in ['High', 'Critical']])
            }
        except Exception as e:
            return {"error": str(e)}

    # --- Bidirectional Sync Write Methods ---

    def create_sprint(self, board_id: int, name: str, start_date: str, end_date: str) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        try:
            # Jira API expects dates in ISO 8601 format
            # name, start_date, end_date, board_id
            sprint = self.jira.create_sprint(name, board_id, startDate=start_date, endDate=end_date)
            return {"id": sprint.id, "name": sprint.name}
        except Exception as e:
            return {"error": str(e)}

    def create_issue(self, project_key: str, sprint_id: str, summary: str, description: str) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description or '',
                'issuetype': {'name': 'Story'},
                'customfield_10020': int(sprint_id) # customfield_10020 is typically the sprint field in Jira Cloud
            }
            # Many Jira instances use different custom field IDs for sprint. 
            # If 10020 fails, we create the issue unassigned and move it.
            try:
                issue = self.jira.create_issue(fields=issue_dict)
            except Exception:
                # Fallback: create then add to sprint
                del issue_dict['customfield_10020']
                issue = self.jira.create_issue(fields=issue_dict)
                self.jira.add_issues_to_sprint(sprint_id, [issue.key])
                
            return {"key": issue.key, "id": issue.id}
        except Exception as e:
            return {"error": str(e)}

    def update_issue_status(self, issue_key: str, status: str) -> Dict[str, Any]:
        err = self._check_connection()
        if err: return err
        try:
            # Kanban transitions in Jira are highly variable based on workflows.
            # Map common SK statuses to common Jira transitions.
            transitions = self.jira.transitions(issue_key)
            target_name = ""
            
            # Map standard Major SK to common Jira states
            # Major SK: backlog, todo, in_progress, done
            if status == "backlog": target_name = "backlog"
            elif status == "todo": target_name = "to do"
            elif status == "in_progress": target_name = "in progress"
            elif status == "done": target_name = "done"
            
            # Find the transition ID by partial text match
            transition_id = None
            for t in transitions:
                t_name = t['name'].lower()
                t_to = t['to']['name'].lower()
                if target_name in t_name or t_to == target_name:
                    transition_id = t['id']
                    break
            
            # Fallback: try broader matching for backlog (some boards call it "Open" or "New")
            if not transition_id and status == "backlog":
                for t in transitions:
                    t_to = t['to']['name'].lower()
                    if t_to in ["backlog", "open", "new", "to do"]:
                        transition_id = t['id']
                        break
                    
            if transition_id:
                self.jira.transition_issue(issue_key, transition_id)
                return {"status": "success", "issue": issue_key, "transition": target_name}
            else:
                available = [f"{t['name']} -> {t['to']['name']}" for t in transitions]
                return {"error": f"No valid transition found to move '{issue_key}' to '{status}'. Available: {available}"}
        except Exception as e:
            return {"error": str(e)}

    def get_issue_status(self, issue_key: str) -> Dict[str, Any]:
        """Pull the current status of an issue FROM Jira."""
        err = self._check_connection()
        if err: return err
        try:
            issue = self.jira.issue(issue_key)
            jira_status = issue.fields.status.name.lower()
            
            # Map Jira status names back to Major SK statuses
            if jira_status in ["backlog", "open", "new", "reopened"]:
                sk_status = "backlog"
            elif jira_status in ["to do", "selected for development"]:
                sk_status = "todo"
            elif jira_status in ["in progress", "in review", "in development"]:
                sk_status = "in_progress"
            elif jira_status in ["done", "closed", "resolved", "complete"]:
                sk_status = "done"
            else:
                sk_status = "backlog"  # Default fallback
            
            return {"jira_status": issue.fields.status.name, "sk_status": sk_status, "issue_key": issue_key}
        except Exception as e:
            return {"error": str(e)}
