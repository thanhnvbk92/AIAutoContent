from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from contextlib import asynccontextmanager
from src.database.manager import DatabaseManager
from src.modules.content_generator import ContentGeneratorService
from src.modules.scheduler_service import SchedulerService
from src.database.models import Topic
import uvicorn

# Khởi tạo Global Scheduler
scheduler_service = SchedulerService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Khởi động Backend Scheduler (Mỗi 1 phút quét 1 lần)
    scheduler_service.start(interval_minutes=1)
    yield
    # Dừng scheduler khi tắt server
    scheduler_service.stop()

app = FastAPI(title="AI Auto Content API", lifespan=lifespan)

# Cấu hình CORS để React có thể gọi API từ port khác
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong production, hãy thay bằng domain cụ thể
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

import os
export_dir = os.path.join(os.getcwd(), 'exports')
if not os.path.exists(export_dir):
    os.makedirs(export_dir)
app.mount("/exports", StaticFiles(directory="exports"), name="exports")

# Models for API
class TopicCreate(BaseModel):
    keyword: str
    description: Optional[str] = None
    template_id: Optional[int] = None

class TemplateResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    wp_category_id: Optional[int]
    system_prompt: str
    user_prompt_template: str

class TopicResponse(BaseModel):
    id: int
    keyword: str
    description: Optional[str]
    status: str
    created_at: Optional[str]
    completed_at: Optional[str]

class StatsResponse(BaseModel):
    total_topics: int
    pending: int
    completed: int
    published: int

class HistoryResponse(BaseModel):
    id: int
    topic_id: int
    title: str
    summary: Optional[str]
    url: Optional[str]
    created_at: Optional[str]
    completed_at: Optional[str]
    published_at: Optional[str]

class AnalyticsResponse(BaseModel):
    content_id: int
    title: str
    views: int
    clicks: int
    conversions: int

# Dependency
def get_db_manager():
    return DatabaseManager()

@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(db: DatabaseManager = Depends(get_db_manager)):
    all_topics = db.get_all_topics()
    pending = sum(1 for t in all_topics if t.status == 'pending')
    completed = sum(1 for t in all_topics if t.status == 'completed')
    published = sum(1 for t in all_topics if t.status == 'published')
    
    return {
        "total_topics": len(all_topics), 
        "pending": pending,
        "completed": completed,
        "published": published
    }

@app.get("/api/topics", response_model=List[TopicResponse])
async def get_topics(db: DatabaseManager = Depends(get_db_manager)):
    topics = db.get_all_topics()
    return [
        {
            "id": t.id,
            "keyword": t.keyword,
            "description": t.description,
            "status": t.status,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None
        } for t in topics
    ]

@app.get("/api/templates", response_model=List[TemplateResponse])
async def get_templates(db: DatabaseManager = Depends(get_db_manager)):
    return db.get_all_templates()

@app.get("/api/history", response_model=List[HistoryResponse])
async def get_history(db: DatabaseManager = Depends(get_db_manager)):
    # Query tất cả Topic đã published
    topics = db.get_all_topics()
    published_topics = [t for t in topics if t.status == 'published']
    
    result = []
    for t in published_topics:
        content = db.get_content_by_topic_id(t.id)
        if content and content.status == 'published':
            result.append({
                "id": content.id,
                "topic_id": t.id,
                "title": content.title,
                "summary": content.summary,
                "url": content.url,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "completed_at": t.completed_at.isoformat() if t.completed_at else None,
                "published_at": content.published_at.isoformat() if content.published_at else None
            })
    return result

@app.get("/api/topics/{topic_id}/content")
async def get_topic_content(topic_id: int, db: DatabaseManager = Depends(get_db_manager)):
    content = db.get_content_by_topic_id(topic_id)
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    return {"title": content.title, "body": content.body, "summary": content.summary}

@app.get("/api/analytics", response_model=List[AnalyticsResponse])
async def get_analytics(db: DatabaseManager = Depends(get_db_manager)):
    results = db.get_all_analytics()
    return [
        {
            "content_id": r.Analytics.content_id,
            "title": r.Content.title,
            "views": r.Analytics.views,
            "clicks": r.Analytics.clicks,
            "conversions": r.Analytics.conversions
        } for r in results
    ]

@app.post("/api/analytics/track/{content_id}")
async def track_analytics(content_id: int, views: int = 0, clicks: int = 0, db: DatabaseManager = Depends(get_db_manager)):
    db.update_analytics(content_id=content_id, views=views, clicks=clicks)
    return {"message": "Tracking updated"}

@app.post("/api/templates/{template_id}/category")
async def update_template_category(template_id: int, wp_category_id: int, db: DatabaseManager = Depends(get_db_manager)):
    db.update_template_category(template_id, wp_category_id)
    return {"message": "Template category updated"}


@app.post("/api/topics", response_model=TopicResponse)
async def add_topic(payload: TopicCreate, db: DatabaseManager = Depends(get_db_manager)):
    new_topic = db.create_topic(keyword=payload.keyword, description=payload.description, template_id=payload.template_id)
    return new_topic

class SettingUpdate(BaseModel):
    auto_pilot_interval: int
    batch_limit: int
    ai_model_pool: str

@app.get("/api/settings")
async def get_settings(db: DatabaseManager = Depends(get_db_manager)):
    interval = db.get_setting("auto_pilot_interval", "120")
    limit = db.get_setting("batch_limit", "10")
    pool = db.get_setting("ai_model_pool", "google/gemma-2-9b-it:free,meta-llama/llama-3-8b-instruct:free")
    return {
        "auto_pilot_interval": int(interval),
        "batch_limit": int(limit),
        "ai_model_pool": pool
    }

@app.post("/api/settings")
async def update_settings(payload: SettingUpdate, db: DatabaseManager = Depends(get_db_manager)):
    db.set_setting("auto_pilot_interval", str(payload.auto_pilot_interval), "Chu kỳ chạy tự động (phút)")
    db.set_setting("batch_limit", str(payload.batch_limit), "Số lượng bài viết mỗi lượt")
    db.set_setting("ai_model_pool", payload.ai_model_pool, "Danh sách Model AI dự phòng")
    
    # Reload Scheduler với thông số mới
    scheduler_service.restart(new_interval_minutes=payload.auto_pilot_interval)
    
    return {"message": "Settings updated and Scheduler restarted"}

@app.post("/api/run-pipeline")
async def run_pipeline(background_tasks: BackgroundTasks):
    service = ContentGeneratorService()
    # Sử dụng batch size từ settings
    db = DatabaseManager()
    limit = int(db.get_setting("batch_limit", "10"))
    background_tasks.add_task(service.process_pending_topics, limit=limit)
    return {"message": f"Pipeline execution started in background (Limit: {limit})"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)


