from .base import BaseExperiment
from typing import Any, Dict
import json


class ScrumExperiment(BaseExperiment):
    def __init__(self):
        super().__init__("Scrum Sprint Planning Completeness")
        self.category = "planning"
        self.feature = "Build a dark mode toggle for the frontend with user preference persistence, system theme detection, and smooth CSS transition animations."
        self.velocity = 25

    async def setup(self) -> None:
        pass

    async def run(self) -> Any:
        from ..mcp.registry import ToolRegistry
        from ..mcp.tools.agile import StoryGeneratorTool, SprintPlannerTool
        from ..mcp.tools.slack import SlackTool
        from ..agents.scrum_master import ScrumMasterAgent
        from ..db.base import get_db

        db = next(get_db())
        registry = ToolRegistry(db)
        registry.register_tool(StoryGeneratorTool())
        registry.register_tool(SprintPlannerTool())
        registry.register_tool(SlackTool())

        agent = ScrumMasterAgent(registry)
        result = agent.run({"feature_description": self.feature, "team_velocity": self.velocity})
        return result

    async def evaluate(self, result: Any) -> Dict[str, Any]:
        stories = result.get("sprint_plan", [])
        risk_level = result.get("risk_level", "Unknown")
        total_pts = result.get("total_points", 0)
        utilization = result.get("utilization", 0)

        story_count = len(stories)
        has_descriptions = all(s.get("description") for s in stories) if stories else False
        has_points = all(s.get("points") for s in stories) if stories else False
        has_risk = risk_level != "Unknown"
        points_reasonable = 0 < total_pts <= self.velocity * 1.5 if total_pts else False

        score = 0
        if story_count >= 3: score += 25
        elif story_count >= 1: score += 10
        if has_descriptions: score += 25
        if has_points: score += 20
        if has_risk: score += 15
        if points_reasonable: score += 15

        return {
            "score": score,
            "story_count": story_count,
            "has_descriptions": has_descriptions,
            "has_point_estimates": has_points,
            "has_risk_analysis": has_risk,
            "risk_level": risk_level,
            "total_points": total_pts,
            "utilization": round(utilization * 100, 1) if utilization else 0,
            "points_are_reasonable": points_reasonable,
        }

    async def cleanup(self) -> None:
        pass
