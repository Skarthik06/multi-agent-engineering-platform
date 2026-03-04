from typing import Dict, Any, List
from .base import BaseAgent
import json
import math

class ScrumMasterAgent(BaseAgent):
    name = "scrum_master_agent"
    description = "Plans sprints, breaks down stories, and estimates risk."

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Task input: {"feature_description": str, "team_velocity": int}
        """
        self.log("Starting Sprint Planning...")
        feature_desc = task.get("feature_description")
        velocity = task.get("team_velocity", 20)

        if not feature_desc:
            return {"error": "Feature description is required."}

        # 1. Generate Stories
        self.log("Breaking down feature into stories...")
        story_result = self.tool_registry.execute_tool(
            "story_generator",
            {"feature_description": feature_desc}
        )

        stories = []
        if "stories" in story_result:
             stories = story_result["stories"]
        elif "raw_output" in story_result:
             # Try to parse raw JSON output from LLM
             try:
                 stories = json.loads(story_result["raw_output"])
             except:
                 self.log(f"Failed to parse stories from raw output: {story_result['raw_output']}")

        if not stories:
            return {"error": "No stories generated."}

        self.log(f"Generated {len(stories)} stories.")

        # 2. Plan Sprint
        self.log("Assigning stories to sprint...")
        plan_result = self.tool_registry.execute_tool(
            "sprint_planner",
            {"backlog": stories, "velocity": velocity}
        )

        # 3. Risk Analysis (Formula driven)
        # Risk = (Total Points / Velocity) * ComplexityFactor
        # Simple heuristic: if total points > 80% of velocity, risk is High
        total_points = plan_result.get("total_points", 0)
        utilization = total_points / velocity if velocity > 0 else 1.0
        
        risk_level = "Low"
        if utilization > 0.9:
            risk_level = "Critical"
        elif utilization > 0.75:
            risk_level = "High"
        elif utilization > 0.5:
            risk_level = "Medium"

        self.log(f"Sprint Risk: {risk_level} ({utilization:.0%} utilization)")

        # Send Slack Alert if High/Critical
        if risk_level in ["High", "Critical"]:
            alert_msg = f"Sprint planned with {risk_level} risk! Utilization: {utilization:.0%}. Total Points: {total_points}"
            self.tool_registry.execute_tool(
                "slack_tool",
                {
                    "title": "Sprint Risk Alert",
                    "message": alert_msg,
                    "level": "error" if risk_level == "Critical" else "warning"
                }
            )

        return {
            "status": "planned",
            "sprint_plan": plan_result.get("sprint_plan"),
            "total_points": total_points,
            "risk_level": risk_level,
            "utilization": utilization
        }
