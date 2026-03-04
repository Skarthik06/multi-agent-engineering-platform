import urllib.request
import urllib.parse
import json
import time

BASE_URL = "http://localhost:8000"

def get_token(username, password):
    url = f"{BASE_URL}/token"
    data = urllib.parse.urlencode({
        "username": username,
        "password": password
    }).encode("utf-8")
    
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                result = json.loads(response.read().decode())
                return result["access_token"]
    except Exception as e:
        print(f"Login failed: {e}")
        return None

def run_test():
    print("--- Full Stack Smoke Test ---")
    
    token = get_token("admin", "admin123")
    if not token: return
    
    print("1. Submitting Task...")
    url = f"{BASE_URL}/orchestrate"
    data = json.dumps({"task": "Plan a small sprint for Login feature"}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    job_id = None
    try:
        req = urllib.request.Request(url, data=data, headers=headers)
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                res = json.loads(response.read().decode())
                job_id = res["job_id"]
                print(f"Task submitted. Job ID: {job_id}")
    except Exception as e:
        print(f"Failed to submit task: {e}")
        return

    if not job_id: return
    
    print("2. Polling Job Status...")
    status_url = f"{BASE_URL}/jobs/{job_id}"
    headers = {"Authorization": f"Bearer {token}"}
    
    for _ in range(30): # Wait up to 30s
        try:
            req = urllib.request.Request(status_url, headers=headers)
            with urllib.request.urlopen(req) as response:
                res = json.loads(response.read().decode())
                status = res["status"]
                print(f"Status: {status}")
                if status in ["finished", "failed"]:
                    print(f"Final Result: {res.get('result')}")
                    break
        except Exception as e:
            print(f"Error polling: {e}")
        time.sleep(1)
        
    print("Full stack test complete.")

if __name__ == "__main__":
    run_test()
