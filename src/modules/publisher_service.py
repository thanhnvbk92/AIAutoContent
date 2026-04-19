import logging
import os
import requests
import markdown
import base64
import re
from dotenv import load_dotenv
from src.database.manager import DatabaseManager

load_dotenv()
logger = logging.getLogger(__name__)

class PublisherService:
    def __init__(self):
        self.db = DatabaseManager()
        self.wp_url = os.getenv("WP_URL")
        self.wp_username = os.getenv("WP_USERNAME")
        self.wp_app_password = os.getenv("WP_APP_PASSWORD")

    def extract_first_image_url(self, body):
        """Trích xuất URL ảnh đầu tiên từ Markdown."""
        match = re.search(r'!\[.*?\]\((https?://.*?)\)', body)
        return match.group(1) if match else None

    def upload_media_to_wordpress(self, image_url, title):
        """Tải ảnh từ URL và upload lên WordPress Media Library."""
        if not image_url:
            return None

        try:
            # 1. Tải ảnh về
            response = requests.get(image_url, timeout=20)
            if response.status_code != 200:
                logger.error(f"Failed to download image: {image_url}")
                return None
            
            # 2. Upload lên WP Media Endpoint
            base_url = self.wp_url.rstrip('/')
            media_url = f"{base_url}/wp-json/wp/v2/media"
            
            auth_string = f"{self.wp_username}:{self.wp_app_password}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            
            # Use a safe ASCII-only filename for the header
            import uuid
            filename = f"hero_{uuid.uuid4().hex[:8]}.jpg"
            headers = {
                "Authorization": f"Basic {encoded_auth}",
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Type": "image/jpeg"
            }
            
            logger.info(f"Uploading media to: {media_url}")
            upload_resp = requests.post(media_url, data=response.content, headers=headers, timeout=30)
            
            if upload_resp.status_code == 201:
                media_id = upload_resp.json().get("id")
                logger.info(f"Media uploaded successfully. ID: {media_id}")
                return media_id
            else:
                logger.error(f"WP Media Upload Error {upload_resp.status_code}: {upload_resp.text}")
                return None
                
        except Exception as e:
            logger.error(f"Exception during media upload: {e}")
            return None

    def publish_to_wordpress(self, title, body, category_id=None):
        """
        Gửi yêu cầu POST lên WordPress REST API v2 (Chuẩn gốc).
        Phù hợp cho Pantheon, Hosting riêng, AWS.
        """
        if not self.wp_url or not self.wp_username or not self.wp_app_password:
            logger.error("WordPress configuration is missing in .env")
            return None

        # 1. Tìm ảnh đại diện và Làm sạch nội dung (Header Clean-up)
        media_id = None
        image_url = self.extract_first_image_url(body)
        if image_url:
            media_id = self.upload_media_to_wordpress(image_url, title)
            # Loại bỏ ảnh đầu tiên khỏi body để không bị trùng với Featured Image
            # Thay thế lần xuất hiện đầu tiên của markdown image
            body = re.sub(r'!\[.*?\]\((https?://.*?)\)', '', body, count=1).strip()

        # Loại bỏ tiêu đề thừa ở đầu bài viết (H1 Markdown '#' hoặc HTML '<h1>')
        # Vì WordPress Theme đã tự hiển thị tiêu đề chính rồi.
        body = re.sub(r'^#\s+.*?\n', '', body, flags=re.MULTILINE).strip()
        body = re.sub(r'^<h1>.*?</h1>', '', body, flags=re.IGNORECASE | re.MULTILINE).strip()

        # 2. Chuyển đổi Markdown sang HTML
        html_content = markdown.markdown(body, extensions=['extra', 'codehilite', 'nl2br'])
        
        # 3. Endpoint và Headers
        base_url = self.wp_url.rstrip('/')
        api_url = f"{base_url}/wp-json/wp/v2/posts"
        
        auth_string = f"{self.wp_username}:{self.wp_app_password}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        headers = {
            "Authorization": f"Basic {encoded_auth}",
            "Content-Type": "application/json",
            "User-Agent": "AI-Auto-Content-Publisher/1.0"
        }

        # 4. Payload chuẩn WordPress REST API v2
        payload = {
            "title": title,
            "content": html_content,
            "status": "publish"
        }

        if category_id:
            payload["categories"] = [int(category_id)]
        
        if media_id:
            payload["featured_media"] = media_id

        try:
            logger.info(f"Connecting to WP API: {api_url}")
            response = requests.post(api_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 201:
                data = response.json()
                return data.get("link")
            else:
                logger.error(f"WP Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Connection Exception: {e}")
            return None

    def process_unpublished_contents(self):
        """
        Quét các bài viết đang ở trạng thái 'draft' và đẩy lên WordPress.
        """
        unpublished = self.db.get_unpublished_contents()
        if not unpublished:
            return

        logger.info(f"Publisher: Found {len(unpublished)} contents to publish to WordPress.")

        for content in unpublished:
            logger.info(f"Publishing: {content.title}")
            
            # Lấy Category ID từ Topic -> Template
            wp_cat_id = None
            with self.db.get_session() as session:
                from src.database.models import Topic, PromptTemplate
                topic = session.query(Topic).filter(Topic.id == content.topic_id).first()
                if topic and topic.template_id:
                    template = session.query(PromptTemplate).filter(PromptTemplate.id == topic.template_id).first()
                    if template:
                        wp_cat_id = template.wp_category_id

            # Thực hiện Publish
            live_url = self.publish_to_wordpress(content.title, content.body, wp_cat_id)
            
            if live_url:
                self.db.mark_content_published(content.id, live_url)
                logger.info(f"SUCCESS: Link bài viết: {live_url}")
            else:
                logger.error(f"FAILED: Không thể đăng bài '{content.title}'")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    service = PublisherService()
    service.process_unpublished_contents()
