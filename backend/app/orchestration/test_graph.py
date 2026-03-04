from .graph import WorkFlowManager
from ..db.base import engine
from sqlalchemy.orm import sessionmaker

def test_orchestration():
    print("Testing Orchestration Graph...", flush=True)
    
    try:
        manager = WorkFlowManager()
        
        # Test 1: Scrum Routing
        print("\n--- Test 1: Scrum Routing ---", flush=True)
        # Using keyword 'feature' to trigger heuristic
        result = manager.invoke("Plan a feature: User Login")
        final_msg = result["messages"][-1].content
        print(f"Final Response: {final_msg}", flush=True)
        
        if "Scrum Master" in final_msg:
            print("SUCCESS: Routed to Scrum Master.", flush=True)
        else:
            print(f"FAILURE: Unexpected route. Got: {final_msg}", flush=True)

        # Test 2: API Routing
        print("\n--- Test 2: API Routing ---", flush=True)
        # Using keyword 'api spec' to trigger heuristic
        result = manager.invoke("Here is the api spec: {'info': {'title': 'Auth API'}}")
        final_msg = result["messages"][-1].content
        print(f"Final Response: {final_msg}", flush=True)

        if "API Agent" in final_msg:
             print("SUCCESS: Routed to API Agent.", flush=True)
        else:
             print(f"FAILURE: Unexpected route. Got: {final_msg}", flush=True)

        # Test 3: Code Review Routing
        print("\n--- Test 3: Code Review Routing ---", flush=True)
        # Using keyword 'code review' to trigger heuristic
        result = manager.invoke("Please code review this function: def foo(): pass")
        final_msg = result["messages"][-1].content
        print(f"Final Response: {final_msg}", flush=True)

        if "QA Agent" in final_msg:
             print("SUCCESS: Routed to Code Reviewer and then QA.", flush=True)
        else:
             print(f"FAILURE: Unexpected route. Got: {final_msg}", flush=True)

    except Exception as e:
        print(f"Orchestration Test Failed: {e}", flush=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_orchestration()
