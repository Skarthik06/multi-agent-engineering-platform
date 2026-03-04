from typing import Dict, Any, List
from .base import BaseAgent
from langchain_core.messages import SystemMessage, HumanMessage
import json

class CodeReviewAgent(BaseAgent):
    name = "code_review_agent"
    description = "Comprehensive code review: security, quality, performance, and architecture."

    REVIEW_SYSTEM_PROMPT = """You are an elite senior software engineer performing a production-grade code review.
Analyze the provided code and return a JSON object with this exact structure:

{
  "overall_score": <integer 1-10>,
  "summary": "<one-line overall assessment>",
  "security": {
    "risk_level": "<critical|high|medium|low|none>",
    "findings": [{"title": "...", "description": "...", "severity": "critical|high|medium|low", "line_hint": "..."}]
  },
  "vulnerabilities": {
    "count": <int>,
    "items": [{"title": "...", "description": "...", "severity": "critical|high|medium|low", "cwe": "CWE-XXX or null", "fix": "..."}]
  },
  "code_quality": {
    "grade": "<A|B|C|D|F>",
    "issues": [{"title": "...", "description": "...", "category": "naming|structure|readability|complexity|duplication"}]
  },
  "improvements": [{"title": "...", "description": "...", "priority": "high|medium|low", "effort": "quick-fix|moderate|significant"}],
  "suggestions": [{"title": "...", "description": "..."}],
  "performance": {
    "issues": [{"title": "...", "description": "...", "impact": "high|medium|low"}]
  },
  "best_practices": {
    "followed": ["..."],
    "violated": [{"practice": "...", "description": "..."}]
  },
  "architecture": {
    "observations": ["..."],
    "concerns": ["..."]
  }
}

Rules:
- Be thorough but realistic. Don't invent issues that aren't there.
- If code is clean, give it a high score and say so.
- Include specific line references when possible in line_hint.
- Return ONLY the JSON object, no markdown fencing, no explanation."""

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Starting comprehensive code review...")
        code = task.get("code")
        file_path = task.get("file_path", "submitted_code.py")

        if not code:
            return {"error": "No code provided for review."}

        if not self.llm:
            return {"error": "LLM not available. Please configure GEMINI_API_KEY or OPENAI_API_KEY."}

        # 1. RAG Context Retrieval
        self.log("Retrieving codebase context...")
        context_text = ""
        try:
            context_result = self.tool_registry.execute_tool(
                "codebase_search",
                {"query": code[:200], "k": 3, "source_type": "code"}
            )
            if "results" in context_result:
                snippets = [r.get("text", "")[:200] for r in context_result["results"]]
                context_text = "\n---\n".join(snippets)
                self.log(f"Found {len(snippets)} relevant context snippets.")
        except Exception as e:
            self.log(f"RAG retrieval skipped: {e}")

        # 2. LLM-powered comprehensive review
        self.log("Running LLM-powered comprehensive analysis...")
        try:
            human_content = f"File: {file_path}\n\nCode:\n```\n{code}\n```"
            if context_text:
                human_content += f"\n\nRelated codebase context (for reference):\n{context_text}"

            messages = [
                SystemMessage(content=self.REVIEW_SYSTEM_PROMPT),
                HumanMessage(content=human_content)
            ]
            response = self.llm.invoke(messages)
            content = response.content

            if isinstance(content, list):
                content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in content])

            # Clean markdown fencing
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            review = json.loads(content)
            self.log(f"Review complete. Score: {review.get('overall_score', '?')}/10")

            # 3. Slack alert on critical security
            sec_risk = review.get("security", {}).get("risk_level", "none")
            if sec_risk in ["critical", "high"]:
                self.tool_registry.execute_tool("slack_tool", {
                    "title": f"Critical Security Issue in {file_path}",
                    "message": f"Code review found {sec_risk} risk. Score: {review.get('overall_score')}/10. {review.get('summary', '')}",
                    "level": "critical"
                })

            return {
                "status": "completed",
                "file": file_path,
                "review": review,
                "summary": review.get("summary", "Review completed.")
            }
        except json.JSONDecodeError as e:
            self.log(f"Failed to parse LLM JSON response: {e}")
            # Return raw LLM text as fallback
            return {
                "status": "completed",
                "file": file_path,
                "review": None,
                "raw_review": content,
                "summary": "Review completed (raw format)."
            }
        except Exception as e:
            self.log(f"LLM review failed: {e}")
            return {"error": str(e)}
