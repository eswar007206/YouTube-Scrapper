from app.youtube.client import get_backend
from typing import Optional

def get_video_comments(video_id: str, max_comments: int = 100, session_id: Optional[str] = None) -> list:
    return get_backend().get_video_comments(video_id, max_comments, session_id)
