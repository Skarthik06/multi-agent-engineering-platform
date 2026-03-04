from ..mcp.registry import ToolRegistry
from ..mcp.tools.core import StaticAnalysisTool, DependencyCheckTool
from ..mcp.tools.agile import StoryGeneratorTool, SprintPlannerTool
from ..mcp.tools.dev import TestCaseGeneratorTool
from ..mcp.tools.sandbox import SandboxExecutorTool
from .code_review import CodeReviewAgent
from .qa import QAAgent
from .scrum_master import ScrumMasterAgent
from .api_integration import APIIntegrationAgent
from ..db.base import engine
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class MockSlackTool:
    name = "slack_tool"
    description = "Mock slack tool"
    def __init__(self):
        self.last_call = None
    def run(self, input_data):
        self.last_call = input_data
        return {"status": "mock_sent"}

def test_agents():
    print("Testing Agents...", flush=True)
    db = SessionLocal()
    
    try:
        # 1. Setup Registry
        registry = ToolRegistry(db)
        registry.register_tool(StaticAnalysisTool())
        registry.register_tool(DependencyCheckTool())
        registry.register_tool(StoryGeneratorTool())
        registry.register_tool(SprintPlannerTool())
        registry.register_tool(TestCaseGeneratorTool())
        registry.register_tool(SandboxExecutorTool())
        
        # Register Mock Slack
        mock_slack = MockSlackTool()
        registry.register_tool(mock_slack)

        # 2. Test Code Review Agent
        print("\n--- Testing Code Review Agent ---", flush=True)
        reviewer = CodeReviewAgent(registry)
        review_task = {
            "file_path": "bad_code.py", 
            "code": "def test():\n    eval('import os')"
        }
        result = reviewer.run(review_task)
        print(f"Review Result: {result.get('summary')}", flush=True)
        if "eval" in str(result.get("findings")):
             print("SUCCESS: Detected eval usage.", flush=True)

        # 3. Test QA Agent
        print("\n--- Testing QA Agent ---", flush=True)
        qa = QAAgent(registry)
        qa_task = {
            "file_path": "math_util.py",
            "code": "def add(a, b): return a + b"
        }
        result = qa.run(qa_task)
        print(f"QA Status: {result.get('status')}", flush=True)
        if result.get("generated_test_code"):
             print("SUCCESS: Generated test code.", flush=True)

        # 4. Test Scrum Master Agent
        print("\n--- Testing Scrum Master Agent ---", flush=True)
        scrum = ScrumMasterAgent(registry)
        # Force high risk by low velocity
        scrum_task = {
            "feature_description": "User can view profile page. User can edit profile. User can delete profile.",
            "team_velocity": 5 # Low velocity to force High utilization
        }
        result = scrum.run(scrum_task)
        print(f"Sprint Risk: {result.get('risk_level')}", flush=True)
        if result.get("sprint_plan"):
             print("SUCCESS: Generated sprint plan.", flush=True)
        
        if result.get('risk_level') in ["High", "Critical"]:
            if mock_slack.last_call:
                print(f"SUCCESS: Slack Alert Triggered! Title: {mock_slack.last_call.get('title')}", flush=True)
            else:
                print("FAILURE: Risk is High but Slack Alert NOT triggered!", flush=True)

        # 5. Test API Integration Agent
        print("\n--- Testing API Integration Agent ---", flush=True)
        api_agent = APIIntegrationAgent(registry)
        api_task = {
            "spec_content": '{"info": {"title": "Test API"}, "servers": [{"url": "http://api.test"}]}'
        }
        result = api_agent.run(api_task)
        print(f"Generated Code Length: {len(result.get('generated_code', ''))}", flush=True)
        if "Test API" in str(result):
             print("SUCCESS: Parsed API spec.", flush=True)

    except Exception as e:
        print(f"Agent Test Failed: {e}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_agents()
