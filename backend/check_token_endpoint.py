
import requests
BASE_URL = "http://localhost:8000"

def main():
    try:
        resp = requests.post(f"{BASE_URL}/token", data={"username": "admin", "password": "admin123"})
        if resp.status_code != 200:
             print(f"Login failed: {resp.text}")
             return
        token = resp.json()["access_token"]
        
        resp = requests.get(f"{BASE_URL}/analytics/tokens", headers={"Authorization": f"Bearer {token}"})
        print(resp.json())
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
