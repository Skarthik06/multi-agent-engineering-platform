# 🏷 MAJOR SK — Enterprise Project Plan
**Multi-Agent Engineering Intelligence Platform**
*Retrieval-Augmented Collaboration · DevOps Integrations · Lifecycle Analytics*

---

## 1️⃣ Enterprise Vision

This system is **not** a chatbot.

It is a **collaborative, memory-augmented, multi-agent engineering intelligence layer** that autonomously evaluates, improves, and reports on software systems across development workflows.

It behaves like a virtual engineering team:

| Role | Agent | Primary Capabilities |
|------|-------|---------------------|
| 👨‍💻 Senior Developer | Code Review Agent | Security scanning, CWE detection, architecture validation, code quality grading |
| 🧪 QA Engineer | QA Agent | LLM test generation, sandbox execution, edge case identification |
| 📋 Scrum Master | Scrum Master Agent | Story generation, sprint planning, risk analysis, velocity tracking |
| 🔌 Integration Engineer | API Integration Agent | OpenAPI parsing, schema validation, client code generation |

All coordinated under a structured orchestration engine using **LangGraph**.

**Primary LLM**: Gemini (Google AI) — `gemini-2.0-flash` for reasoning, `gemini-embedding-001` for embeddings.

---

## 2️⃣ Current Implementation Status

### ✅ Fully Implemented

| Component | Status | Key Files |
|-----------|--------|-----------|
| Docker Infrastructure | ✅ 5 services (db, redis, backend, worker, frontend) | `docker-compose.yml` |
| PostgreSQL + pgvector | ✅ 14 models, vector search | `db/models.py`, `db/base.py` |
| JWT Auth + RBAC | ✅ Admin/Developer/Viewer roles | `auth.py`, `middleware.py` |
| RAG Pipeline | ✅ tree-sitter parse → Gemini embed → pgvector store → cosine search | `rag/` directory |
| Code Review Agent | ✅ 8-category LLM analysis (security, CWE, quality grade, architecture) | `agents/code_review.py` |
| QA Agent | ✅ LLM test generation + sandbox execution | `agents/qa.py` |
| Scrum Master Agent | ✅ Story generation + sprint planning + risk analysis | `agents/scrum_master.py` |
| API Integration Agent | ✅ OpenAPI parsing + client code generation | `agents/api_integration.py` |
| LangGraph Orchestration | ✅ Supervisor routing + agent graph | `orchestration/` |
| MCP Tool Layer | ✅ 7 tool modules (core, dev, agile, github, jira, sandbox, slack) | `mcp/tools/` |
| GitHub Integration | ✅ Repo analysis, commit trends, PR metrics, code churn | `services/github_service.py` |
| Jira Integration | ✅ Bidirectional sync, sprint creation, status mapping | `services/jira_service.py` |
| Slack Integration | ✅ Critical alerts for security/risk findings | `services/slack_service.py` |
| Evaluation Framework | ✅ 3 experiments (Security, QA, Sprint) with scoring | `experiments/` |
| Knowledge Base UI | ✅ Semantic search, source browser, ingest pipeline, activity feed | `KnowledgeBase.js` |
| Agent Console UI | ✅ 4-tab IDE with Code Review, QA, Scrum, API panels | `AgentConsole.js` |
| Dashboard | ✅ Stats, recent activity, project overview | `Dashboard.js` |
| Audit Logging | ✅ Action tracking with user attribution | `AuditLog.js` |
| Token Usage Tracking | ✅ Per-agent cost tracking via callbacks | `callbacks/token_cb.py` |

### ⚠️ Partially Implemented

| Component | Current State | What's Missing |
|-----------|--------------|----------------|
| Test Coverage Measurement | Pass/fail tracking only | Actual `pytest-cov` integration for real % |
| Sprint Board | Basic Kanban with Jira sync | Drag-and-drop, swimlanes, burndown chart |
| Code Reviews Page | List view of saved reviews | Diff viewer, inline comments, approval workflow |
| Agent Executions | Basic history table | Execution replay, comparison, trend charts |

---

## 3️⃣ Complete Enterprise Architecture

### 🔷 Layer 1 — Infrastructure & Deployment

