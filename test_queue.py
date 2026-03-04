import urllib.request
import json
import time
import sys

BASE_URL = "http://localhost:8000"

def test_queue_workflow():
    print("Starting Queue Workflow Test...", flush=True)
    
    # 1. Submit Job
    task = "Plan a feature: User Registration"
    try:
        req = urllib.request.Request(
            f"{BASE_URL}/orchestrate",
            data=json.dumps({"task": task}).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req) as response:
            if response.status != 200:
                print(f"Failed to submit job: {response.read().decode()}")
                return
            
            data = json.loads(response.read().decode())
            job_id = data.get("job_id")
            print(f"Job Submitted. ID: {job_id}", flush=True)
    except Exception as e:
        print(f"Error submitting job: {e}")
        return

    # 2. Poll Status
    status = "queued"
    attempts = 0
    max_attempts = 30 # 30 seconds timeout
    
    while status not in ["finished", "failed"] and attempts < max_attempts:
        time.sleep(1)
        try:
            with urllib.request.urlopen(f"{BASE_URL}/jobs/{job_id}") as res:
                if res.status == 200:
                    job_data = json.loads(res.read().decode())
                    status = job_data.get("status")
                    print(f"Job Status: {status}", flush=True)
                    
                    if status == "finished":
                        print("\n--- Job Result ---")
                        print(job_data.get("result"))
                        if "Scrum Master" in str(job_data.get("result")):
                            print("SUCCESS: Orchestration completed via queue.")
                        else:
                            print("WARNING: Job finished but result might be unexpected.")
                        return
                    elif status == "failed":
                        print(f"Job Failed. Error: {job_data.get('error')}")
                        return
                else:
                     print(f"Error checking status: {res.read().decode()}")
        except Exception as e:
            print(f"Polling error: {e}")
        
        attempts += 1
    
    print("Timeout waiting for job completion.")

if __name__ == "__main__":
    test_queue_workflow()
