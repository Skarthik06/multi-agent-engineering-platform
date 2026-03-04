import urllib.request
import urllib.parse
import json
import time
import subprocess
import sys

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

def create_project(token, name):
    url = f"{BASE_URL}/projects"
    data = json.dumps({"name": name}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                print(f"Project '{name}' created successfully.")
                return True
    except urllib.error.HTTPError as e:
        if e.code == 400:
            print(f"Project '{name}' might already exist. Proceeding...")
            return True
        print(f"Failed to create project: {e}")
    except Exception as e:
        print(f"Failed to create project: {e}")
    return False

def check_project(token, name):
    url = f"{BASE_URL}/projects"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                projects = json.loads(response.read().decode())
                for p in projects:
                    if p["name"] == name:
                        print(f"Verified: Project '{name}' exists.")
                        return True
                print(f"Project '{name}' NOT found in list.")
                return False
    except Exception as e:
        print(f"Failed to list projects: {e}")
        return False

def run_test():
    project_name = f"Persistence_Test_{int(time.time())}"
    
    print("--- Step 1: Login & Create Data ---")
    token = get_token("admin", "admin123")
    if not token: return
    
    if not create_project(token, project_name):
        print("Aborting test due to creation failure.")
        return

    print("\n--- Step 2: Restarting Services ---")
    subprocess.run("docker-compose down", shell=True, check=True)
    time.sleep(2)
    subprocess.run("docker-compose up -d", shell=True, check=True)
    
    print("Waiting 10s for services to stabilize...")
    time.sleep(10)
    
    print("\n--- Step 3: Verify Persistence ---")
    # Need new token? existing one should be valid if secret didn't change (env var same)
    # But let's log in again to be sure services are up.
    token = get_token("admin", "admin123")
    if not token:
        print("Login failed after restart!")
        return
        
    if check_project(token, project_name):
        print("\nSUCCESS: Data persisted across restart.")
    else:
        print("\nFAILURE: Data lost after restart.")

if __name__ == "__main__":
    run_test()
