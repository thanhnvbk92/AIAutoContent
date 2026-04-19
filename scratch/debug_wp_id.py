import logging
import os
import requests
import markdown
import base64
from dotenv import load_dotenv
from src.database.manager import DatabaseManager
from src.database.models import Content, Topic, PromptTemplate

load_dotenv()
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def debug_publish_id(content_id):
    db = DatabaseManager()
    session = db.get_session()
    
    content = session.query(Content).filter(Content.id == content_id).first()
    if not content:
        print(f"Content ID {content_id} not found.")
        return

    print(f"DEBUG: Found content ID {content_id}")
    
    # Get Template Category ID
    wp_cat_id = None
    topic = session.query(Topic).filter(Topic.id == content.topic_id).first()
    if topic and topic.template_id:
        template = session.query(PromptTemplate).filter(PromptTemplate.id == topic.template_id).first()
        if template:
            wp_cat_id = template.wp_category_id
            print(f"DEBUG: Category ID: {wp_cat_id}")

    wp_url = os.getenv("WP_URL")
    wp_username = os.getenv("WP_USERNAME")
    wp_app_password = os.getenv("WP_APP_PASSWORD")

    if not wp_url or not wp_username or not wp_app_password:
        print("ERROR: WordPress config missing in .env")
        return

    html_content = markdown.markdown(content.body, extensions=['extra', 'codehilite', 'nl2br'])
    base_url = wp_url.rstrip('/')
    api_url = f"{base_url}/wp-json/wp/v2/posts"
    
    auth_string = f"{wp_username}:{wp_app_password}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    headers = {
        "Authorization": f"Basic {encoded_auth}",
        "Content-Type": "application/json"
    }

    payload = {
        "title": content.title,
        "content": html_content,
        "status": "publish"
    }
    if wp_cat_id:
        payload["categories"] = [int(wp_cat_id)]

    print(f"DEBUG: Sending request to {api_url}...")
    try:
        response = requests.post(api_url, json=payload, headers=headers, timeout=30)
        print(f"DEBUG: Status Code: {response.status_code}")
        
        with open("scratch/wp_debug_response.txt", "w", encoding="utf-8") as f:
            f.write(f"Status Code: {response.status_code}\n")
            f.write(f"Response Body:\n{response.text}")
            
        if response.status_code == 201:
            print("SUCCESS: Content published!")
        else:
            print(f"FAILURE: Received status {response.status_code}. Check scratch/wp_debug_response.txt")
            
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")

if __name__ == "__main__":
    debug_publish_id(10)
