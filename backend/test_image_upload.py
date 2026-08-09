import requests
import base64
import os

# Test image upload functionality
def test_image_upload():
    # Login as admin first
    login_url = "http://127.0.0.1:5000/api/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123",
        "user_type": "admin"
    }
    
    response = requests.post(login_url, json=login_data)
    if response.status_code != 200:
        print(f"Login failed: {response.text}")
        return
    
    token = response.json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create a small test image (1x1 red pixel PNG)
    # This is a base64-encoded 1x1 red pixel PNG
    test_image_base64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="
    
    # Test creating a movie with image
    movie_data = {
        "title": "Test Movie with Image",
        "genre": "Test",
        "duration": 120,
        "release_date": "2024-01-01",
        "rating": 8.5,
        "description": "Test movie to verify image upload",
        "image_data": test_image_base64
    }
    
    create_url = "http://127.0.0.1:5000/api/admin/movies"
    response = requests.post(create_url, json=movie_data, headers=headers)
    
    if response.status_code == 201:
        print("✅ Movie created successfully with image!")
        print(f"Response: {response.json()}")
        movie_id = response.json()['movie']['id']
        image_url = response.json()['movie']['image_url']
        print(f"Image URL: {image_url}")
        
        # Verify image can be accessed
        if image_url:
            image_response = requests.get(f"http://127.0.0.1:5000{image_url}")
            if image_response.status_code == 200:
                print("✅ Image file is accessible!")
            else:
                print(f"❌ Image file not accessible: {image_response.status_code}")
    else:
        print(f"❌ Failed to create movie: {response.status_code}")
        print(f"Response: {response.text}")

if __name__ == "__main__":
    test_image_upload()
