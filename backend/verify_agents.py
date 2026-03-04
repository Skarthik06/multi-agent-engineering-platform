
import requests
import time
import json
import sys

BASE_URL = "http://localhost:8000"

def login():
    try:
        resp = requests.post(f"{BASE_URL}/token", data={"username": "admin", "password": "admin123"})
        if resp.status_code != 200:
            print(f"Login failed: {resp.status_code} {resp.text}")
            return None
        return resp.json()["access_token"]
    except Exception as e:
        print(f"Connection failed: {e}")
        return None

def trigger_full_flow(token):
    headers = {"Authorization": f"Bearer {token}"}
    
    # 1. Create Project
    print("\n1. Creating Project 'AgentTestProject'...")
    proj_resp = requests.post(f"{BASE_URL}/projects/", json={"name": "AgentTestProject", "description": "Test Project"}, headers=headers)
    if proj_resp.status_code == 200:
        p_id = proj_resp.json()["id"]
        print(f"   Project Created: ID {p_id}")
    elif proj_resp.status_code == 400 and "already exists" in proj_resp.text:
        # Get existing
        print("   Project exists, fetching ID...")
        # (Assuming simple fetch or hardcode 1 for test env)
        # Better to fetch all projects and find by name
        all_projs = requests.get(f"{BASE_URL}/projects/", headers=headers).json()
        p_data = next((p for p in all_projs if p["name"] == "AgentTestProject"), None)
        if p_data:
            p_id = p_data["id"]
            print(f"   Found Project ID: {p_id}")
        else:
            print("   Failed to find project.")
            return
    else:
        print(f"   Failed to create project: {proj_resp.text}")
        return

    # 2. Trigger Supervisor for a complex task
    # "Create a user login feature with database and API endpoint."
    # This should trigger Scrum Master -> (Maybe Developer) -> (Maybe QA)
    # Actually Supervisor decides next step.
    # Let's hit the orchestration endpoint.
    
    print("\n2. Triggering Orchestration (Full Flow)...")
    # Endpoint is /orchestrate, payload is {"task": "..."}
    payload = {
        "task": "Create a user login feature with database and API endpoint. Plan it first, then implement it."
    }
    
    resp = requests.post(f"{BASE_URL}/orchestrate", json=payload, headers=headers)
    if resp.status_code != 200:
        print(f"   Orchestration failed: {resp.text}")
        return
        
    job_id = resp.json()["job_id"]
    print(f"   Job ID: {job_id}")
    
    # 3. Poll for status
    # Endpoint is /jobs/{job_id}
    print("\n3. Waiting for Agent Execution...")
    start_time = time.time()
    while time.time() - start_time < 120: # Wait up to 2 mins
        status_resp = requests.get(f"{BASE_URL}/jobs/{job_id}", headers=headers)
        if status_resp.status_code == 200:
            data = status_resp.json()
            status = data.get("status")
            result = data.get("result")
             # Result might be message or dict
            print(f"   Status: {status}...")
            
            if status == "completed":
                print("\n   SUCCESS: Job Completed.")
                print(f"   Final Result: {json.dumps(result, indent=2)}")
                return
            elif status == "failed":
                print(f"\n   FAILURE: Job Failed. Result: {result}")
                return
        else:
            print(f"   Error checking status: {status_resp.status_code}")
            
        time.sleep(5)
    
    print("\n   TIMEOUT: Execution took too long.")

if __name__ == "__main__":
    token = login()
    if token:
        trigger_full_flow(token)
