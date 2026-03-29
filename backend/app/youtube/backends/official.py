from typing import Dict, List, Optional
import httpx
from app.youtube.backend import YouTubeBackend, QuotaExhaustedException
from app.quota_manager import quota_manager
from app.config import (
    COST_VIDEO_DETAILS,
    COST_CHANNEL_DETAILS,
    COST_COMMENTS_LIST,
    COST_SEARCH_LIST,
    COST_PLAYLIST_ITEMS
)
from app.state import state

BASE_URL = "https://www.googleapis.com/youtube/v3"

def youtube_get(endpoint: str, params: Dict, cost: int) -> Dict:
    """
    Generic YouTube API GET request with quota management.
    """
    # Get a key with sufficient quota
    api_key = quota_manager.get_key(cost)
    
    # Add key to params
    params["key"] = api_key
    
    for _ in range(3):
        try:
            response = httpx.get(
                f"{BASE_URL}/{endpoint}",
                params=params,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 403:
                raise QuotaExhaustedException("403 Quota Exceeded from API")
            raise e

        except httpx.RequestError:
            # Network error, retry
            continue

class OfficialBackend(YouTubeBackend):
    def get_video_details(self, video_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        data = youtube_get(
            "videos",
            {
                "part": "snippet,statistics,contentDetails",
                "id": video_id
            },
            COST_VIDEO_DETAILS
        )
        if not data.get("items"):
            return None
        return data["items"][0]

    def get_channel_stats(self, channel_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        data = youtube_get(
            "channels",
            {
                "part": "statistics,snippet,contentDetails",
                "id": channel_id
            },
            COST_CHANNEL_DETAILS
        )
        if not data.get("items"):
            return None
        return data["items"][0]

    def get_video_comments(self, video_id: str, max_comments: int = 100, session_id: Optional[str] = None) -> List[Dict]:
        comments = []
        next_page_token = None
        
        while len(comments) < max_comments:
            # Granular check
            if session_id and state.is_cancelled(session_id):
                break

            params = {
                "part": "snippet",
                "videoId": video_id,
                "order": "relevance",
                "maxResults": min(100, max_comments - len(comments))
            }
            if next_page_token:
                params["pageToken"] = next_page_token
                
            try:
                data = youtube_get("commentThreads", params, COST_COMMENTS_LIST)
                
                for item in data.get("items", []):
                    top = item["snippet"]["topLevelComment"]["snippet"]
                    comments.append({
                        "author": top["authorDisplayName"],
                        "text": top["textDisplay"],
                        "likes": top["likeCount"]
                    })
                    
                next_page_token = data.get("nextPageToken")
                if not next_page_token:
                    break
            except Exception as e:
                # Basic error handling as expected by the original code
                if "403" in str(e):
                    break
                raise e
                
        return comments[:max_comments]

    def get_channel_id(self, identifier: str, method: str, session_id: Optional[str] = None) -> str:
        params = {"part": "id"}
        params[method] = identifier
        
        data = youtube_get("channels", params, COST_CHANNEL_DETAILS)
        
        if not data.get("items"):
            raise ValueError(f"Channel not found: {identifier}")
            
        return data["items"][0]["id"]

    def get_channel_videos(self, channel_id: str, start_date: str, end_date: str, session_id: Optional[str] = None) -> List[str]:
        videos = []
        next_page_token = None
        
        published_after = f"{start_date}T00:00:00Z"
        published_before = f"{end_date}T23:59:59Z"
        
        while True:
            # Granular check
            if session_id and state.is_cancelled(session_id):
                break

            params = {
                "part": "id",
                "channelId": channel_id,
                "type": "video",
                "order": "date",
                "publishedAfter": published_after,
                "publishedBefore": published_before,
                "maxResults": 50
            }
            if next_page_token:
                params["pageToken"] = next_page_token
                
            data = youtube_get("search", params, COST_SEARCH_LIST)
            
            for item in data.get("items", []):
                videos.append(item["id"]["videoId"])
                
            next_page_token = data.get("nextPageToken")
            if not next_page_token:
                break
                
        return videos

    def get_playlist_items(self, playlist_id: str, session_id: Optional[str] = None) -> List[str]:
        videos = []
        next_page_token = None
        
        while True:
            # Granular check
            if session_id and state.is_cancelled(session_id):
                break

            params = {
                "part": "contentDetails",
                "playlistId": playlist_id,
                "maxResults": 50
            }
            if next_page_token:
                params["pageToken"] = next_page_token
                
            data = youtube_get("playlistItems", params, COST_PLAYLIST_ITEMS)
            
            for item in data.get("items", []):
                # Sometimes playlist items might be missing contentDetails or videoId
                try:
                    videos.append(item["contentDetails"]["videoId"])
                except (KeyError, TypeError):
                    continue
                
            next_page_token = data.get("nextPageToken")
            if not next_page_token:
                break
                
        return videos

    def get_videos_details(self, video_ids: List[str], session_id: Optional[str] = None) -> List[Dict]:
        all_details = []
        # Chunk into 50s
        for i in range(0, len(video_ids), 50):
            # Granular check
            if session_id and state.is_cancelled(session_id):
                break

            chunk = video_ids[i:i+50]
            if not chunk:
                continue
                
            data = youtube_get(
                "videos",
                {
                    "part": "snippet,statistics,contentDetails",
                    "id": ",".join(chunk)
                },
                COST_VIDEO_DETAILS
            )
            all_details.extend(data.get("items", []))
            
        return all_details
