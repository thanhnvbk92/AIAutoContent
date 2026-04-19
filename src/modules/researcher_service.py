import logging
import requests
import os
from src.database.manager import DatabaseManager
from src.core.ai_engine import AIEngine
from src.database.models import Topic, PromptTemplate

logger = logging.getLogger(__name__)

class ResearcherService:
    def __init__(self):
        self.db = DatabaseManager()
        self.ai = AIEngine()
        self.domain = "dev-smartaiguide.pantheonsite.io"

    def check_duplicate_on_site(self, keyword: str) -> bool:
        """
        Kiểm tra xem trên site đã có bài viết về từ khóa này chưa.
        Sử dụng WordPress Search API để kiểm tra nhanh.
        """
        try:
            base_url = self.domain
            if not base_url.startswith('http'):
                base_url = f"https://{base_url}"
            
            search_url = f"{base_url}/wp-json/wp/v2/posts?search={keyword}"
            response = requests.get(search_url, timeout=10)
            
            if response.status_code == 200:
                posts = response.json()
                if len(posts) > 0:
                    # Nếu có bài viết nào khớp tiêu đề cao, coi như đã có
                    return True
            return False
        except Exception as e:
            logger.error(f"Error checking duplicate for {keyword}: {e}")
            return False

    def research_and_cron_topics(self):
        """
        Quy trình chính: Lấy Category -> Tìm Trend -> Kiểm tra trùng -> Lưu DB.
        """
        templates = self.db.get_all_templates()
        if not templates:
            logger.warning("No templates found in DB to research for.")
            return

        for template in templates:
            logger.info(f"Researching for category: {template.name}")
            
            # 1. Tìm từ khóa (Hiện tại dùng AI để gợi ý dựa trên trends 2026 nếu không có Search API)
            # Trong tương lai có thể tích hợp Google Search API ở đây.
            topics = self.ai.extract_research_topics("Trending topics 2026 AI technology", template.name)
            
            count = 0
            for topic_name in topics:
                if count >= 10: break
                
                # 2. Kiểm tra trùng
                if not self.check_duplicate_on_site(topic_name):
                    # 3. Thêm vào DB
                    try:
                        self.db.create_topic(
                            keyword=topic_name,
                            description=f"Automated research for {template.name}",
                            template_id=template.id
                        )
                        logger.info(f"Added new topic: {topic_name}")
                        count += 1
                    except Exception as e:
                        logger.error(f"Error creating topic {topic_name}: {e}")
                else:
                    logger.info(f"Topic already exists on site: {topic_name}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    service = ResearcherService()
    service.research_and_cron_topics()
