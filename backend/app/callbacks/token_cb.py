from langchain_core.callbacks import BaseCallbackHandler
from typing import Any, Dict, List
from ..db.base import SessionLocal
from ..db.models import TokenUsage
import math

class TokenCallbackHandler(BaseCallbackHandler):
    def __init__(self, agent_name: str, execution_id: int = None):
        self.agent_name = agent_name
        self.execution_id = execution_id
    
    def on_llm_end(self, response: Any, **kwargs: Any) -> None:
        """Collect token usage."""
        try:
            # LangChain standardizes usage in llm_output
            # e.g. response.llm_output['token_usage'] -> {'total_tokens': 100, ...}
            
            # Check standard location
            usage = {}
            model_name = "unknown"
            
            if response.llm_output:
                usage = response.llm_output.get("token_usage", {})
                model_name = response.llm_output.get("model_name", "unknown")
            
            # If not found, check generations (common for ChatGoogleGenerativeAI)
            if not usage and response.generations:
                # Iterate through generations to find usage_metadata
                for gen_list in response.generations:
                    for gen in gen_list:
                        if hasattr(gen, 'message') and hasattr(gen.message, 'usage_metadata'):
                            meta = gen.message.usage_metadata
                            if meta:
                                usage = {
                                    "prompt_tokens": meta.get("input_tokens", 0),
                                    "completion_tokens": meta.get("output_tokens", 0)
                                }
                                break
                    if usage: break
            
            if not usage:
                return

            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            
            cost = self._calculate_cost(model_name, input_tokens, output_tokens)
            
            self._save_usage(model_name, input_tokens, output_tokens, cost)
        except Exception as e:
            print(f"Token Tracking Error: {e}")

    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        # Pricing per 1M tokens
        # Fallback defaults
        input_rate = 0.0
        output_rate = 0.0
        
        m = model.lower()
        if "gpt-4o-mini" in m:
            input_rate = 0.15
            output_rate = 0.60
        elif "gpt-4o" in m:
            input_rate = 5.00
            output_rate = 15.00
        elif "gemini-1.5-flash" in m:
            input_rate = 0.075
            output_rate = 0.30
        elif "gemini-1.5-pro" in m:
            input_rate = 3.50
            output_rate = 10.50
        elif "gemini-2.0-flash" in m:
            # Experimental - assume free or similar to 1.5 flash
            input_rate = 0.0
            output_rate = 0.0
        elif "gemini-2.5" in m:
             # Assume free for preview/experimental
             input_rate = 0.0
             output_rate = 0.0
        
        cost = (input_tokens / 1_000_000 * input_rate) + (output_tokens / 1_000_000 * output_rate)
        return cost

    def _save_usage(self, model: str, input_tokens: int, output_tokens: int, cost: float):
        db = SessionLocal()
        try:
            record = TokenUsage(
                agent_name=self.agent_name,
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost,
                execution_id=self.execution_id
            )
            db.add(record)
            db.commit()
        except Exception as e:
            print(f"Failed to save token usage: {e}")
            db.rollback()
        finally:
            db.close()
