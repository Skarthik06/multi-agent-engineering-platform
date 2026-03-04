from app.orchestration.graph import WorkFlowManager
import sys

def debug():
    print("Initializing Manager...")
    try:
        manager = WorkFlowManager()
        print("Manager initialized.")
        result = manager.invoke("Hello, are you working?")
        print("Result:", result)
        messages = result.get("messages", [])
        if messages:
            print("Response:", messages[-1].content)
        else:
            print("No messages returned.")
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    debug()
