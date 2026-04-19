import sys
import os
from dotenv import load_dotenv
from src.database.manager import DatabaseManager
from src.database.models import Topic, Content, PromptTemplate
from src.modules.publisher_service import PublisherService

load_dotenv()

def create_test_post():
    db_manager = DatabaseManager()
    with db_manager.get_session() as session:
        import time
        ts = int(time.time())
        # 1. Tạo Topic giả lập với keyword duy nhất
        new_topic = Topic(
            keyword=f"Test WordPress Publication {ts}",
            description="A test article to verify WP API integration",
            status="completed"
        )
        session.add(new_topic)
        session.flush()
        
        # 2. Tạo Content giả lập ở trạng thái draft
        new_content = Content(
            topic_id=new_topic.id,
            title="Sức mạnh của AI trong việc tạo nội dung tự động 2026",
            body="""
## Giới thiệu
Đây là một bài viết được sinh tự động và đẩy lên WordPress thông qua REST API.

## Tại sao nên dùng AI?
- Tiết kiệm thời gian.
- Nội dung phong phú.
- Hình ảnh minh họa sống động.

![AI Technology](https://image.pollinations.ai/prompt/artificial%20intelligence%20robot%20working?width=800&height=400&nologo=true)

## Kết luận
Hệ thống đã sẵn sàng vận hành.
""",
            summary="Bài viết thử nghiệm đẩy nội dung lên WordPress",
            status="draft"
        )
        session.add(new_content)
        session.commit()
        print(f"Created test draft content with ID: {new_content.id}")
        return new_content.id

if __name__ == "__main__":
    # Bước 1: Tạo bài viết giả lập
    content_id = create_test_post()
    
    # Bước 2: Chạy Publisher
    print("Starting Publisher Service to push to WordPress...")
    service = PublisherService()
    service.process_unpublished_contents()
    print("Test finished.")
