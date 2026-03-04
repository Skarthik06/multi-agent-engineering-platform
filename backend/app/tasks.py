from .orchestration.graph import WorkFlowManager
from .rag.ingestion import IngestionService
from .db.base import SessionLocal
from .db.models import AgentExecution, CodeReview, TestRun
import time
import json

def run_orchestration_task(task_input: str, user_id: int = None):
    """
    Execute the orchestration workflow as a background task.
    Persists agent execution results to the database.
    """
    print(f"Starting orchestration task for: {task_input}")
    db = SessionLocal()
    
    # Create execution record
    execution = AgentExecution(
        agent_name="supervisor",
        status="running",
        result={"task": task_input}
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)
    
    try:
        manager = WorkFlowManager(execution_id=execution.id)
        result = manager.invoke(task_input)
        
        # Extract messages for simple result
        messages = result.get("messages", [])
        final_msg = messages[-1].content if messages else "No response."
        
        # Determine which agent responded
        agent_name = "supervisor"
        if "Scrum Master:" in final_msg:
            agent_name = "scrum_master"
        elif "Code Reviewer:" in final_msg:
            agent_name = "code_reviewer"
            # Save code review to DB
            _save_code_review(db, final_msg, result.get("artifacts", {}), user_id)
        elif "QA Agent:" in final_msg:
            agent_name = "qa"
            # Save test run to DB
            _save_test_run(db, final_msg, result.get("artifacts", {}))
        elif "API Agent:" in final_msg:
            agent_name = "api_integration"
        
        # Update execution record
        execution.agent_name = agent_name
        execution.status = "completed"
        execution.result = {
            "task": task_input,
            "response": final_msg,
            "agent": agent_name
        }
        db.commit()
        
        return {
            "status": "completed",
            "result": final_msg,
            "agent": agent_name,
            "execution_id": execution.id,
            "full_state": {k: str(v) for k, v in result.items()}
        }
    except Exception as e:
        print(f"Orchestration failed: {e}")
        execution.status = "failed"
        execution.result = {"task": task_input, "error": str(e)}
        db.commit()
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()


def _save_code_review(db, message: str, artifacts: dict, user_id: int = None):
    """Save code review findings to the CodeReview table."""
    try:
        review_data = artifacts.get("code_review", {})
        issues = review_data.get("issues", [])
        
        # Determine severity from issues
        severity = "info"
        if any(i.get("severity") == "critical" for i in issues if isinstance(i, dict)):
            severity = "critical"
        elif any(i.get("severity") == "warning" for i in issues if isinstance(i, dict)):
            severity = "warning"
        elif len(issues) > 0:
            severity = "warning"
        
        review = CodeReview(
            pr_id=f"console-{int(time.time())}",
            issues=issues if issues else [{"summary": message}],
            severity=severity,
            author_id=user_id
        )
        db.add(review)
        db.commit()
    except Exception as e:
        print(f"Failed to save code review: {e}")


def _save_test_run(db, message: str, artifacts: dict):
    """Save test run results to the TestRun table."""
    try:
        qa_data = artifacts.get("qa_report", {})
        
        # Extract pass/fail from agent results or message heuristics
        exec_results = qa_data.get("results", {})
        exit_code = exec_results.get("exit_code", -1) if isinstance(exec_results, dict) else -1
        
        # Count from QA output if available
        passed = qa_data.get("passed", 1 if exit_code == 0 else 0)
        failed = qa_data.get("failed", 0 if exit_code == 0 else 1)
        
        # Try to extract coverage from message or artifacts
        coverage = qa_data.get("coverage", 0.0)
        if coverage == 0.0 and "coverage" in message.lower():
            # Try basic extraction: "Coverage: 85%" or "85% coverage"
            import re
            match = re.search(r'(\d+(?:\.\d+)?)\s*%?\s*coverage', message.lower())
            if match:
                coverage = float(match.group(1))
        
        run = TestRun(
            repository_id=None,  # From console, no repo linked
            coverage=coverage,
            passed=passed,
            failed=failed
        )
        db.add(run)
        db.commit()
    except Exception as e:
        print(f"Failed to save test run: {e}")


def run_ingestion_task(file_path: str):
    """
    Execute file ingestion as a background task.
    """
    print(f"Starting ingestion task for: {file_path}")
    db = SessionLocal()
    try:
        service = IngestionService(db)
        
        if file_path.endswith((".py", ".js", ".ts", ".go", ".md")):
            # Single file: read content and ingest
            import os as _os
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            service.ingest_file(file_path, content)
        else:
            # Directory: walk and ingest all supported files
            service.ingest_directory(file_path)
             
        return {"status": "completed", "file": file_path}
    except Exception as e:
        print(f"Ingestion failed: {e}")
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()
