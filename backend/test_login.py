import requests
import json

# Test Admin Login
print("Testing Admin Login...")
print("=" * 60)

url = "http://localhost:5000/api/auth/login/admin"
data = {
    "email": "ADMIN",
    "password": "ADMIN123"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("\n✅ Admin login SUCCESSFUL!")
        print(f"Token: {response.json().get('access_token')[:50]}...")
    else:
        print("\n❌ Admin login FAILED!")
        
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("\nTesting User Login...")
print("=" * 60)

url = "http://localhost:5000/api/auth/login/user"
data = {
    "email": "john@example.com",
    "password": "password123"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("\n✅ User login SUCCESSFUL!")
    else:
        print("\n❌ User login FAILED!")
        
except Exception as e:
    print(f"Error: {e}")
