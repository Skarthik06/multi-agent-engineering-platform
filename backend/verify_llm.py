
import os
import sys
# Add app to path
sys.path.append("/app")

from app.llm import get_chat_model
from langchain_core.messages import HumanMessage

def main():
    print("Testing get_chat_model...", flush=True)
    try:
        llm = get_chat_model(agent_name="test_agent", execution_id=999)
        if not llm:
            print("ERROR: get_chat_model returned None", flush=True)
            return

        print(f"LLM Type: {type(llm)}", flush=True)
        print(f"LLM Model Name: {getattr(llm, 'model_name', 'unknown')}", flush=True)
        
        print("Invoking LLM...", flush=True)
        resp = llm.invoke([HumanMessage(content="Hello, are you working?")])
        print(f"Response: {resp.content}", flush=True)
        
        print("Done.", flush=True)
    except Exception as e:
        print(f"Exception: {e}", flush=True)

if __name__ == "__main__":
    main()
