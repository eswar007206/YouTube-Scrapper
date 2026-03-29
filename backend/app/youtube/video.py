from app.youtube.client import get_backend
from typing import Optional, Dict, List
import re

def extract_video_id(url: str) -> str:
    patterns = [
        r'(?:v=|/)([0-9A-Za-z_-]{11}).*',
        r'youtu\.be/([0-9A-Za-z_-]{11})',
        r'embed/([0-9A-Za-z_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_video_details(video_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
    return get_backend().get_video_details(video_id, session_id)

def get_videos_details(video_ids: List[str], session_id: Optional[str] = None) -> List[Dict]:
    return get_backend().get_videos_details(video_ids, session_id)
