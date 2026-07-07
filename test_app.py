import requests
import uuid
import sys

API_URL = "http://127.0.0.1:8000"

def test_flow():
    print("Starting integration test flow...")
    
    # 1. Test /hello-world
    res = requests.get(f"{API_URL}/hello-world")
    assert res.status_code == 200, f"Hello world failed: {res.text}"
    print("[PASSED] /hello-world responsive")
    
    # 2. Register user
    email = f"test_{uuid.uuid4().hex[:6]}@example.com"
    username = f"user_{uuid.uuid4().hex[:6]}"
    password = "SecurePassword123!"
    
    reg_payload = {
        "email": email,
        "username": username,
        "password": password
    }
    
    res = requests.post(f"{API_URL}/auth/register", json=reg_payload)
    assert res.status_code == 201, f"Registration failed: {res.text}"
    print(f"[PASSED] Registration successful for user: {username} ({email})")
    
    # 3. Login User
    login_payload = {
        "username": email,
        "password": password
    }
    res = requests.post(f"{API_URL}/auth/jwt/login", data=login_payload)
    assert res.status_code == 200, f"Login failed: {res.text}"
    token_data = res.json()
    token = token_data["access_token"]
    print("[PASSED] Authentication login token obtained")
    
    # 4. Fetch current user profiles
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{API_URL}/users/me", headers=headers)
    assert res.status_code == 200, f"Get current user profile failed: {res.text}"
    user_profile = res.json()
    user_id = user_profile["id"]
    print(f"[PASSED] Profile matching user ID: {user_id}")
    
    # 5. Create a post
    # Create simple binary file content representing an image file
    file_content = b"fake-jpg-binary-data"
    files = {"file": ("test_pic.jpg", file_content, "image/jpeg")}
    payload = {"caption": "Hello world from integration test!"}
    
    res = requests.post(f"{API_URL}/post", files=files, data=payload, headers=headers)
    assert res.status_code == 201, f"Create post failed: {res.text}"
    post_data = res.json()
    post_id = post_data["id"]
    print(f"[PASSED] Post created successfully with ID: {post_id}")
    
    # 6. Retrieve posts feed and check if post is present
    res = requests.get(f"{API_URL}/posts")
    assert res.status_code == 200, f"Fetch posts list failed: {res.text}"
    posts = res.json()
    found = any(p["id"] == post_id for p in posts)
    assert found, "Created post does not appear in global posts list feed"
    print(f"[PASSED] Created post detected in Global Feed")
    
    # 7. Delete post (owner verification)
    res = requests.delete(f"{API_URL}/post/{post_id}", headers=headers)
    assert res.status_code == 204, f"Delete post failed: {res.text}"
    print(f"[PASSED] Owner authenticated delete operation verified")
    
    # 8. Retrieve posts to confirm it has been deleted
    res = requests.get(f"{API_URL}/posts")
    posts = res.json()
    found = any(p["id"] == post_id for p in posts)
    assert not found, "Post was not deleted successfully"
    print(f"[PASSED] Deletion verified (post absent from feed)")
    
    print("\nALL BACKEND API FLOW TESTS COMPLETED SUCCESSFULLY! 🎉")

if __name__ == "__main__":
    try:
        test_flow()
    except AssertionError as e:
        print(f"\n[FAILED] Assertion integration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAILED] Unhandled error: {e}")
        sys.exit(1)
