
import requests
import sys

BASE_URL = "http://localhost:8000"
JOB_ID = "f3cc4cf6-9990-4b08-b1f0-edc60f8aa186"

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

def main(token):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/jobs/{JOB_ID}", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"Status: {data.get('status')}")
        print(f"Result: {data.get('result')}")
        print(f"Error: {data.get('error')}")
    else:
        print(f"Failed: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    t = login()
    if t: main(t)