**5 containerized services** with health checks, restart policies, and volume persistence.

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Frontend   │  │   Backend    │  │    Worker     │
│  React :3000 │  │ FastAPI :8000│  │  RQ Consumer  │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                  │
       └────────┬────────┴──────────────────┘
                │
    ┌───────────┴───────────┐
    │                       │
┌───┴────┐           ┌─────┴──────┐
│  PostgreSQL        │   Redis     │
│  pgvector :5432    │   :6379     │
│  14 tables         │   Task Queue│
└────────┘           └────────────┘
```

**Database Models** (14 tables):
`User`, `Project`, `Repository`, `AgentExecution`, `AuditLog`, `Sprint`, `Story`, `TestRun`, `CodeReview`, `VectorMemory`, `GitHubAnalysis`, `JiraSprint`, `JiraIssue`, `SystemSettings`, `TokenUsage`

### 🔷 Layer 2 — Identity & Security Governance

- JWT authentication with role isolation
- RBAC: Admin / Developer / Viewer
- Tool-level permission enforcement via MCP registry
- API key isolation in environment variables
- Audit logging on all state-changing operations
- Agent confidence scoring in outputs

### 🔷 Layer 3 — Memory & Intelligence Backbone (RAG)

**Pipeline**: Source Code → tree-sitter AST → Logical Chunks → Gemini Embedding (768-dim) → pgvector → Cosine Similarity Search

Three structured memory domains:

#### 3.1 Code Memory
- Repository cloned from GitHub or ingested directly
- Parsed using **tree-sitter** (Python, JavaScript, TypeScript, Go)
- Logically chunked into functions, classes, and blocks
- Embedded using `gemini-embedding-001` (768-dim truncated)
- Stored in PostgreSQL pgvector
- Retrieved via cosine similarity search
- **Purpose**: Enable context-aware reasoning across the entire codebase

#### 3.2 Documentation Memory
Stores:
- OpenAPI / Swagger specs
- Architecture docs and design decisions
- Coding standards and security guidelines
- README files and inline documentation
- **Purpose**: Reduce hallucination and enforce compliance by grounding LLM responses in structured documentation

#### 3.3 Agile Memory
Ingested from Jira MCP tool. Stores:
- Sprint velocity history
- Story completion rate
- Bug density and recurrence
- Retrospective summaries
- Estimation deviations
- **Purpose**: Enable data-driven sprint risk modeling and estimation accuracy improvements

**Current Stats**: 14 files indexed, 38 chunks, semantic search operational.

### 🔷 Layer 4 — MCP Tool Abstraction Layer

All external systems accessed through registered MCP tools. Agents **NEVER** directly access GitHub API, Jira API, Slack API, or the database.

```
Agent → MCP Tool → External Service → Structured JSON
```

This ensures: Clean architecture, governance enforcement, tool-level security, modular extensibility.

Each tool: Validates input → Enforces RBAC → Logs execution → Handles pagination → Returns structured JSON.

#### GitHub MCP Tool (`github_tool.py`)
- `clone_repository()` — Clone and index a repository
- `fetch_commit_history()` — Commit trends and contributor stats
- `fetch_pr_metrics()` — PR review latency and merge rates
- `fetch_issue_stats()` — Issue velocity and label analysis
- `compute_code_churn()` — File-level change frequency analysis

#### Jira MCP Tool (`jira.py`)
- `fetch_sprint_velocity()` — Sprint capacity and delivery metrics
- `fetch_issue_statistics()` — Issue type distribution and status breakdown
- `fetch_bug_density()` — Bug rate per sprint or component
- `fetch_story_completion_rate()` — Done vs committed ratio
- `fetch_backlog_summary()` — Backlog size and ageing analysis
- `fetch_issue_ageing()` — Time-in-status tracking

#### Slack MCP Tool (`slack.py`)
- `send_vulnerability_alert()` — Critical security findings
- `send_sprint_risk_notification()` — High-risk sprint warnings
- `send_coverage_summary()` — Test coverage improvements

#### Core Tools (`core.py`, `dev.py`, `agile.py`, `sandbox.py`)
- `StaticAnalysisTool` — Code pattern analysis
- `DependencyCheckTool` — Package vulnerability scanning
- `CodebaseSearchTool` — RAG-powered semantic search
- `TestCaseGeneratorTool` — LLM test generation
- `SchemaMapperTool` — API schema validation
- `StoryGeneratorTool` — Feature → User Stories
- `SprintPlannerTool` — Sprint capacity allocation
- `SandboxExecutorTool` — Isolated code execution in Docker

### 🔷 Layer 5 — Multi-Agent System

All agents powered by Gemini LLM for structured reasoning. **No mock fallbacks** — agents return errors if LLM is unavailable.

#### 👨‍💻 Code Review Agent
**Responsibilities**:
- Security vulnerability detection (SQL injection, XSS, path traversal)
- Hardcoded secret detection (API keys, passwords, tokens)
- CWE vulnerability classification
- Dependency risk analysis
- Architecture validation
- Complexity analysis (cyclomatic, cognitive)
- Code smell detection
- Code quality grading (A-F)

**Outputs**:
- Structured JSON report with 8 analysis categories
- Severity categorization (Critical / High / Medium / Low)
- Confidence score per finding
- Remediation suggestions with code examples

**Evaluation Metrics**:
- Detection rate (known vulnerability injection)
- False positive rate
- Compliance percentage

#### 🧪 QA Agent
**Responsibilities**:
- LLM test generation (unittest / pytest)
- Edge case identification
- Sandbox execution in Docker container
- Assertion validation and import checking
- Flaky test detection

**Outputs**:
- Generated test files with assertions
- Execution output (stdout/stderr + exit code)
- Pass/fail status with test count

**Evaluation Metrics**:
- Test count and assertion coverage
- Edge case coverage percentage
- Coverage before/after comparison

#### 📋 Scrum Master Agent
**Responsibilities**:
- Convert features to user stories with acceptance criteria
- Estimate story points based on complexity
- Compute sprint allocation against team velocity
- Predict sprint risk
- Send Slack alerts for high-risk sprints

**Risk Formula**:
`Risk = (Story Complexity ÷ Historical Velocity) × Bug Density Factor × Delay Deviation Factor`

Uses Jira MCP + Agile Memory + LLM reasoning.

**Evaluation Metrics**:
- Story count and description quality
- Point estimation reasonableness
- Sprint utilization percentage

#### 🔌 API Integration Agent
**Responsibilities**:
- Parse OpenAPI / Swagger specs
- Validate schema compliance
- Detect breaking changes between versions
- Generate integration scaffolding / client code

**Outputs**:
- Compliance score
- Suggested improvements
- API risk assessment
- Generated client code

### 🔷 Layer 6 — LangGraph Orchestration

Supervisor-routed multi-agent workflow:

```
User Task → Supervisor Agent (LLM-based routing)
                    ↓
    ┌───────────────┼───────────────┐
    ↓               ↓               ↓
