import requests
import os
import base64
from dotenv import load_dotenv

load_dotenv()

def debug_wp_api():
    url = os.getenv("WP_URL").rstrip('/')
    username = os.getenv("WP_USERNAME")
    password = os.getenv("WP_APP_PASSWORD")
    
    print(f"Checking Site: {url}")
    
    # 1. Test GET /wp-json/
    try:
        r = requests.get(f"{url}/wp-json/")
        print(f"GET /wp-json/ Status: {r.status_code}")
        if r.status_code == 200:
            print("API is discovery reached.")
            data = r.json()
            print(f"Site Name: {data.get('name')}")
            # Check authentication methods
            # WP REST API usually lists auth methods in headers or body
        else:
            print(f"Failed to reach API discovery. Response starts with: {r.text[:200]}")
    except Exception as e:
        print(f"Error reaching site: {e}")

    # 2. Test Auth with GET /wp-json/wp/v2/users/me
    auth_string = f"{username}:{password}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    headers = {"Authorization": f"Basic {encoded_auth}"}
    
    try:
        r = requests.get(f"{url}/wp-json/wp/v2/users/me", headers=headers)
        print(f"Auth Test (GET /users/me) Status: {r.status_code}")
        if r.status_code == 200:
            print(f"SUCCESS: Authenticated as {r.json().get('name')}")
        else:
            print(f"AUTH FAILED: {r.status_code}")
            print(f"Response: {r.text[:500]}")
    except Exception as e:
        print(f"Error during auth test: {e}")

if __name__ == "__main__":
    debug_wp_api()
