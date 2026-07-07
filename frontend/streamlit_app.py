import streamlit as st
import requests
from datetime import datetime

# API Host details
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="InstaClone - Photo & Video Share",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "token" not in st.session_state:
    st.session_state["token"] = None
if "username" not in st.session_state:
    st.session_state["username"] = None
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

# Custom CSS for Premium Instagram Aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Header Gradient Title */
    .title-gradient {
        background: linear-gradient(45deg, #f09433 0%, #e6683c 25%, #dc2743 50%, #cc2366 75%, #bc1888 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.5rem;
        margin-bottom: 0px;
        text-align: center;
    }
    
    .subtitle-text {
        text-align: center;
        color: #8E8E93;
        font-size: 1.25rem;
        margin-bottom: 2rem;
    }
    
    /* Post card styling */
    .post-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(8px);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .post-card:hover {
        transform: translateY(-4px);
        border-color: rgba(230, 104, 60, 0.4);
    }
    
    .post-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        padding-bottom: 0.8rem;
        margin-bottom: 1.2rem;
    }
    
    .post-author {
        font-weight: 600;
        color: #FF8552;
        font-size: 1.1rem;
    }
    
    .post-date {
        font-size: 0.85rem;
        color: #8E8E93;
    }
    
    .post-caption {
        font-size: 1.15rem;
        color: #F8F9FA;
        margin-top: 1rem;
        line-height: 1.6;
    }
    
    .auth-banner {
        background: rgba(255, 133, 82, 0.1);
        border: 1px solid rgba(255, 133, 82, 0.3);
        color: #FF8552;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1.5rem;
        text-align: center;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Main Title Header
st.markdown('<h1 class="title-gradient">InstaClone</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle-text">FastAPI & Streamlit Powered Media Sharing Platform</p>', unsafe_allow_html=True)

# Helper: Fetch user details
def get_user_profile(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        res = requests.get(f"{API_URL}/users/me", headers=headers)
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")
    return None

# Sidebar Authentication Actions
st.sidebar.markdown("### 📸 Navigation & Account")

if st.session_state["token"]:
    st.sidebar.success(f"Logged in as: **{st.session_state['username']}**")
    
    # Log out button
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state["token"] = None
        st.session_state["username"] = None
        st.session_state["user_id"] = None
        st.success("Logged out successfully!")
        st.rerun()
else:
    auth_action = st.sidebar.radio("Select Action", ["Login", "Register"])
    
    if auth_action == "Login":
        st.sidebar.markdown("#### Login")
        login_email = st.sidebar.text_input("Email")
        login_password = st.sidebar.text_input("Password", type="password")
        
        if st.sidebar.button("Submit Login", use_container_width=True):
            if login_email and login_password:
                payload = {
                    "username": login_email,
                    "password": login_password
                }
                try:
                    res = requests.post(f"{API_URL}/auth/jwt/login", data=payload)
                    if res.status_code == 200:
                        token_info = res.json()
                        token = token_info.get("access_token")
                        
                        # retrieve username profile
                        profile = get_user_profile(token)
                        if profile:
                            st.session_state["token"] = token
                            st.session_state["username"] = profile.get("username")
                            st.session_state["user_id"] = profile.get("id")
                            st.sidebar.success("Logged in successfully!")
                            st.rerun()
                        else:
                            st.sidebar.error("Failed to fetch user profile details.")
                    else:
                        st.sidebar.error("Invalid credentials.")
                except Exception as e:
                    st.sidebar.error(f"Error logging in: {e}")
            else:
                st.sidebar.warning("Fill in all input fields.")
                
    elif auth_action == "Register":
        st.sidebar.markdown("#### Register Account")
        reg_username = st.sidebar.text_input("Username")
        reg_email = st.sidebar.text_input("Email")
        reg_password = st.sidebar.text_input("Password", type="password")
        
        if st.sidebar.button("Submit Registration", use_container_width=True):
            if reg_username and reg_email and reg_password:
                payload = {
                    "email": reg_email,
                    "username": reg_username,
                    "password": reg_password
                }
                try:
                    res = requests.post(f"{API_URL}/auth/register", json=payload)
                    if res.status_code == 201:
                        st.sidebar.success("Registered successfully! You can now log in.")
                    else:
                        st.sidebar.error(f"Registration failed: {res.text}")
                except Exception as e:
                    st.sidebar.error(f"Connection error: {e}")
            else:
                st.sidebar.warning("Fill in all fields.")

# View Division
tab_feed, tab_upload = st.tabs(["🔥 Global Feed", "📤 Post Media"])

# Tab 1: Timeline Feed
with tab_feed:
    posts = []
    try:
        # Get query parameters from search limits
        res = requests.get(f"{API_URL}/posts?limit=30")
        if res.status_code == 200:
            posts = res.json()
    except Exception as e:
        st.error(f"Could not connect to FastAPI server. Ensure it is running. Detail: {e}")
        
    if not posts:
        st.info("No posts published yet. Be the first to upload one!")
        
    for post in posts:
        author = post["user"].get("username") or post["user"].get("email")
        
        try:
            created_datetime = datetime.fromisoformat(post["created_at"].replace("Z", "+00:00"))
            date_str = created_datetime.strftime("%B %d, %Y, %I:%M %p")
        except Exception:
            date_str = post["created_at"]
            
        with st.container():
            st.markdown(f"""
            <div class="post-card">
                <div class="post-header">
                    <span class="post-author">👤 @{author}</span>
                    <span class="post-date">⏱️ {date_str}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Media Renderer
            if post["file_type"] == "video":
                st.video(post["url"])
            else:
                st.image(post["url"])
                
            st.markdown(f'<p class="post-caption"><b>@{author}:</b> {post["caption"] or "*(No caption)*"}</p>', unsafe_allow_html=True)
            
            # Delete button (conditional on ownership)
            if st.session_state["token"] and st.session_state["user_id"] == post["user_id"]:
                if st.button("🗑️ Delete Post", key=f"del_{post['id']}", use_container_width=True):
                    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                    try:
                        del_res = requests.delete(f"{API_URL}/post/{post['id']}", headers=headers)
                        if del_res.status_code == 204:
                            st.success("Post deleted successfully!")
                            st.rerun()
                        else:
                            st.error(f"Failed to delete post (Status: {del_res.status_code})")
                    except Exception as err:
                        st.error(f"Error performing deletion: {err}")
            
            st.markdown("<br><hr style='border: 0; border-top: 1px solid rgba(255,255,255,0.05);'><br>", unsafe_allow_html=True)

# Tab 2: Create / Upload Media
with tab_upload:
    if not st.session_state["token"]:
        st.markdown("""
        <div class="auth-banner">
            🔒 Log in or Register via the sidebar to start uploading your photos and videos!
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("### Create New Post")
        caption = st.text_area("Write a caption...", max_chars=300)
        uploaded_file = st.file_uploader("Choose a photo or video", type=["jpg", "jpeg", "png", "gif", "mp4", "mov", "avi"])
        
        if st.button("Share Post", use_container_width=True):
            if uploaded_file is not None:
                # Prepare payload
                files = {"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)}
                payload = {"caption": caption}
                headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                
                with st.spinner("Uploading to ImageKit... Please wait."):
                    try:
                        res = requests.post(f"{API_URL}/post", files=files, data=payload, headers=headers)
                        if res.status_code == 201:
                            st.success("Published successfully!")
                            st.rerun()
                        else:
                            st.error(f"Upload failed: {res.text}")
                    except Exception as ex:
                        st.error(f"Error transmitting file: {ex}")
            else:
                st.warning("Please choose an image or a video file before sharing.")
