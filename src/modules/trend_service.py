import feedparser
import logging
import time
from src.core.ai_engine import AIEngine
from src.database.manager import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrendService:
    def __init__(self):
        self.ai = AIEngine()
        self.db = DatabaseManager()
        self.rss_feeds = [
            # Tech & General News
            "https://techcrunch.com/feed/",
            "https://www.theverge.com/rss/index.xml",
            "https://vnexpress.net/rss/tin-moi-nhat.rss",
            # Dev & Technical (Fix Lỗi, Hướng dẫn)
            "https://dev.to/feed",
            "https://hackernoon.com/feed",
            "https://www.infoworld.com/index.rss",
            # How-to & Tutorials
            "https://www.makeuseof.com/feed/",
            "https://www.howtogeek.com/feed/",
            # Monetization & Marketing
            "https://www.nichepursuits.com/feed/",
            "https://yoast.com/feed/"
        ]

    def fetch_and_create_topics(self, target_per_article=10):
        """
        Quét các nguồn RSS và tạo 10 bài cho mỗi category (tổng 40 bài).
        """
        logger.info(f"Starting balanced trend hunter job (Target: {target_per_article} per category)...")
        
        templates = self.db.get_all_templates()
        if not templates:
            logger.warning("No templates found in database.")
            return

        # Khởi tạo bộ đếm cho từng template
        quota = {t.id: 0 for t in templates}
        total_created = 0
        target_total = len(templates) * target_per_article
        
        # Lấy danh sách các topic hiện có để tránh trùng lặp
        processed_titles = set()

        for url in self.rss_feeds:
            if total_created >= target_total:
                break

            logger.info(f"Fetching RSS from: {url}")
            try:
                feed = feedparser.parse(url)
            except Exception as e:
                logger.error(f"Failed to parse feed {url}: {e}")
                continue
            
            error_count = 0
            # Duyệt qua lượng tin lớn hơn để lọc
            for entry in feed.entries[:30]:
                if total_created >= target_total or error_count > 3:
                    break
                    
                title = entry.title
                if title in processed_titles:
                    continue
                processed_titles.add(title)
                
                description = getattr(entry, 'summary', '')
                link = entry.link
                
                # Kiểm tra trùng lặp trong DB
                if self.db.get_topic_by_keyword(title):
                    continue
                
                # Phân loại bằng AI
                logger.info(f"Classifying: {title[:60]}...")
                classification = self.ai.classify_trend(title, description, templates)
                
                if classification.get("decision") == "high_quality":
                    template_id = classification.get("template_id")
                    
                    # Kiểm tra xem category này đã đủ 10 bài chưa
                    if template_id and quota.get(template_id, 0) < target_per_article:
                        suggested_topic = classification.get("suggested_topic", title)
                        logger.info(f"Adding to Category {template_id}: {suggested_topic}")
                        
                        try:
                            self.db.create_topic(
                                keyword=suggested_topic,
                                description=f"Source: {link}\nAI Reason: {classification.get('reason')}",
                                template_id=template_id
                            )
                            quota[template_id] += 1
                            total_created += 1
                            error_count = 0 # Reset error count on success
                        except Exception as e:
                            logger.error(f"Error creating topic: {e}")
                    else:
                        logger.info(f"Quota for template {template_id} reached or invalid ID. Skipping.")
                
        logger.info(f"Trend hunter balanced job finished. Total created: {total_created}")
        for tid, count in quota.items():
            logger.info(f"Template ID {tid}: {count}/{target_per_article}")
            
        return total_created

if __name__ == "__main__":
    # Test script
    service = TrendService()
    service.fetch_and_create_topics()
