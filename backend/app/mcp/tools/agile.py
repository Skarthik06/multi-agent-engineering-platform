from typing import Dict, Any, List
from ..base import BaseTool
from ...llm import get_chat_model
from langchain_core.messages import SystemMessage, HumanMessage
import json

class StoryGeneratorTool(BaseTool):
    name = "story_generator"
    description = "Generate user stories from feature descriptions using LLM."

    def __init__(self, execution_id: int = None):
        self.llm = get_chat_model(agent_name=self.name, execution_id=execution_id)

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        feature_description = input_data.get("feature_description")
        if not feature_description:
            return {"error": "Feature description is required."}

        if not self.llm:
            return {"error": "LLM not available. Please configure GEMINI_API_KEY or OPENAI_API_KEY to generate stories."}

        try:
            messages = [
                SystemMessage(content="You are an expert Agile Product Owner. Generate 3 detailed user stories with acceptance criteria and point estimates (fibonacci) based on the feature description. Return a raw JSON array of objects with keys: title, description, points. Do not include markdown formatting or explanations."),
                HumanMessage(content=feature_description)
            ]
            response = self.llm.invoke(messages)
            content = response.content
            
            if isinstance(content, list):
                content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in content])
            
            # Clean up potential markdown code blocks if LLM adds them despite instructions
            if "```json" in content:
                content = content.replace("```json", "").replace("```", "")
            elif "```" in content:
                 content = content.replace("```", "")
            
            return {"raw_output": content.strip()}
        except Exception as e:
            return {"error": str(e)}

class SprintPlannerTool(BaseTool):
    name = "sprint_planner"
    description = "Plan a sprint based on velocity and backlog."

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        velocity = input_data.get("velocity", 20)
        backlog = input_data.get("backlog", [])
        
        # Simple greedy knapsack-like approach
        selected_stories = []
        current_points = 0
        
        for story in backlog:
            points = story.get("points", 0)
            if current_points + points <= velocity:
                selected_stories.append(story)
                current_points += points
        
        return {
            "sprint_plan": selected_stories,
            "total_points": current_points,
            "remaining_capacity": velocity - current_points
        }
