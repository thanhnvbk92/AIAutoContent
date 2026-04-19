import os
from src.database.manager import DatabaseManager
from src.core.ai_engine import AIEngine

class ContentGeneratorService:
    def __init__(self):
        self.db = DatabaseManager()
        self.ai = AIEngine()

    def process_pending_topics(self, limit=10):
        """
        Quét các topic đang ở trạng thái 'pending' với giới hạn số lượng.
        """
        pending_topics = self.db.get_pending_topics()[:limit]
        print(f"Found {len(pending_topics)} topics to process in this batch (Limit: {limit}).")

        for topic in pending_topics:
            print(f"Processing topic: {topic.keyword}...")
            
            # 1. Cập nhật trạng thái topic thành 'processing'
            self.db.update_topic_status(topic.id, 'processing')
            
            # 2. Lấy Template cấu hình nếu có
            template_dict = None
            if getattr(topic, 'template_id', None):
                template_model = self.db.get_template_by_id(topic.template_id)
                if template_model:
                    template_dict = {
                        "system_prompt": template_model.system_prompt,
                        "user_prompt_template": template_model.user_prompt_template
                    }

            # 3. Tìm ảnh thật nếu là bài Review (Template ID 2)
            available_images = []
            if topic.template_id == 2:
                from src.modules.image_researcher import ImageResearcher
                researcher = ImageResearcher()
                available_images = researcher.find_images_sync(topic.keyword)

            # 4. Gọi AI để tạo nội dung
            result = self.ai.generate_content(topic.keyword, template=template_dict, available_images=available_images)

            if result["success"]:
                # 5. Lưu nội dung vào Database
                content = self.db.create_content(
                    topic_id=topic.id,
                    title=result["title"],
                    body=result["body"],
                    summary=result.get("summary"),
                    metadata={"source": "ai_engine_v1"}
                )
                print(f"Successfully generated content for topic: {topic.keyword} (Content ID: {content.id})")
                
                # 4. Cập nhật trạng thái topic thành 'completed'
                self.db.update_topic_status(topic.id, 'completed')
            else:
                print(f"Failed to generate content for {topic.keyword}: {result['error']}")
                # Cập nhật trạng thái topic thành 'failed' để biết lỗi
                self.db.update_topic_status(topic.id, 'failed')

if __name__ == "__main__":
    service = ContentGeneratorService()
    service.process_pending_topics()
