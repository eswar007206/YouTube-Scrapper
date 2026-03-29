from abc import ABC, abstractmethod
from typing import Dict, List, Optional

class QuotaExhaustedException(Exception):
    pass

class YouTubeBackend(ABC):
    @abstractmethod
    def get_video_details(self, video_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        pass

    @abstractmethod
    def get_channel_stats(self, channel_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        pass

    @abstractmethod
    def get_video_comments(self, video_id: str, max_comments: int = 100, session_id: Optional[str] = None) -> List[Dict]:
        pass

    @abstractmethod
    def get_channel_id(self, identifier: str, method: str, session_id: Optional[str] = None) -> str:
        """
        method: 'id', 'forHandle', 'forUsername'
        """
        pass

    @abstractmethod
    def get_channel_videos(self, channel_id: str, start_date: str, end_date: str, session_id: Optional[str] = None) -> List[str]:
        pass

    @abstractmethod
    def get_playlist_items(self, playlist_id: str, session_id: Optional[str] = None) -> List[str]:
        pass

    @abstractmethod
    def get_videos_details(self, video_ids: List[str], session_id: Optional[str] = None) -> List[Dict]:
        pass
