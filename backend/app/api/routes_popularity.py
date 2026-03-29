from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from typing import List
from app.services.popularity_service import process_popularity_check
from app.state import state
from app.quota_manager import quota_manager
import uuid

router = APIRouter()

class PopularityRequest(BaseModel):
    channel_urls: List[str]
    output_format: List[str] = ["md", "csv"]
    api_keys: List[str] = []
    output_path: str = None
    days_filter: int = None
    top_n: int = None
    bottom_n: int = None

@router.post("/popularity")
def check_popularity(req: PopularityRequest, background_tasks: BackgroundTasks):
    # Validate max 10 channels
    if len(req.channel_urls) > 10:
        return {"error": "最大10チャンネルまで指定できます"}, 400
    
    if len(req.channel_urls) == 0:
        return {"error": "少なくとも1つのチャンネルURLを入力してください"}, 400
    
    session_id = str(uuid.uuid4())
    
    # Initialize backend
    from app.youtube import client
    client.init_backend(req.api_keys)
    
    # Initialize quota manager with keys if present
    if req.api_keys:
        quota_manager.initialize(req.api_keys)
    
    # Create session
    state.create_session(session_id, len(req.channel_urls))
    
    # Start background task
    output_props = {
        "formats": req.output_format
    }
    
    background_tasks.add_task(
        process_popularity_check, 
        session_id, 
        req.channel_urls, 
        output_props,
        req.output_path,
        days_filter=req.days_filter,
        top_n=req.top_n,
        bottom_n=req.bottom_n
    )
    
    # Determine key source for response message
    key_source = "カスタムAPIキー" if req.api_keys else "デフォルトAPIキー"
    user_key_count = len(req.api_keys) if req.api_keys else 0
    
    return {
        "session_id": session_id, 
        "message": f"人気度分析を開始しました（{key_source}を使用中）",
        "using_custom_keys": bool(req.api_keys),
        "custom_key_count": user_key_count
    }
