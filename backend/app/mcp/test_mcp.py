from .registry import ToolRegistry
from .tools.core import StaticAnalysisTool, DependencyCheckTool, CodebaseSearchTool
from .tools.agile import StoryGeneratorTool, SprintPlannerTool
from .tools.dev import TestCaseGeneratorTool
from ..db.base import engine
from ..db.models import Base
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_mcp_framework():
    print("Testing MCP Framework...", flush=True)
    db = SessionLocal()
    
    try:
        # 1. Initialize Registry
        registry = ToolRegistry(db)
        
        # 2. Register Tools
        registry.register_tool(StaticAnalysisTool())
        registry.register_tool(DependencyCheckTool())
        registry.register_tool(StoryGeneratorTool())
        registry.register_tool(SprintPlannerTool())
        registry.register_tool(TestCaseGeneratorTool())
        # CodebaseSearch needs retrieval service, skipping for simple unit test or mocking
        # registry.register_tool(CodebaseSearchTool(None)) 

        # 3. List Tools
        print("\nRegistered Tools:", flush=True)
        tools = registry.list_tools()
        for name, desc in tools.items():
            print(f" - {name}: {desc}", flush=True)

        # 4. Execute Static Analysis
        print("\nExecuting Static Analysis...", flush=True)
        code_sample = "def foo():\n    print('hello')\n    eval('1+1')"
        result = registry.execute_tool("static_analysis", {"code": code_sample, "language": "python"})
        print(f"Result: {result}", flush=True)
        
        if "issues" in result and len(result["issues"]) > 0:
            print("SUCCESS: Static Analysis found issues.", flush=True)
        else:
            print("FAILURE: Static Analysis did not find issues.", flush=True)

        # 5. Execute Dependency Check
        print("\nExecuting Dependency Check...", flush=True)
        reqs = "fastapi==0.100.0\nuvicorn"
        result = registry.execute_tool("dependency_check", {"file_content": reqs})
        print(f"Result: {result}", flush=True)

        if result.get("count") == 2:
             print("SUCCESS: Dependency Check parsed correctly.", flush=True)
        else:
             print("FAILURE: Dependency Check parsing error.", flush=True)

        # 6. Verify Audit Log (via DB check would be best, but we'll assume execute_tool logic holds if no error)
        # We could query the DB here to be sure
        from ..db.models import AuditLog
        from sqlalchemy import desc
        last_log = db.query(AuditLog).order_by(desc(AuditLog.id)).first()
        if last_log and last_log.action == "execute_tool:dependency_check":
             print(f"SUCCESS: Audit log created for {last_log.action}", flush=True)
        else:
             print("WARNING: Audit log not found or mismatch.", flush=True)

    except Exception as e:
        print(f"MCP Test Failed: {e}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_mcp_framework()
