from typing import Dict, List, Optional
from app.youtube.backend import YouTubeBackend, QuotaExhaustedException
from app.youtube.backends.official import OfficialBackend
from app.youtube.backends.dlp import YtDlpBackend
import logging

class HybridBackend(YouTubeBackend):
    def __init__(self):
        self.official = OfficialBackend()
        self.dlp = YtDlpBackend()
        self.logger = logging.getLogger(__name__)

    def get_video_details(self, video_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        try:
            return self.official.get_video_details(video_id, session_id)
        except QuotaExhaustedException:
            self.logger.warning(f"Quota exhausted for video {video_id}, falling back to DLP")
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for video {video_id}")
            return self.dlp.get_video_details(video_id, session_id)

    def get_channel_stats(self, channel_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        try:
            return self.official.get_channel_stats(channel_id, session_id)
        except QuotaExhaustedException:
            self.logger.warning(f"Quota exhausted for channel {channel_id}, falling back to DLP")
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for channel {channel_id}")
            return self.dlp.get_channel_stats(channel_id, session_id)

    def get_video_comments(self, video_id: str, max_comments: int = 100, session_id: Optional[str] = None) -> List[Dict]:
        try:
            return self.official.get_video_comments(video_id, max_comments, session_id)
        except QuotaExhaustedException:
            self.logger.warning(f"Quota exhausted for comments {video_id}, falling back to DLP")
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for comments")
            return self.dlp.get_video_comments(video_id, max_comments, session_id)

    def get_channel_id(self, identifier: str, method: str, session_id: Optional[str] = None) -> str:
        try:
            return self.official.get_channel_id(identifier, method, session_id)
        except QuotaExhaustedException:
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for channel resolution")
            return self.dlp.get_channel_id(identifier, method, session_id)

    def get_channel_videos(self, channel_id: str, start_date: str, end_date: str, session_id: Optional[str] = None) -> List[str]:
        try:
            return self.official.get_channel_videos(channel_id, start_date, end_date, session_id)
        except QuotaExhaustedException:
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for video search")
            return self.dlp.get_channel_videos(channel_id, start_date, end_date, session_id)

    def get_playlist_items(self, playlist_id: str, session_id: Optional[str] = None) -> List[str]:
        try:
            return self.official.get_playlist_items(playlist_id, session_id)
        except QuotaExhaustedException:
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for playlist items")
            return self.dlp.get_playlist_items(playlist_id, session_id)

    def get_videos_details(self, video_ids: List[str], session_id: Optional[str] = None) -> List[Dict]:
        try:
            return self.official.get_videos_details(video_ids, session_id)
        except QuotaExhaustedException:
            print(f"Warning: API Quota exhausted, falling back to yt-dlp for video details batch")
            return self.dlp.get_videos_details(video_ids, session_id)
