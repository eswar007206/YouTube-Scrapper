from app.youtube.client import get_backend
from typing import Optional, Tuple, Dict, List

def extract_channel_id(url: str) -> Tuple[Optional[str], Optional[str]]:
    # returns (type, id)
    # type is 'id' or 'forHandle' or 'forUsername'
    
    if '/channel/' in url:
        return 'id', url.split('/channel/')[1].split('/')[0]
    elif '/@' in url:
        return 'forHandle', url.split('/@')[1].split('/')[0]
    elif '/user/' in url:
        return 'forUsername', url.split('/user/')[1].split('/')[0]
    return None, None

def get_channel_id(identifier: str, method: str, session_id: Optional[str] = None) -> str:
    return get_backend().get_channel_id(identifier, method, session_id)

def get_channel_stats(channel_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
    return get_backend().get_channel_stats(channel_id, session_id)

def get_channel_videos(channel_id: str, start_date: str, end_date: str, session_id: Optional[str] = None) -> List[str]:
    return get_backend().get_channel_videos(channel_id, start_date, end_date, session_id)

def get_playlist_items(playlist_id: str, session_id: Optional[str] = None) -> List[str]:
    return get_backend().get_playlist_items(playlist_id, session_id)
