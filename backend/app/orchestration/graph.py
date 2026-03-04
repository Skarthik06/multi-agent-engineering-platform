from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .state import AgentState
from .supervisor import SupervisorAgent
from ..agents.scrum_master import ScrumMasterAgent
from ..agents.api_integration import APIIntegrationAgent
from ..agents.code_review import CodeReviewAgent
from ..agents.qa import QAAgent
from ..mcp.registry import ToolRegistry
from ..mcp.tools.core import StaticAnalysisTool, DependencyCheckTool, CodebaseSearchTool
from ..mcp.tools.agile import StoryGeneratorTool, SprintPlannerTool
from ..mcp.tools.dev import TestCaseGeneratorTool, SchemaMapperTool
from ..mcp.tools.sandbox import SandboxExecutorTool
from ..mcp.tools.github_tool import GitHubRepoTool, GitHubMetricsTool
from ..mcp.tools.jira import JiraTool
from ..mcp.tools.slack import SlackTool
from ..rag.retrieval import RetrievalService
from ..db.base import SessionLocal
import json

class WorkFlowManager:
    def __init__(self, execution_id: int = None):
        # 1. Initialize DB Session and Registry
        self.db = SessionLocal()
        self.registry = ToolRegistry(self.db)
        
        # 2. Register Tools
        self.registry.register_tool(StaticAnalysisTool())
        self.registry.register_tool(DependencyCheckTool())
        self.registry.register_tool(CodebaseSearchTool(RetrievalService(self.db)))
        self.registry.register_tool(StoryGeneratorTool(execution_id=execution_id))
        self.registry.register_tool(SprintPlannerTool())
        self.registry.register_tool(TestCaseGeneratorTool(execution_id=execution_id))
        self.registry.register_tool(SchemaMapperTool())
        self.registry.register_tool(SandboxExecutorTool())
        self.registry.register_tool(GitHubRepoTool())
        self.registry.register_tool(GitHubMetricsTool())
        self.registry.register_tool(JiraTool())
        self.registry.register_tool(SlackTool())
        
        # 3. Initialize Agents
        self.scrum_agent = ScrumMasterAgent(self.registry, execution_id=execution_id)
        self.api_agent = APIIntegrationAgent(self.registry, execution_id=execution_id)
        self.review_agent = CodeReviewAgent(self.registry, execution_id=execution_id)
        self.qa_agent = QAAgent(self.registry, execution_id=execution_id)
        self.supervisor = SupervisorAgent(execution_id=execution_id)
        
        # 4. Build Graph
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        # Define Nodes
        workflow.add_node("Supervisor", self._supervisor_node)
        workflow.add_node("ScrumMaster", self._scrum_node)
        workflow.add_node("APIIntegration", self._api_node)
        workflow.add_node("CodeReviewer", self._review_node)
        workflow.add_node("QA", self._qa_node)
        
        # Define Edges
        workflow.set_entry_point("Supervisor")
        
        workflow.add_conditional_edges(
            "Supervisor",
            self._route_supervisor,
            {
                "ScrumMaster": "ScrumMaster",
                "APIIntegration": "APIIntegration",
                "CodeReviewer": "CodeReviewer",
                "QA": "QA",
                "FINISH": END
            }
        )
        
        workflow.add_edge("ScrumMaster", "Supervisor")
        workflow.add_edge("APIIntegration", "Supervisor")
        workflow.add_edge("CodeReviewer", "Supervisor")
        workflow.add_edge("QA", "Supervisor")
        
        return workflow.compile()

    # --- Node Functions ---
    
    def _supervisor_node(self, state: AgentState):
        # Supervisor doesn't modify state heavily, just routing logic happens in conditional edge
        # But we could have it summarize here. For now, pass.
        return {}

    def _route_supervisor(self, state: AgentState):
        return self.supervisor.route(state)

    def _scrum_node(self, state: AgentState):
        messages = state.get("messages", [])
        last_msg = messages[-1].content
        
        # Simple extraction of "feature_description"
        task = {"feature_description": last_msg}
        
        result = self.scrum_agent.run(task)
        
        # Format sprint plan for output
        sprint_plan = result.get('sprint_plan', [])
        stories_text = "\n".join([f"- {s['title']} ({s['points']} pts): {s['description']}" for s in sprint_plan])
        
        output_msg = f"Scrum Master: I have planned the sprint.\nStatus: {result.get('status')}\nRisk: {result.get('risk_level')}\n\nStories:\n{stories_text}"
        return {
            "messages": [AIMessage(content=output_msg)],
            "artifacts": {"scrum_plan": result}
        }

    def _api_node(self, state: AgentState):
        messages = state.get("messages", [])
        last_msg = messages[-1].content
        
        task = {"spec_content": last_msg} # Assumption: user pasted spec
        
        result = self.api_agent.run(task)
        
        output_msg = f"API Agent: I have generated the client code for {result.get('spec_title')}."
        return {
             "messages": [AIMessage(content=output_msg)],
             "artifacts": {"api_client": result}
        }

    def _review_node(self, state: AgentState):
        messages = state.get("messages", [])
        last_msg = messages[-1].content
        
        # Try to find code in artifacts first, or message
        artifacts = state.get("artifacts", {})
        code = artifacts.get("api_client", {}).get("generated_code")
        
        if not code:
            code = last_msg # Fallback
            
        task = {"code": code, "file_path": "submitted_code.py"}
        
        result = self.review_agent.run(task)
        
        output_msg = f"Code Reviewer: {result.get('summary')}"
        return {
             "messages": [AIMessage(content=output_msg)],
             "artifacts": {"code_review": result}
        }

    def _qa_node(self, state: AgentState):
        # QA needs code to test
        artifacts = state.get("artifacts", {})
        code = artifacts.get("api_client", {}).get("generated_code")
        
        if not code:
            # Maybe provided in message?
            messages = state.get("messages", [])
            code = messages[-1].content

        task = {"code": code, "file_path": "code_to_test.py"}
        
        result = self.qa_agent.run(task)
        
        # Include test code in output for experiment visibility
        qa_report = result.get('qa_report', {}) # This might need adjustment based on QAAgent.run return
        # QAAgent.run returns: {"status": "completed", "test_file": ..., "test_code": ..., "results": ...}
        # Let's check QAAgent.run implementation in next step if needed, but assuming standard return structure
        
        output_msg = f"QA Agent: Tests finished with status {result.get('status')}\n\nGenerated Tests:\n{result.get('generated_test_code', 'No code generated')}"
        return {
             "messages": [AIMessage(content=output_msg)],
             "artifacts": {"qa_report": result}
        }

    def invoke(self, input_text: str):
        return self.graph.invoke({"messages": [HumanMessage(content=input_text)]})
