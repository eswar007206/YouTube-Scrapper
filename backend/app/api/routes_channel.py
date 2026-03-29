from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from typing import List
from app.services.channel_service import process_channel_range
from app.state import state
from app.quota_manager import quota_manager
import uuid

router = APIRouter()

class ChannelRequest(BaseModel):
    channel_url: str
    start_date: str
    end_date: str
    output_format: List[str] = ["md"]
    comments_limit: int = 100
    api_keys: List[str] = []
    output_path: str = None

@router.post("/channel")
def scrape_channel(req: ChannelRequest, background_tasks: BackgroundTasks):
    session_id = str(uuid.uuid4())
    
    # Initialize backend
    from app.youtube import client
    client.init_backend(req.api_keys)
    
    # Initialize quota with keys if present
    if req.api_keys:
        quota_manager.initialize(req.api_keys)
    
    # Create session (total unknown yet, set to 0)
    state.create_session(session_id, 0)
    
    output_props = {
        "formats": req.output_format,
        "comments_limit": req.comments_limit
    }
    
    background_tasks.add_task(
        process_channel_range, 
        session_id, 
        req.channel_url, 
        req.start_date, 
        req.end_date, 
        output_props,
        req.output_path
    )
    
    # Determine key source for response message
    key_source = "カスタムAPIキー" if req.api_keys else "デフォルトAPIキー"
    user_key_count = len(req.api_keys) if req.api_keys else 0
    
    return {
        "session_id": session_id, 
        "message": f"チャンネル分析を開始しました（{key_source}を使用中）",
        "using_custom_keys": bool(req.api_keys),
        "custom_key_count": user_key_count
    }