Code Review    QA Agent      Scrum Master
  Agent                        Agent
    ↓               ↓               ↓
    └───────────────┼───────────────┘
                    ↓
              API Integration
                  Agent
                    ↓
           Executive Summary
                    ↓
              Slack + Dashboard
```

Direct agent invocation endpoints also available for speed-critical paths:
- `POST /agents/code-review`
- `POST /agents/qa`
- `POST /agents/scrum-planner`
- `POST /agents/api-integration`

### 🔷 Layer 7 — DevOps Integrations

| Integration | Direction | Capabilities |
|-------------|-----------|-------------|
| **GitHub** | Inbound | Repo cloning, commit analysis, PR metrics, contributor stats, code churn, issue velocity |
| **Jira** | Bidirectional | Sprint creation/sync, story push, status pull, velocity tracking |
| **Slack** | Outbound | Security alerts, sprint risk notifications, coverage summaries |

### 🔷 Layer 8 — Dashboard & Analytics (12 Pages)

| Page | Route | Features |
|------|-------|----------|
| Dashboard | `/dashboard` | Stats overview, recent activity, project health |
| Agent Console | `/console` | 4-tab IDE (Code Review, QA, Scrum, API) with execution history |
| Projects | `/projects` | Project CRUD, GitHub analysis, Jira sprint creation |
| Jira Integrator | `/jira` | Jira connection config, sprint analytics |
| Sprint Board | `/sprints/:id` | Kanban board with bidirectional Jira sync |
| Code Reviews | `/reviews` | Saved review history with severity filters |
| Test Runs | `/test-runs` | Pass rate gauge, expandable cards with test code/output |
| Evaluation | `/evaluation` | 3-experiment suite with radial scores, category breakdown |
| Knowledge Base | `/knowledge` | Semantic search, source browser, ingest pipeline |
| Agent Executions | `/executions` | Execution history with results |
| Audit Log | `/audit` | System-wide action audit trail |
| Login | `/login` | JWT authentication |

**Dashboard Analytics Displays**:
- Agent execution timeline
- Coverage growth trends
- Sprint risk trends
- Vulnerability heatmap
- Repository health index
- Confidence scoring
- Token usage analytics
- Integration activity logs

Provides **executive-level visibility** into engineering operations.

### 🔷 Evaluation Framework

| Experiment | Category | What It Measures |
|-----------|----------|-----------------|
| Code Review Security | Security | SQL injection detection, eval() detection, hardcoded secrets, CWE codes |
| QA Test Generation | Quality | Test count, import validation, assertion checks, edge case coverage |
| Sprint Planning | Planning | Story generation, point estimation, risk analysis, utilization % |

All experiments use **direct agent invocation** (bypass WorkFlowManager) for speed. Suite completes in ~28 seconds.

### 🔷 Observability & Monitoring

Logs and tracks:
- Tool invocations (input, output, duration)
- Agent execution duration and status
- Token usage per agent per request
- Errors and retries with stack traces
- Integration failures (GitHub, Jira, Slack API errors)

Exposes admin-level analytics dashboard.

### 🔷 Cost Governance

| Parameter | Value |
|-----------|-------|
| LLM Model | Gemini 2.0 Flash (cost-effective) |
| Embedding | Gemini Embedding 001 (768-dim truncated from 3072) |
| Budget | $5 target |

**Controls**:
- Token usage tracking per agent via `TokenUsage` model + LangChain callback
- Hard spending limit enforcement
- RAG chunk limitation (top-k retrieval, not full corpus)
- Prompt trimming (context window optimization)
- Response caching via Redis
- Async batching via Redis Queue + Worker container

**Expected**: Multiple months of controlled development usage within $5 budget.

### 🔷 Docker Production Hardening

- Separate containers per concern (backend, worker, frontend, db, redis)
- Database volume persistence across restarts
- Health checks on all services
- Restart policies for crash recovery
- Worker isolation for sandbox execution (code runs in subprocess, not main thread)
- No secrets in source code — all via `.env` environment variables

---

## 4️⃣ Proposed New Integrations

The following integrations would elevate Major SK from a development tool to a full **engineering operations platform**.

### 🟣 Integration 1 — CI/CD Pipeline Analytics

**Why**: The platform reviews code and generates tests but has no visibility into whether builds pass or deployments succeed.

**Proposed**:
- Connect to **GitHub Actions** / **Jenkins** / **GitLab CI** via API
- Track build success/failure rates, deployment frequency, mean time to recovery
- New MCP Tool: `CICDTool` with `fetch_pipeline_status()`, `get_build_history()`, `get_deployment_frequency()`
- New DB Model: `PipelineRun` (status, duration, trigger, commit_sha)
- New Frontend Page: **CI/CD Dashboard** with build trend charts
- Agent Enhancement: Code Review Agent flags code changes that historically cause build failures

---

### 🟣 Integration 2 — SonarQube / Code Quality Metrics

**Why**: The Code Review Agent provides LLM-based analysis but lacks integration with industry-standard static analysis tools.

**Proposed**:
- Connect to **SonarQube** or **SonarCloud** API
- Pull code smells, technical debt ratio, duplicated code %, maintainability index
- New MCP Tool: `SonarQubeTool` with `fetch_quality_gate()`, `get_issues_by_severity()`, `get_coverage_metrics()`
- Merge SonarQube findings with LLM review for comprehensive quality reports
- Dashboard widget showing quality gate status per project

---

### 🟣 Integration 3 — Confluence / Documentation Hub

**Why**: The RAG system can ingest code but has no way to pull team documentation, architecture decisions, or design specs.

**Proposed**:
- Connect to **Confluence** API to fetch pages by space
- Auto-ingest architecture docs, design decisions, runbooks into Knowledge Base
- New MCP Tool: `ConfluenceTool` with `fetch_pages()`, `search_content()`, `get_space_tree()`
- Agents use documentation context for more informed reviews and planning
- Knowledge Base UI shows "Documentation" as a source type alongside "Code"

---

### 🟣 Integration 4 — Prometheus / Grafana Observability

**Why**: The platform monitors agent executions but has no visibility into production application health.

**Proposed**:
- Connect to **Prometheus** for metrics and **Grafana** for dashboards
- Pull error rates, latency percentiles, resource utilization from deployed applications
- New MCP Tool: `ObservabilityTool` with `query_metrics()`, `get_alerts()`, `get_slo_status()`
- Code Review Agent correlates code changes with production incidents
- New Dashboard section: **Production Health** with live metrics

---

### 🟣 Integration 5 — Email / Notification System

**Why**: Currently only Slack alerts exist. Teams need email summaries and configurable notification preferences.

**Proposed**:
- **SendGrid** or **SMTP** integration for email notifications
- Daily/weekly digest emails with sprint progress, security findings, test results
- User notification preferences (email, Slack, both, none)
- New service: `EmailService` with templates for each notification type
- Settings page for notification configuration

---

### 🟣 Integration 6 — Advanced Sprint Analytics & Burndown

**Why**: Sprint Board exists but lacks burndown charts, velocity trend lines, and predictive completion dates.

**Proposed**:
- Compute daily burndown data from story status transitions
- Velocity trend chart across last N sprints
- Scope creep detection (stories added mid-sprint)
- Sprint completion prediction using historical velocity
- New Frontend: `SprintAnalytics.js` with Chart.js / Recharts visualizations
- Enhanced Sprint Board with drag-and-drop and swimlanes

---

### 🟣 Integration 7 — Team & Contributor Analytics

**Why**: GitHub data exists but isn't surfaced as actionable team metrics.

**Proposed**:
- **Contributor leaderboard**: commits, PRs reviewed, code churn
- **Review bottleneck detection**: which PRs are blocked and why
- **Bus factor analysis**: identify single-contributor files
- **Workload distribution heatmap**
- New Frontend page: **Team Insights**
- Enhanced GitHub analysis with contributor-level breakdown

---

### 🟣 Integration 8 — Webhook / Event-Driven Architecture

**Why**: Currently all actions are user-initiated. The platform should react to events in real-time.

**Proposed**:
- **Incoming webhooks** from GitHub (PR opened, push), Jira (issue updated), Slack (commands)
- Auto-trigger Code Review Agent on new PRs
- Auto-trigger QA Agent when code is merged to main
- Auto-update Sprint Board when Jira stories change
- New endpoint: `POST /webhooks/github`, `POST /webhooks/jira`
- WebSocket support for real-time frontend updates

---

## 5️⃣ Enterprise Quality Attributes

| Attribute | How It's Achieved |
|-----------|------------------|
| ✔ Reliability | Docker health checks, restart policies, error handling |
| ✔ Security | JWT, RBAC, API key isolation, audit logging |
| ✔ Scalability | Worker container for async, Redis queue, modular agents |
| ✔ Maintainability | MCP abstraction, clean service layer, typed models |
| ✔ Observability | Token tracking, execution logging, audit trail |
| ✔ Extensibility | Tool registry pattern, pluggable agents |
| ✔ Governance | Role-based access, tool-level permissions |
| ✔ Intelligence | RAG-powered context, LLM reasoning, shared memory |
| ✔ Cost Control | Gemini Flash (cost-effective), token tracking, embedding truncation |

---

## 🏁 Summary

**Major SK** is a collaborative, memory-augmented, multi-agent engineering intelligence platform integrating:
- **GitHub** code analytics
- **Jira** agile management (bidirectional)
- **Slack** communication
- **RAG** semantic memory
- **LLM** autonomous reasoning
- **Evaluation** framework for measurable performance

Orchestrated via **MCP tool abstraction** and **LangGraph workflows**, deployed in a **production-grade Docker architecture** under controlled AI governance using **Google Gemini**.

**8 proposed integrations** (CI/CD, SonarQube, Confluence, Prometheus, Email, Sprint Analytics, Team Insights, Webhooks) would extend the platform into a comprehensive engineering operations system.
