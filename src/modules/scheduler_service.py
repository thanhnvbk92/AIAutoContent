from apscheduler.schedulers.background import BackgroundScheduler
from src.modules.content_generator import ContentGeneratorService
import time
import logging
from src.modules.publisher_service import PublisherService
from src.modules.trend_service import TrendService
from src.modules.researcher_service import ResearcherService
from src.database.manager import DatabaseManager

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SchedulerService:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.generator = ContentGeneratorService()
        self.publisher = PublisherService()
        self.trend_service = TrendService()
        self.researcher = ResearcherService()
        self.db = DatabaseManager()
        self.is_running = False

    def start(self, interval_minutes: int = None):
        """Bắt đầu bộ lập lịch. Nếu không truyền interval, sẽ đọc từ DB."""
        if self.is_running:
            logger.info("Scheduler is already running.")
            return

        # Đọc cấu hình từ DB nếu không được truyền vào
        if interval_minutes is None:
            db_interval = self.db.get_setting("auto_pilot_interval", "120")
            interval_minutes = int(db_interval)
            
        batch_limit = int(self.db.get_setting("batch_limit", "10"))

        logger.info(f"Starting scheduler with interval: {interval_minutes} minutes, Batch Limit: {batch_limit}")
        
        # Job 1: Quét và viết bài (Xử lý 40 bài mỗi lượt)
        self.scheduler.add_job(
            self.generator.process_pending_topics, 
            'interval', 
            minutes=interval_minutes,
            id='content_generation_job',
            kwargs={'limit': batch_limit},
            replace_existing=True
        )
        
        # Job 2: Quét và đăng bài
        self.scheduler.add_job(
            self.publisher.process_unpublished_contents, 
            'interval', 
            minutes=interval_minutes,
            id='content_publish_job',
            replace_existing=True
        )
        
        # Job 3: Săn tin (Trend Hunter) - Chạy cùng chu kỳ 2 tiếng để nạp 40 bài cân bằng
        self.scheduler.add_job(
            self.trend_service.fetch_and_create_topics, 
            'interval', 
            minutes=interval_minutes, 
            id='trend_hunter_job', 
            kwargs={'target_per_article': 10},
            replace_existing=True
        )
        
        # Job 4: Researcher (Nghiên cứu sâu) mỗi 24 giờ
        self.scheduler.add_job(self.researcher.research_and_cron_topics, 'interval', hours=24, id='viral_research_job', replace_existing=True)

        self.scheduler.start()
        self.is_running = True
        logger.info("Scheduler started successfully.")

    def stop(self):
        """Dừng bộ lập lịch."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            self.is_running = False
            logger.info("Scheduler stopped.")

    def restart(self, new_interval_minutes: int = None):
        """Khởi động lại scheduler với chu kỳ mới (Hot-Reload)."""
        logger.info("Restarting scheduler with new settings...")
        self.stop()
        # Re-initialize scheduler to avoid issues with closed instances
        self.scheduler = BackgroundScheduler()
        self.start(interval_minutes=new_interval_minutes)

if __name__ == "__main__":
    # Test block
    service = SchedulerService()
    service.start(interval_minutes=1) # Chạy thử mỗi 1 phút để test
    
    print("Scheduler started. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        service.stop()
