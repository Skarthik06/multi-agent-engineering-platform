import urllib.request
import urllib.parse
import json
import time
import sys

BASE_URL = "http://localhost:8000"

def get_token(username, password):
    url = f"{BASE_URL}/token"
    # OAuth2 spec requires form-encoded data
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
                print(f"Login successful for {username}.")
                return result["access_token"]
    except Exception as e:
        print(f"Login failed for {username}: {e}")
        return None

def test_protected_route(token):
    url = f"{BASE_URL}/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    req = urllib.request.Request(url, headers=headers)
    
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                user = json.loads(response.read().decode())
                print(f"Fetched user info: {user}")
                return True
    except Exception as e:
        print(f"Failed to fetch user info: {e}")
        return False

def test_rbac(token):
    print("Testing RBAC on /orchestrate...")
    url = f"{BASE_URL}/orchestrate"
    # Task payload
    data = json.dumps({"task": "Test Task"}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
             print(f"Orchestrate status: {response.status}")
             if response.status == 200:
                 print("RBAC Success: Admin accessed orchestrate.")
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print("RBAC Success: Non-admin denied.")
        else:
            print(f"RBAC Error: {e}")
    except Exception as e:
        print(f"RBAC Exception: {e}")

def run_tests():
    print("Waiting for service startup...", flush=True)
    time.sleep(5) # give time for restart
    
    print("--- Testing Auth ---", flush=True)
    
    # 1. Login as Admin
    token = get_token("admin", "admin123")
    if not token:
        print("CRITICAL: Admin login failed. Seed might be missing.")
        return
    
    # 2. Access Protected Route
    if test_protected_route(token):
        print("Protected route access confirmed.")
        
    # 3. Test RBAC
    test_rbac(token)

if __name__ == "__main__":
    run_tests()
