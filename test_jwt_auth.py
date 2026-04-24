import requests
import json

BASE_URL = "http://127.0.0.1:8000/auth/o/google-oauth2/"

def test_jwt_flow():
    # 1. Create a test user (if not exists)
    username = "siddharth"
    password = "Pass@123"
    email = "kalesiddharth423@gmail.com"
    
    # Try to create user
    print(f"Creating user {username}...")
    response = requests.post(f"{BASE_URL}/auth/users/", json={
        "username": username,
        "password": password,
        "email": email
    })
    
    if response.status_code == 201:
        print("User created successfully.")
    elif response.status_code == 400 and "username" in response.json() and "already exists" in str(response.json()):
        print("User already exists, proceeding to login.")
    else:
        print(f"Failed to create user: {response.status_code} {response.text}")
        # proceed anyway to try login, maybe it exists
        
    # 2. Get JWT Token
    print("Obtaining JWT token...")
    response = requests.post(f"{BASE_URL}/auth/jwt/create/", json={
        "username": username,
        "password": password
    })
    
    if response.status_code == 200:
        tokens = response.json()
        print("Token obtained successfully!")
        print(f"Access Token: {tokens['access'][:20]}...")
        print(f"Refresh Token: {tokens['refresh'][:20]}...")
        return True
    else:
        print(f"Failed to obtain token: {response.status_code} {response.text}")
        return False

if __name__ == "__main__":
    if test_jwt_flow():
        print("JWT Authentication Verification PASSED")
    else:
        print("JWT Authentication Verification FAILED")
