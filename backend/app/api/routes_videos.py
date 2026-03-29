from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List
from app.services.video_service import process_video_list
from app.state import state
from app.quota_manager import quota_manager
import uuid

router = APIRouter()

class VideoRequest(BaseModel):
    video_urls: List[str]
    output_format: List[str] = ["md"]
    comments_limit: int = 100
    api_keys: List[str] = []
    output_path: str = None

@router.post("/videos")
def scrape_videos(req: VideoRequest, background_tasks: BackgroundTasks):
    session_id = str(uuid.uuid4())
    
    # Initialize backend
    from app.youtube import client
    client.init_backend(req.api_keys)
    
    # Initialize quota manager with keys if present
    if req.api_keys:
        quota_manager.initialize(req.api_keys)
    
    # Create session
    state.create_session(session_id, len(req.video_urls))
    
    # Start background task
    output_props = {
        "formats": req.output_format,
        "comments_limit": req.comments_limit
    }
    
    background_tasks.add_task(process_video_list, session_id, req.video_urls, output_props, req.output_path)
    
    # Determine key source for response message
    key_source = "カスタムAPIキー" if req.api_keys else "デフォルトAPIキー"
    user_key_count = len(req.api_keys) if req.api_keys else 0
    
    return {
        "session_id": session_id, 
        "message": f"処理を開始しました（{key_source}を使用中）",
        "using_custom_keys": bool(req.api_keys),
        "custom_key_count": user_key_count
    }
