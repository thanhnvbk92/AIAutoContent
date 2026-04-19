from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Topic(Base):
    __tablename__ = 'topics'

    id = Column(Integer, primary_key=True, autoincrement=True)
    keyword = Column(String(255), nullable=False, unique=True)
    description = Column(Text)
    status = Column(String(50), default='pending')  # pending, processing, completed, failed
    template_id = Column(Integer, ForeignKey('prompt_templates.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    contents = relationship("Content", back_populates="topic")
    template = relationship("PromptTemplate", back_populates="topics")

class PromptTemplate(Base):
    __tablename__ = 'prompt_templates'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    system_prompt = Column(Text, nullable=False)
    user_prompt_template = Column(Text, nullable=False)
    wp_category_id = Column(Integer, nullable=True) # ID của danh mục trên WordPress
    created_at = Column(DateTime, default=datetime.utcnow)

    topics = relationship("Topic", back_populates="template")

class Content(Base):
    __tablename__ = 'contents'

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_id = Column(Integer, ForeignKey('topics.id'), nullable=False)
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    summary = Column(Text)
    status = Column(String(50), default='draft')  # draft, scheduled, published, failed
    publish_date = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    url = Column(String(500), nullable=True) # Link to website
    metadata_json = Column(JSON, nullable=True) # Store extra info like SEO, tags, etc.
    
    topic = relationship("Topic", back_populates="contents")
    analytics = relationship("Analytics", back_populates="content")

class Analytics(Base):
    __tablename__ = 'analytics'

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_id = Column(Integer, ForeignKey('contents.id'), nullable=False)
    views = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    content = relationship("Content", back_populates="analytics")

class SystemSetting(Base):
    __tablename__ = 'system_settings'

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), nullable=False, unique=True)
    value = Column(String(500), nullable=False)
    description = Column(String(255), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
