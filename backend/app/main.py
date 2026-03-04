from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from redis import Redis
from rq import Queue
from rq.job import Job
from sqlalchemy.orm import Session
from sqlalchemy import func as sql_func
from datetime import timedelta, datetime
from typing import Optional, List

from .tasks import run_orchestration_task, run_ingestion_task
from .auth import create_access_token, get_current_active_user, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES, require_role
from .db.base import get_db
from .db.models import User, Project, Repository, AgentExecution, AuditLog, Sprint, Story, TestRun, CodeReview, VectorMemory, GitHubAnalysis, JiraSprint, JiraIssue, SystemSettings, TokenUsage
from .services.github_service import GitHubService
from .services.jira_service import JiraService
from .services.slack_service import SlackService
from .middleware import AuditMiddleware
import os

from .db.init_db import init_db

app = FastAPI(title="Major SK API", version="1.0.0")

@app.on_event("startup")
def on_startup():
    init_db()

# Redis Connection
redis_conn = Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
q = Queue(connection=redis_conn)

# Middleware
app.add_middleware(AuditMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# Pydantic Schemas
# ============================================================

class Token(BaseModel):
    access_token: str
    token_type: str

class OrchestrationRequest(BaseModel):
    task: str

class ProjectCreate(BaseModel):
    name: str

class RepositoryCreate(BaseModel):
    name: str
    url: str

class SprintCreate(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    velocity: int = 20

class StoryCreate(BaseModel):
    title: str
    description: Optional[str] = None
    points: int = 0

class StoryUpdate(BaseModel):
    status: Optional[str] = None
    title: Optional[str] = None
    points: Optional[int] = None

# ============================================================
# Auth Endpoints
# ============================================================

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return {"username": current_user.username, "role": current_user.role}

# ============================================================
# Orchestration & Jobs
# ============================================================

@app.post("/orchestrate")
def orchestrate_task_endpoint(
    request: OrchestrationRequest,
    current_user: User = Depends(require_role("admin"))
):
    try:
        job = q.enqueue(run_orchestration_task, request.task, current_user.id)
        return {
            "status": "queued",
            "job_id": job.get_id(),
            "message": "Task submitted successfully."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/jobs/{job_id}")
def get_job_status(job_id: str, current_user: User = Depends(get_current_active_user)):
    try:
        job = Job.fetch(job_id, connection=redis_conn)
        return {
            "job_id": job.get_id(),
            "status": job.get_status(),
            "result": job.result,
            "error": str(job.exc_info) if job.exc_info else None
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail="Job not found")

# ============================================================
# Ingestion
# ============================================================

@app.post("/ingest")
def ingest_file(
    file_path: str,
    current_user: User = Depends(require_role("admin"))
):
    try:
        job = q.enqueue(run_ingestion_task, file_path)
        return {"status": "queued", "job_id": job.get_id()}
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))

# ============================================================
# Evaluation
# ============================================================

@app.post("/evaluate")
async def run_evaluation(current_user: User = Depends(require_role("admin"))):
    from .experiments.runner import run_all_experiments
    results = await run_all_experiments()
    return results

# ============================================================
# Dashboard Stats (aggregated)
# ============================================================

@app.get("/dashboard/stats")
def dashboard_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    total_projects = db.query(sql_func.count(Project.id)).scalar() or 0
    total_sprints = db.query(sql_func.count(Sprint.id)).scalar() or 0
    active_sprints = db.query(sql_func.count(Sprint.id)).filter(Sprint.status == "active").scalar() or 0
    total_stories = db.query(sql_func.count(Story.id)).scalar() or 0
    open_stories = db.query(sql_func.count(Story.id)).filter(Story.status.in_(["backlog", "todo", "in_progress"])).scalar() or 0
    total_executions = db.query(sql_func.count(AgentExecution.id)).scalar() or 0
    total_reviews = db.query(sql_func.count(CodeReview.id)).scalar() or 0
    total_test_runs = db.query(sql_func.count(TestRun.id)).scalar() or 0

    # Average coverage from test runs
    avg_coverage = db.query(sql_func.avg(TestRun.coverage)).scalar() or 0

    return {
        "total_projects": total_projects,
        "total_sprints": total_sprints,
        "active_sprints": active_sprints,
        "total_stories": total_stories,
        "open_stories": open_stories,
        "total_executions": total_executions,
        "total_reviews": total_reviews,
        "total_test_runs": total_test_runs,
        "avg_coverage": round(float(avg_coverage), 1),
    }

# ============================================================
# Agent Executions
# ============================================================

@app.get("/agent-executions")
def list_agent_executions(
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    executions = db.query(AgentExecution).order_by(AgentExecution.created_at.desc()).limit(limit).all()
    return [{
        "id": e.id,
        "agent_name": e.agent_name,
        "status": e.status,
        "result": e.result,
        "created_at": e.created_at.isoformat() if e.created_at else None
    } for e in executions]

# ============================================================
# Direct Agent Invocation Endpoints
# ============================================================

class CodeReviewRequest(BaseModel):
    code: str
    file_name: Optional[str] = "submitted_code.py"

class QARequest(BaseModel):
    code: str
    language: str = "python"

class ScrumPlanRequest(BaseModel):
    feature_description: str
    velocity: int = 20

class APIIntegrationRequest(BaseModel):
    spec_content: str
    target_language: str = "python"

def _init_agent_stack(execution_id: int = None):
    """Initialize the full tool registry and agent set for direct invocation."""
    from .mcp.registry import ToolRegistry
    from .mcp.tools.core import StaticAnalysisTool, DependencyCheckTool, CodebaseSearchTool
    from .mcp.tools.agile import StoryGeneratorTool, SprintPlannerTool
    from .mcp.tools.dev import TestCaseGeneratorTool, SchemaMapperTool
    from .mcp.tools.sandbox import SandboxExecutorTool
    from .mcp.tools.github_tool import GitHubRepoTool, GitHubMetricsTool
    from .mcp.tools.jira import JiraTool
    from .mcp.tools.slack import SlackTool
    from .rag.retrieval import RetrievalService

    db_session = next(get_db())
    registry = ToolRegistry(db_session)
    registry.register_tool(StaticAnalysisTool())
    registry.register_tool(DependencyCheckTool())
    registry.register_tool(CodebaseSearchTool(RetrievalService(db_session)))
    registry.register_tool(StoryGeneratorTool(execution_id=execution_id))
    registry.register_tool(SprintPlannerTool())
    registry.register_tool(TestCaseGeneratorTool(execution_id=execution_id))
    registry.register_tool(SchemaMapperTool())
    registry.register_tool(SandboxExecutorTool())
    registry.register_tool(GitHubRepoTool())
    registry.register_tool(GitHubMetricsTool())
    registry.register_tool(JiraTool())
    registry.register_tool(SlackTool())
    return registry


@app.post("/agents/code-review")
def agent_code_review(
    req: CodeReviewRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    execution = AgentExecution(agent_name="code_review", status="running", result={"task": f"Review {req.file_name}"})
    db.add(execution)
    db.commit()
    db.refresh(execution)

    try:
        registry = _init_agent_stack(execution.id)
        from .agents.code_review import CodeReviewAgent
        agent = CodeReviewAgent(registry, execution_id=execution.id)
        result = agent.run({"code": req.code, "file_path": req.file_name})

        execution.status = "completed"
        execution.result = {"task": f"Review {req.file_name}", "response": result, "agent": "code_review"}
        db.commit()

        # Also save to CodeReview table
        findings = result.get("findings", [])
        severity = "info"
        if any(f.get("severity") == "critical" for f in findings if isinstance(f, dict)):
            severity = "critical"
        elif len(findings) > 0:
            severity = "warning"
        
        review = CodeReview(
            pr_id=f"console-{execution.id}",
            issues=findings if findings else [{"summary": result.get("summary", "No issues")}],
            severity=severity,
            author_id=current_user.id
        )
        db.add(review)
        db.commit()

        return {"execution_id": execution.id, "agent": "code_review", **result}
    except Exception as e:
        execution.status = "failed"
        execution.result = {"error": str(e)}
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agents/qa")
def agent_qa(
    req: QARequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    execution = AgentExecution(agent_name="qa", status="running", result={"task": "Generate tests"})
    db.add(execution)
    db.commit()
    db.refresh(execution)

    try:
        registry = _init_agent_stack(execution.id)
        from .agents.qa import QAAgent
        agent = QAAgent(registry, execution_id=execution.id)
        result = agent.run({"code": req.code, "file_path": "code_to_test.py"})

        execution.status = "completed"
        execution.result = {"task": "Generate tests", "response": result, "agent": "qa"}
        db.commit()

        # Save test run
        exit_code = result.get("execution_output", {}).get("exit_code", -1) if isinstance(result.get("execution_output"), dict) else -1
        test_run = TestRun(
            repository_id=None,
            coverage=0.0,
            passed=1 if exit_code == 0 else 0,
            failed=0 if exit_code == 0 else 1
        )
        db.add(test_run)
        db.commit()

        return {"execution_id": execution.id, "agent": "qa", **result}
    except Exception as e:
        execution.status = "failed"
        execution.result = {"error": str(e)}
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agents/scrum-planner")
def agent_scrum_planner(
    req: ScrumPlanRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    execution = AgentExecution(agent_name="scrum_master", status="running", result={"task": req.feature_description[:80]})
    db.add(execution)
    db.commit()
    db.refresh(execution)

    try:
        registry = _init_agent_stack(execution.id)
        from .agents.scrum_master import ScrumMasterAgent
        agent = ScrumMasterAgent(registry, execution_id=execution.id)
        result = agent.run({"feature_description": req.feature_description, "team_velocity": req.velocity})

        execution.status = "completed"
        execution.result = {"task": req.feature_description[:80], "response": result, "agent": "scrum_master"}
        db.commit()

        return {"execution_id": execution.id, "agent": "scrum_master", **result}
    except Exception as e:
        execution.status = "failed"
        execution.result = {"error": str(e)}
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agents/api-integration")
def agent_api_integration(
    req: APIIntegrationRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    execution = AgentExecution(agent_name="api_integration", status="running", result={"task": "Generate API client"})
    db.add(execution)
    db.commit()
    db.refresh(execution)

    try:
        registry = _init_agent_stack(execution.id)
        from .agents.api_integration import APIIntegrationAgent
        agent = APIIntegrationAgent(registry, execution_id=execution.id)
        result = agent.run({"spec_content": req.spec_content, "target_language": req.target_language})

        execution.status = "completed"
        execution.result = {"task": "Generate API client", "response": result, "agent": "api_integration"}
        db.commit()

        return {"execution_id": execution.id, "agent": "api_integration", **result}
    except Exception as e:
        execution.status = "failed"
        execution.result = {"error": str(e)}
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agents/history")
def agent_history(
    agent_name: Optional[str] = None,
    limit: int = Query(10, le=50),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(AgentExecution).order_by(AgentExecution.created_at.desc())
    if agent_name:
        query = query.filter(AgentExecution.agent_name == agent_name)
    executions = query.limit(limit).all()
    return [{
        "id": e.id,
        "agent_name": e.agent_name,
        "status": e.status,
        "result": e.result,
        "created_at": e.created_at.isoformat() if e.created_at else None
    } for e in executions]

# ============================================================
# Audit Logs
# ============================================================

@app.get("/audit-logs")
def list_audit_logs(
    limit: int = Query(100, le=500),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()
    return [{
        "id": l.id,
        "user": l.user.username if l.user else "system",
        "action": l.action,
        "details": l.details,
        "timestamp": l.timestamp.isoformat() if l.timestamp else None
    } for l in logs]

# ============================================================
# Projects
# ============================================================

@app.post("/projects")
def create_project(project: ProjectCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    existing = db.query(Project).filter(Project.name == project.name).first()
    if existing:
         raise HTTPException(status_code=400, detail="Project already exists")
    
    new_project = Project(name=project.name, owner_id=current_user.id)
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return {"id": new_project.id, "name": new_project.name, "owner_id": new_project.owner_id}

@app.get("/projects")
def list_projects(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        projects = db.query(Project).all()
    else:
        projects = db.query(Project).filter(Project.owner_id == current_user.id).all()
        
    return [{
        "id": p.id,
        "name": p.name,
        "owner": p.owner.username,
        "repos": len(p.repositories),
        "sprints": len(p.sprints),
        "created_at": p.created_at.isoformat() if p.created_at else None
    } for p in projects]

@app.get("/projects/{project_id}")
def get_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return {
        "id": project.id,
        "name": project.name,
        "owner": project.owner.username,
        "jira_project_key": project.jira_project_key,
        "jira_board_id": project.jira_board_id,
        "repositories": [{"id": r.id, "name": r.name, "url": r.url} for r in project.repositories],
        "sprints": [{"id": s.id, "status": s.status, "velocity": s.velocity, "jira_sprint_id": s.jira_sprint_id} for s in project.sprints],
        "created_at": project.created_at.isoformat() if project.created_at else None
    }

@app.post("/projects/{project_id}/jira-link")
def link_jira_project(
    project_id: int,
    payload: dict,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Link a Major SK project to an Atlassian Jira Project + Board."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    project.jira_project_key = payload.get("project_key")
    project.jira_board_id = payload.get("board_id")
    
    db.commit()
    db.refresh(project)
    return {"status": "success", "message": f"Linked to Jira {project.jira_project_key}", "jira_project_key": project.jira_project_key}

# ============================================================
# Repositories
# ============================================================

@app.post("/projects/{project_id}/repositories")
def create_repository(
    project_id: int,
    repo: RepositoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    new_repo = Repository(project_id=project_id, name=repo.name, url=repo.url)
    db.add(new_repo)
    db.commit()
    db.refresh(new_repo)
    return {"id": new_repo.id, "name": new_repo.name, "url": new_repo.url, "project_id": project_id}

# ============================================================
# Sprints
# ============================================================

@app.get("/projects/{project_id}/sprints")
def list_sprints(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    sprints = db.query(Sprint).filter(Sprint.project_id == project_id).order_by(Sprint.id.desc()).all()
    return [{
        "id": s.id,
        "status": s.status,
        "velocity": s.velocity,
        "start_date": s.start_date.isoformat() if s.start_date else None,
        "end_date": s.end_date.isoformat() if s.end_date else None,
        "story_count": len(s.stories),
        "total_points": sum(st.points for st in s.stories)
    } for s in sprints]

@app.post("/projects/{project_id}/sprints")
def create_sprint(
    project_id: int,
    sprint: SprintCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    start_dt = datetime.fromisoformat(sprint.start_date) if sprint.start_date else datetime.utcnow()
    # Atlassian API strictly requires end_date > start_date. If we just calculate it from utcnow() it might be exactly identical if sprint.end_date is not passed.
    end_dt = datetime.fromisoformat(sprint.end_date) if sprint.end_date else (start_dt + timedelta(days=14))
    
    # 1) If Linked, Push to Jira FIRST
    jira_sprint_id = None
    if project.jira_board_id:
        from .services.jira_service import JiraService
        svc = JiraService()
        # Jira enforces a strict 30-character limit for Sprint names
        sprint_name = f"{project.name[:15]} - Sprint {len(project.sprints) + 1}"
        
        # Format dates for Jira API (ISO 8601 string)
        jira_start = start_dt.strftime("%Y-%m-%dT%H:%M:%S.000+0000")
        jira_end = end_dt.strftime("%Y-%m-%dT%H:%M:%S.000+0000")
        
        res = svc.create_sprint(board_id=project.jira_board_id, name=sprint_name, start_date=jira_start, end_date=jira_end)
        
        if "error" in res:
            raise HTTPException(status_code=502, detail=f"Failed to create Sprint in Jira: {res['error']}")
        jira_sprint_id = str(res["id"])
    
    # 2) Save to Major SK 
    new_sprint = Sprint(
        project_id=project_id,
        velocity=sprint.velocity,
        status="planned",
        jira_sprint_id=jira_sprint_id,
        start_date=start_dt,
        end_date=end_dt,
    )
    db.add(new_sprint)
    db.commit()
    db.refresh(new_sprint)
    return {"id": new_sprint.id, "status": new_sprint.status, "velocity": new_sprint.velocity, "jira_sprint_id": new_sprint.jira_sprint_id}

# ============================================================
# Stories
# ============================================================

@app.get("/sprints/{sprint_id}/stories")
def list_stories(sprint_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    stories = db.query(Story).filter(Story.sprint_id == sprint_id).all()
    return [{
        "id": s.id,
        "title": s.title,
        "description": s.description,
        "points": s.points,
        "status": s.status,
        "jira_issue_key": s.jira_issue_key
    } for s in stories]

@app.post("/sprints/{sprint_id}/stories")
def create_story(
    sprint_id: int,
    story: StoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    sprint = db.query(Sprint).filter(Sprint.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
        
    jira_issue_key = None
    if sprint.jira_sprint_id and sprint.project.jira_project_key:
        from .services.jira_service import JiraService
        svc = JiraService()
        res = svc.create_issue(
            project_key=sprint.project.jira_project_key,
            sprint_id=sprint.jira_sprint_id,
            summary=story.title,
            description=story.description
        )
        if "error" in res:
            raise HTTPException(status_code=502, detail=f"Failed to create Issue in Jira: {res['error']}")
        jira_issue_key = res["key"]
        
    new_story = Story(sprint_id=sprint_id, title=story.title, description=story.description, points=story.points, jira_issue_key=jira_issue_key)
    db.add(new_story)
    db.commit()
    db.refresh(new_story)
    return {"id": new_story.id, "title": new_story.title, "points": new_story.points, "status": new_story.status, "jira_issue_key": new_story.jira_issue_key}

@app.patch("/stories/{story_id}")
def update_story(
    story_id: int,
    update: StoryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    story = db.query(Story).filter(Story.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
        
    old_status = story.status
    
    if update.status is not None:
        story.status = update.status
    if update.title is not None:
        story.title = update.title
    if update.points is not None:
        story.points = update.points
        
    # Sync status to Jira if changed
    if update.status and old_status != update.status and story.jira_issue_key:
        from .services.jira_service import JiraService
        svc = JiraService()
        res = svc.update_issue_status(story.jira_issue_key, update.status)
        if "error" in res:
            # We don't fail the whole request because Jira transitions can be finicky.
            # We just log it (in a real system, would save to an integration error log table)
            print(f"JIRA SYNC ERROR: {res['error']}")
            
    db.commit()
    db.refresh(story)
    return {"id": story.id, "title": story.title, "points": story.points, "status": story.status, "jira_issue_key": story.jira_issue_key}

@app.post("/sprints/{sprint_id}/jira-sync")
def sync_sprint_from_jira(
    sprint_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Pull current statuses FROM Jira and update local stories."""
    sprint = db.query(Sprint).filter(Sprint.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    
    stories = db.query(Story).filter(Story.id != None, Story.sprint_id == sprint_id).all()
    linked_stories = [s for s in stories if s.jira_issue_key]
    
    if not linked_stories:
        return {"synced": 0, "message": "No Jira-linked stories in this sprint"}
    
    from .services.jira_service import JiraService
    svc = JiraService()
    
    updated = []
    errors = []
    for story in linked_stories:
        res = svc.get_issue_status(story.jira_issue_key)
        if "error" in res:
            errors.append({"story_id": story.id, "issue_key": story.jira_issue_key, "error": res["error"]})
            continue
        
        new_status = res["sk_status"]
        if story.status != new_status:
            old = story.status
            story.status = new_status
            updated.append({
                "story_id": story.id,
                "issue_key": story.jira_issue_key,
                "old_status": old,
                "new_status": new_status,
                "jira_status": res["jira_status"]
            })
    
    db.commit()
    return {"synced": len(updated), "updated": updated, "errors": errors}

# ============================================================
# Code Reviews
# ============================================================

@app.get("/code-reviews")
def list_code_reviews(
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    reviews = db.query(CodeReview).order_by(CodeReview.created_at.desc()).limit(limit).all()
    return [{
        "id": r.id,
        "pr_id": r.pr_id,
        "issues": r.issues,
        "severity": r.severity,
        "author": r.author.username if r.author else "agent",
        "created_at": r.created_at.isoformat() if r.created_at else None
    } for r in reviews]

# ============================================================
# Test Runs
# ============================================================

@app.get("/test-runs")
def list_test_runs(
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    runs = db.query(TestRun).order_by(TestRun.created_at.desc()).limit(limit).all()

    # Try to enrich with execution details
    result_list = []
    for r in runs:
        item = {
            "id": r.id,
            "repository": r.repository.name if r.repository else "direct",
            "coverage": r.coverage,
            "passed": r.passed,
            "failed": r.failed,
            "total": r.passed + r.failed,
            "pass_rate": round(r.passed / max(r.passed + r.failed, 1) * 100, 1),
            "status": "passed" if r.failed == 0 else "failed",
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "test_code": None,
            "execution_output": None,
            "language": "python",
        }
        # Find matching agent execution by timestamp proximity
        exec_row = db.query(AgentExecution).filter(
            AgentExecution.agent_name == "qa",
            AgentExecution.status == "completed"
        ).order_by(
            sql_func.abs(sql_func.extract('epoch', AgentExecution.created_at) - sql_func.extract('epoch', r.created_at))
        ).first()
        if exec_row and exec_row.result:
            result_data = exec_row.result if isinstance(exec_row.result, dict) else {}
            response = result_data.get("response", {})
            if isinstance(response, str):
                # response is the raw text — no structured data available
                response = {}
            if isinstance(response, dict):
                item["test_code"] = response.get("generated_test_code", None)
                exec_out = response.get("execution_output", {})
                if isinstance(exec_out, dict):
                    item["execution_output"] = exec_out.get("stdout", "")
                elif isinstance(exec_out, str):
                    item["execution_output"] = exec_out

        result_list.append(item)

    # Summary stats
    total_runs = len(result_list)
    total_passed = sum(r["passed"] for r in result_list)
    total_failed = sum(r["failed"] for r in result_list)
    avg_coverage = round(sum(r["coverage"] for r in result_list) / max(total_runs, 1), 1)
    overall_pass_rate = round(total_passed / max(total_passed + total_failed, 1) * 100, 1)

    return {
        "summary": {
            "total_runs": total_runs,
            "total_passed": total_passed,
            "total_failed": total_failed,
            "avg_coverage": avg_coverage,
            "overall_pass_rate": overall_pass_rate,
        },
        "runs": result_list
    }

# ============================================================
# Knowledge Base (RAG)
# ============================================================

@app.get("/knowledge/stats")
def knowledge_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    total_chunks = db.query(sql_func.count(VectorMemory.id)).scalar() or 0
    sources = db.query(VectorMemory.source_type, sql_func.count(VectorMemory.id)).group_by(VectorMemory.source_type).all()

    # Get unique files
    unique_files = db.query(sql_func.count(sql_func.distinct(VectorMemory.source_id))).scalar() or 0

    # Source files with chunk counts
    source_files = db.query(
        VectorMemory.source_id,
        VectorMemory.source_type,
        sql_func.count(VectorMemory.id).label("chunk_count"),
        sql_func.max(VectorMemory.timestamp).label("last_updated")
    ).group_by(VectorMemory.source_id, VectorMemory.source_type).order_by(
        sql_func.max(VectorMemory.timestamp).desc()
    ).limit(50).all()

    # Recent ingestions
    recent = db.query(VectorMemory).order_by(VectorMemory.timestamp.desc()).limit(10).all()

    return {
        "total_chunks": total_chunks,
        "unique_files": unique_files,
        "sources_breakdown": {s[0]: s[1] for s in sources},
        "source_files": [{
            "source_id": sf.source_id,
            "source_type": sf.source_type,
            "chunk_count": sf.chunk_count,
            "last_updated": sf.last_updated.isoformat() if sf.last_updated else None
        } for sf in source_files],
        "recent_ingestions": [{
            "id": r.id,
            "source_type": r.source_type,
            "source_id": r.source_id,
            "chunk_preview": r.chunk_text[:150] if r.chunk_text else "",
            "timestamp": r.timestamp.isoformat() if r.timestamp else None
        } for r in recent]
    }


@app.get("/knowledge/search")
def knowledge_search(
    q: str = Query(..., min_length=1),
    k: int = Query(5, le=20),
    source_type: str = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Semantic search across the knowledge base using vector similarity."""
    from .rag.retrieval import RetrievalService
    retrieval = RetrievalService(db)
    results = retrieval.search(query=q, k=k, source_type=source_type)
    return {"query": q, "count": len(results), "results": results}

# ============================================================
# GitHub Integration
# ============================================================

@app.post("/projects/{project_id}/github/analyze")
def analyze_github(
    project_id: int,
    repo_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    repo = db.query(Repository).filter(Repository.id == repo_id, Repository.project_id == project_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found in this project")
        
    service = GitHubService()
    
    # Run analysis steps - Use URL to robustly identify repo
    target = repo.url if repo.url and "github.com" in repo.url else repo.name
    
    commit_stats = service.get_commit_stats(target)
    if "error" in commit_stats:
        raise HTTPException(status_code=400, detail=commit_stats["error"])
        
    pr_stats = service.get_pr_stats(target)
    issue_stats = service.get_issue_stats(target)
    churn = service.compute_code_churn(target)
    
    # Store in DB
    analysis = GitHubAnalysis(
        repository_id=repo.id,
        commit_count=commit_stats.get("total_commits", 0),
        pr_count=pr_stats.get("analyzed_count", 0),
        avg_pr_latency_hours=pr_stats.get("avg_merge_latency_hours", 0.0),
        top_contributors=commit_stats.get("top_authors", {}),
        issue_velocity=issue_stats.get("resolution_velocity_daily", 0.0),
        code_churn=churn
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    
    return {"status": "success", "analysis_id": analysis.id, "data": analysis}

@app.get("/projects/{project_id}/github/stats")
def get_github_stats(
    project_id: int,
    repo_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Fetch latest analysis
    analysis = db.query(GitHubAnalysis).filter(GitHubAnalysis.repository_id == repo_id).order_by(GitHubAnalysis.analyzed_at.desc()).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this repository")
        
    return {
        "repository_id": analysis.repository_id,
        "analyzed_at": analysis.analyzed_at.isoformat(),
        "commits": analysis.commit_count,
        "prs": analysis.pr_count,
        "latency": analysis.avg_pr_latency_hours,
        "velocity": analysis.issue_velocity,
        "contributors": analysis.top_contributors,
        "churn": analysis.code_churn
    }

    return {
        "repository_id": analysis.repository_id,
        "analyzed_at": analysis.analyzed_at.isoformat(),
        "commits": analysis.commit_count,
        "prs": analysis.pr_count,
        "latency": analysis.avg_pr_latency_hours,
        "velocity": analysis.issue_velocity,
        "contributors": analysis.top_contributors,
        "churn": analysis.code_churn
    }

# ============================================================
# Jira Integration
# ============================================================

class JiraSyncRequest(BaseModel):
    board_id: int
    project_key: str

@app.post("/projects/{project_id}/jira/sync")
def sync_jira(
    project_id: int,
    request: JiraSyncRequest,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    service = JiraService()
    
    # 1. Sync Sprints
    velocity_data = service.fetch_sprint_velocity(request.board_id)
    if "error" in velocity_data:
        raise HTTPException(status_code=400, detail=velocity_data["error"])
        
    for v in velocity_data.get("velocity_history", []):
        # Check if exists
        # In real app, we'd need a unique ID from Jira for sprint, here using name as proxy due to simplified service
        sprint_name = v["sprint"]
        existing = db.query(JiraSprint).filter(JiraSprint.name == sprint_name).first()
        if not existing:
            new_sprint = JiraSprint(
                jira_id=f"bdd-{sprint_name}", # Placeholder ID
                name=sprint_name,
                completed_points=v["points"]
            )
            db.add(new_sprint)
            
    # 2. Sync Backlog/Issues (Summary)
    backlog = service.fetch_backlog_summary(request.project_key)
    if "error" in backlog:
         # Log error but don't fail entire sync if sprints worked
         pass
         
    # 3. Bug Density
    bugs = service.fetch_bug_density(request.project_key)
    
    # Save a SystemSetting or similar to track last sync? 
    # For now, just commit sprints
    db.commit()
    
    return {
        "status": "synced", 
        "sprints_synced": len(velocity_data.get("velocity_history", [])),
        "backlog_summary": backlog,
        "bug_density": bugs
    }

@app.get("/projects/{project_id}/jira/sprints")
def get_jira_sprints(
    project_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    sprints = db.query(JiraSprint).order_by(JiraSprint.timestamp.desc()).all()
    return [{
        "id": s.id,
        "name": s.name,
        "completed_points": s.completed_points,
        "timestamp": s.timestamp.isoformat() if s.timestamp else None
    } for s in sprints]

    return [{
        "id": s.id,
        "name": s.name,
        "completed_points": s.completed_points,
        "timestamp": s.timestamp.isoformat() if s.timestamp else None
    } for s in sprints]

# ============================================================
# Slack Integration
# ============================================================

class SlackTestRequest(BaseModel):
    message: str
    channel: Optional[str] = None

@app.post("/settings/slack/test")
def test_slack(
    request: SlackTestRequest,
    current_user: User = Depends(require_role("admin"))
):
    service = SlackService()
    result = service.send_message(request.message, channel=request.channel)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

# ============================================================
# Health
# ============================================================

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "backend"}

@app.get("/")
def read_root():
    return {"message": "Welcome to Major SK Engineering Intelligence Platform"}

# ============================================================
# Token Analytics
# ============================================================

@app.get("/analytics/tokens")
def get_token_usage_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    # Aggregate by model
    model_stats = db.query(
        TokenUsage.model, 
        sql_func.sum(TokenUsage.input_tokens), 
        sql_func.sum(TokenUsage.output_tokens),
        sql_func.sum(TokenUsage.cost_usd)
    ).group_by(TokenUsage.model).all()
    
    # Aggregate by agent
    agent_stats = db.query(
        TokenUsage.agent_name,
        sql_func.sum(TokenUsage.cost_usd)
    ).group_by(TokenUsage.agent_name).all()
    
    total_cost = db.query(sql_func.sum(TokenUsage.cost_usd)).scalar() or 0.0
    
    return {
        "total_cost_usd": total_cost,
        "models": [{"model": s[0], "input": s[1], "output": s[2], "cost": s[3]} for s in model_stats],
        "agents": [{"agent": s[0], "cost": s[1]} for s in agent_stats]
    }

@app.get("/analytics/tokens/timeline")
def get_token_usage_timeline(days: int = 7, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=days)
    usage = db.query(TokenUsage).filter(TokenUsage.timestamp >= cutoff).all()
    timeline = {}
    for u in usage:
        day = u.timestamp.date().isoformat()
        timeline[day] = timeline.get(day, 0.0) + u.cost_usd
        
    return [{"date": k, "cost": v} for k,v in sorted(timeline.items())]

@app.get("/analytics/coverage-trend")
def get_coverage_trend(days: int = 14, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=days)
    runs = db.query(TestRun).filter(TestRun.created_at >= cutoff).order_by(TestRun.created_at.asc()).all()
    
    # Group by day
    trend_data = {}
    for r in runs:
        if r.created_at and r.coverage is not None:
            day = r.created_at.date().isoformat()
            if day not in trend_data:
                trend_data[day] = []
            trend_data[day].append(r.coverage)
            
    result = []
    for day, coverages in sorted(trend_data.items()):
        avg_cov = sum(coverages) / len(coverages)
        result.append({"date": day, "coverage": round(avg_cov, 2)})
        
    return result

@app.get("/analytics/risk-trend")
def get_risk_trend(days: int = 14, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=days)
    reviews = db.query(CodeReview).filter(CodeReview.created_at >= cutoff).order_by(CodeReview.created_at.asc()).all()
    
    trend_data = {}
    for r in reviews:
        if r.created_at:
            day = r.created_at.date().isoformat()
            if day not in trend_data:
                trend_data[day] = {"critical": 0, "warning": 0, "info": 0, "total_issues": 0}
            
            trend_data[day][r.severity] += 1
            if r.issues and isinstance(r.issues, list):
                 trend_data[day]["total_issues"] += len(r.issues)
            
    result = []
    for day, counts in sorted(trend_data.items()):
        result.append({
            "date": day, 
            "critical": counts["critical"],
            "warning": counts["warning"],
            "total_issues": counts["total_issues"]
        })
        
    return result
# ============================================================
# Dashboard Analytics & Jira Integration
# ============================================================

from pydantic import BaseModel
class JiraSyncRequest(BaseModel):
    board_id: int
    project_key: str

@app.post("/jira/sync")
def sync_jira_data(request: JiraSyncRequest, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """Production endpoint to sync real Jira data into the database cache for Agents and Dashboard."""
    jira_svc = JiraService()
    
    # 1. Fetch active and recently closed sprints
    if not jira_svc.jira:
        raise HTTPException(status_code=400, detail="Jira credentials missing in environment.")
        
    try:
        sprints = jira_svc.jira.sprints(request.board_id, maxResults=5)
        synced_sprints = 0
        for s in sprints:
            # Upsert
            existing = db.query(JiraSprint).filter(JiraSprint.jira_id == str(s.id)).first()
            if not existing:
                existing = JiraSprint(jira_id=str(s.id))
                db.add(existing)
            
            existing.name = s.name
            
            # Extract basic data
            # Note: Atlassian API stores start/end differently, but we'll adapt roughly.
            if hasattr(s, 'startDate'):
                existing.start_date = s.startDate
            if hasattr(s, 'endDate'):
                existing.end_date = s.endDate
                
            # Get velocity points dynamically
            issues = jira_svc.jira.search_issues(f'sprint = {s.id}')
            done_points = sum([getattr(i.fields, 'customfield_10026', 0) or 0 for i in issues if getattr(i.fields.status, 'name', '') == 'Done'])
            total_points = sum([getattr(i.fields, 'customfield_10026', 0) or 0 for i in issues])
            
            existing.velocity = total_points if getattr(s, 'state', '') == 'closed' else existing.velocity
            existing.committed_points = total_points
            existing.completed_points = done_points
            
            synced_sprints += 1
            
        db.commit()
        return {"status": "success", "message": f"Synced {synced_sprints} real sprints from Jira."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jira Sync failed: {str(e)}")

@app.get("/analytics/sprints")
def get_dashboard_sprints(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Fetch recent Jira sprints or local sprints to display strictly on the dashboard."""
    # Try fetching JiraSprints first
    jira_sprints = db.query(JiraSprint).order_by(JiraSprint.start_date.desc().nulls_last()).limit(5).all()
    
    # Also fetch local Sprints
    local_sprints = db.query(Sprint).order_by(Sprint.start_date.desc().nulls_last()).limit(5).all()
    
    return {
        "jira_sprints": [
            {
                "id": js.id,
                "jira_id": js.jira_id,
                "name": js.name,
                "velocity": js.velocity,
                "completed_points": js.completed_points,
                "committed_points": js.committed_points,
                "start_date": js.start_date,
                "end_date": js.end_date
            } for js in jira_sprints
        ],
        "local_sprints": [
            {
                "id": ls.id,
                "status": ls.status,
                "velocity": ls.velocity,
                "start_date": ls.start_date,
                "end_date": ls.end_date
            } for ls in local_sprints
        ]
    }
