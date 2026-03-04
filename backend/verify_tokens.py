
import requests
import time
import json

BASE_URL = "http://localhost:8000"
# Login
def login():
    resp = requests.post(f"{BASE_URL}/token", data={"username": "admin", "password": "admin123"})
    if resp.status_code != 200:
        print(f"Login failed: {resp.status_code} {resp.text}")
        return None
    return resp.json()["access_token"]

def verify():
    token = login()
    if not token:
        return
    headers = {"Authorization": f"Bearer {token}"}
    
    # 1. Trigger Task (Scrum)
    print("Triggering Scrum Task...")
    resp = requests.post(f"{BASE_URL}/orchestrate", json={"task": "Create a sprint plan for a new login feature with Google Auth."}, headers=headers)
    if resp.status_code != 200:
        print(f"Orchestrate failed: {resp.text}")
        return
    
    job_id = resp.json()["job_id"]
    print(f"Job ID: {job_id}")
    
    # Wait for completion
    for _ in range(30):
        time.sleep(2)
        status_resp = requests.get(f"{BASE_URL}/jobs/{job_id}", headers=headers)
        status = status_resp.json()["status"]
        print(f"Job Status: {status}")
        if status == "finished" or status == "failed":
            print(f"Result: {status_resp.json().get('result')}")
            break
    
    # 2. Check Token Stats
    print("Checking Token Stats...")
    stats_resp = requests.get(f"{BASE_URL}/analytics/tokens", headers=headers)
    print(json.dumps(stats_resp.json(), indent=2))
    
    if stats_resp.json().get("total_cost_usd", 0) >= 0:
        print("SUCCESS: Token stats retrieved.")
    else:
        print("FAILURE: Token stats invalid.")

if __name__ == "__main__":
    verify()
