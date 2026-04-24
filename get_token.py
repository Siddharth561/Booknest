import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def get_token(username, password):
    print(f"Attempting to get token for user: {username}")
    try:
        response = requests.post(f"{BASE_URL}/auth/jwt/create/", json={
            "username": username,
            "password": password
        })
        
        if response.status_code == 200:
            tokens = response.json()
            print("\n" + "="*50)
            print("SUCCESS! Token retrieved:")
            print("="*50)
            print(f"Access Token:\n{tokens['access']}")
            print("="*50)
            print(f"Refresh Token:\n{tokens['refresh']}")
            print("="*50 + "\n")
            return True
        else:
            print(f"Failed to obtain token: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server. Is it running at http://127.0.0.1:8000?")
        return False

if __name__ == "__main__":
    if len(sys.argv) == 3:
        username = sys.argv[1]
        password = sys.argv[2]
    else:
        # Default credentials for testing if not provided
        username = "jwt_test_user"
        password = "testpassword123"
        print(f"No credentials provided. Using defaults: {username} / {password}")
        print("Usage: python get_token.py <username> <password>")
    
    get_token(username, password)
