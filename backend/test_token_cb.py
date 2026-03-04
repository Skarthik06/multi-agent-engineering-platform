
import os
import sys

# Add app to path
sys.path.append("/app")

from app.callbacks.token_cb import TokenCallbackHandler
from app.llm import get_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.callbacks import CallbackManager

def main():
    print("Testing token_cb.py with gemini-2.5-flash...", flush=True)
    try:
        # 1. Initialize DB record execution ID (mocking it)
        execution_id = 9999
        
        # 2. Get LLM
        llm = get_chat_model(agent_name="test_agent", execution_id=execution_id)
        if not llm:
            print("ERROR: get_chat_model returned None. Check API keys.", flush=True)
            return
            
        # 3. Attach callback manually for testing
        cb = TokenCallbackHandler(agent_name="test_agent", execution_id=execution_id)
        
        print("Invoking LLM...", flush=True)
        # 4. Invoke with callback
        resp = llm.invoke([HumanMessage(content="Hello, output exactly 10 words.")], config={"callbacks": [cb]})
        
        print(f"Response: {resp.content}", flush=True)
        print("LLM call successful.", flush=True)
        
        # 5. Check DB for tokens
        print("Checking TokenUsage table...", flush=True)
        from app.db.base import SessionLocal
        from app.db.models import TokenUsage
        db = SessionLocal()
        usages = db.query(TokenUsage).filter(TokenUsage.execution_id == execution_id).all()
        if usages:
            for u in usages:
                print(f"TokenRecord: {u.model} - In: {u.input_tokens}, Out: {u.output_tokens}, Cost: ${u.cost_usd}", flush=True)
        else:
            print("WARNING: No token usage records found in database for this execution.", flush=True)
            
        # 6. Print the message metadata to see where tokens are stored in the raw object
        print("Raw Message Metadata:")
        if hasattr(resp, 'usage_metadata'):
            print(f"resp.usage_metadata: {resp.usage_metadata}")
        if hasattr(resp, 'response_metadata'):
            print(f"resp.response_metadata: {resp.response_metadata}")
            
    except Exception as e:
        print(f"Exception: {e}", flush=True)

if __name__ == "__main__":
    main()
