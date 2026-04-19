from src.database.session import SessionLocal
from src.database.models import Topic, Content, Analytics, PromptTemplate, SystemSetting

class DatabaseManager:
    def __init__(self):
        self.session_factory = SessionLocal

    def get_session(self):
        """Trả về một session mới để làm việc với DB."""
        return self.session_factory()

    # --- Setting Methods ---
    def get_setting(self, key: str, default: str = None) -> str:
        with self.get_session() as session:
            setting = session.query(SystemSetting).filter(SystemSetting.key == key).first()
            return setting.value if setting else default

    def set_setting(self, key: str, value: str, description: str = None):
        with self.get_session() as session:
            setting = session.query(SystemSetting).filter(SystemSetting.key == key).first()
            if not setting:
                setting = SystemSetting(key=key, value=str(value), description=description)
                session.add(setting)
            else:
                setting.value = str(value)
                if description:
                    setting.description = description
            session.commit()

    def get_all_settings(self):
        with self.get_session() as session:
            return session.query(SystemSetting).all()

    # --- Topic Methods ---
    def create_topic(self, keyword: str, description: str = None, template_id: int = None) -> Topic:
        with self.get_session() as session:
            new_topic = Topic(keyword=keyword, description=description, template_id=template_id)
            session.add(new_topic)
            session.commit()
            session.refresh(new_topic)
            return new_topic

    def get_topic_by_keyword(self, keyword: str) -> Topic:
        with self.get_session() as session:
            return session.query(Topic).filter(Topic.keyword == keyword).first()

    def get_pending_topics(self):
        with self.get_session() as session:
            return session.query(Topic).filter(Topic.status == 'pending').all()

    def get_all_topics(self):
        with self.get_session() as session:
            return session.query(Topic).order_by(Topic.id.desc()).all()

    def update_topic_status(self, topic_id: int, status: str):
        """Cập nhật trạng thái của topic."""
        from datetime import datetime
        with self.get_session() as session:
            topic = session.query(Topic).filter(Topic.id == topic_id).first()
            if topic:
                topic.status = status
                if status == 'completed':
                    topic.completed_at = datetime.utcnow()
                session.commit()
    # --- Template Methods ---
    def get_all_templates(self):
        with self.get_session() as session:
            return session.query(PromptTemplate).all()

    def get_template_by_id(self, template_id: int) -> PromptTemplate:
        with self.get_session() as session:
            return session.query(PromptTemplate).filter(PromptTemplate.id == template_id).first()

    def update_template_category(self, template_id: int, wp_category_id: int):
        with self.get_session() as session:
            template = session.query(PromptTemplate).filter(PromptTemplate.id == template_id).first()
            if template:
                template.wp_category_id = wp_category_id
                session.commit()

    # --- Content Methods ---
    def create_content(self, topic_id: int, title: str, body: str, summary: str = None, metadata: dict = None) -> Content:
        with self.get_session() as session:
            new_content = Content(
                topic_id=topic_id,
                title=title,
                body=body,
                summary=summary,
                metadata_json=metadata
            )
            session.add(new_content)
            session.commit()
            session.refresh(new_content)
            return new_content

    def update_content_status(self, content_id: int, status: str):
        with self.get_session() as session:
            content = session.query(Content).filter(Content.id == content_id).first()
            if content:
                content.status = status
                session.commit()

    def get_content_by_topic_id(self, topic_id: int) -> Content:
        with self.get_session() as session:
            return session.query(Content).filter(Content.topic_id == topic_id).first()

    def get_unpublished_contents(self):
        with self.get_session() as session:
            return session.query(Content).filter(Content.status == 'draft').all()

    def mark_content_published(self, content_id: int, url: str):
        from datetime import datetime
        with self.get_session() as session:
            content = session.query(Content).filter(Content.id == content_id).first()
            if content:
                content.status = 'published'
                content.url = url
                content.published_at = datetime.utcnow()
                # Đồng bộ trạng thái của Topic tương ứng sang published
                topic = session.query(Topic).filter(Topic.id == content.topic_id).first()
                if topic:
                    topic.status = 'published'
                session.commit()

    # --- Analytics Methods ---
    def update_analytics(self, content_id: int, views: int = 0, clicks: int = 0):
        with self.get_session() as session:
            analytics = session.query(Analytics).filter(Analytics.content_id == content_id).first()
            if not analytics:
                analytics = Analytics(content_id=content_id, views=views, clicks=clicks)
                session.add(analytics)
            else:
                analytics.views += views
                analytics.clicks += clicks
            session.commit()

    def get_all_analytics(self):
        with self.get_session() as session:
            # Trả về kết hợp thông tin Analytics và Content tương ứng
            results = session.query(Analytics, Content).join(Content, Analytics.content_id == Content.id).all()
            return results

