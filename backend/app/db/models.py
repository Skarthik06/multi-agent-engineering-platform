from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from .base import Base

# --- Core Tables ---

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="developer") # developer, admin, qa_lead
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    projects = relationship("Project", back_populates="owner")
    audit_logs = relationship("AuditLog", back_populates="user")
    code_reviews = relationship("CodeReview", back_populates="author")

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
    jira_project_key = Column(String, nullable=True) # Linked Jira Project (e.g. SCRUM)
    jira_board_id = Column(Integer, nullable=True)   # Linked Jira Board ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="projects")
    repositories = relationship("Repository", back_populates="project")
    sprints = relationship("Sprint", back_populates="project")

class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    name = Column(String, index=True, nullable=False)
    url = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="repositories")
    test_runs = relationship("TestRun", back_populates="repository")

class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String, index=True, nullable=False)
    status = Column(String, default="pending") # pending, running, completed, failed
    result = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # System actions can be null
    action = Column(String, nullable=False)
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="audit_logs")

# --- Lifecycle Tables ---

class Sprint(Base):
    __tablename__ = "sprints"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    jira_sprint_id = Column(String, nullable=True)   # Linked Atlassian Sprint ID
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    velocity = Column(Integer, default=0)
    status = Column(String, default="planned") # planned, active, completed

    project = relationship("Project", back_populates="sprints")
    stories = relationship("Story", back_populates="sprint")

class Story(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, index=True)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    jira_issue_key = Column(String, nullable=True)   # Linked Atlassian Issue Key
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    points = Column(Integer, default=0)
    status = Column(String, default="backlog") # backlog, todo, in_progress, done

    sprint = relationship("Sprint", back_populates="stories")

class TestRun(Base):
    __tablename__ = "test_runs"

    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    coverage = Column(Float, default=0.0)
    passed = Column(Integer, default=0)
    failed = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    repository = relationship("Repository", back_populates="test_runs")

class CodeReview(Base):
    __tablename__ = "code_reviews"

    id = Column(Integer, primary_key=True, index=True)
    pr_id = Column(String, index=True, nullable=True)  # PR ID or URL, not unique — multiple reviews per PR allowed
    issues = Column(JSON, nullable=True) # List of issues found
    severity = Column(String, default="info")
    author_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Agent or human
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    author = relationship("User", back_populates="code_reviews")

# --- Vector Memory Table ---

class VectorMemory(Base):
    __tablename__ = "vector_memory"

    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(String, index=True, nullable=False) # code, doc, sprint
    source_id = Column(String, index=True, nullable=False) # reference ID
    chunk_text = Column(Text, nullable=False)
    embedding = Column(Vector(768)) # Gemini default dimension
    metadata_json = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

# --- DevOps / Integration Tables ---

class GitHubAnalysis(Base):
    __tablename__ = "github_analyses"

    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    commit_count = Column(Integer, default=0)
    pr_count = Column(Integer, default=0)
    avg_pr_latency_hours = Column(Float, default=0.0)
    top_contributors = Column(JSON, nullable=True)
    issue_velocity = Column(Float, default=0.0)
    code_churn = Column(JSON, nullable=True)
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())

    repository = relationship("Repository")

class JiraSprint(Base):
    __tablename__ = "jira_sprints"

    id = Column(Integer, primary_key=True, index=True)
    jira_id = Column(String, index=True, nullable=False)
    name = Column(String, nullable=False)
    velocity = Column(Integer, default=0)
    completed_points = Column(Integer, default=0)
    committed_points = Column(Integer, default=0)
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class JiraIssue(Base):
    __tablename__ = "jira_issues"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    title = Column(String, nullable=False)
    status = Column(String, default="To Do")
    priority = Column(String, default="Medium")
    points = Column(Float, default=0.0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now())

class SystemSettings(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False)
    value = Column(String, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class TokenUsage(Base):
    __tablename__ = "token_usage"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String, index=True, nullable=False)
    model = Column(String, default="gpt-4o-mini")
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    execution_id = Column(Integer, ForeignKey("agent_executions.id"), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    execution = relationship("AgentExecution")
