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

def trigger_evaluation(token):
    print("Triggering evaluation...")
    url = f"{BASE_URL}/evaluate"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # POST request with empty body
    req = urllib.request.Request(url, data=b"{}", headers=headers)
    
    try:
        # Increase timeout because experiments might take time
        with urllib.request.urlopen(req, timeout=120) as response:
            if response.status == 200:
                result = json.loads(response.read().decode())
                print(json.dumps(result, indent=2))
                return result
    except Exception as e:
        print(f"Evaluation failed: {e}")
        return None

if __name__ == "__main__":
    token = get_token("admin", "admin123")
    if token:
        trigger_evaluation(token)
