from typing import Dict, List, Optional
import yt_dlp
from app.youtube.backend import YouTubeBackend
import datetime
from app.state import state

class YtDlpBackend(YouTubeBackend):
    def _get_opts(self):
        return {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'extract_flat': True,  # Don't download video, just metadata.
            # Anti-bot options
            'nocheckcertificate': True,
            'ignoreerrors': True,
            'logtostderr': False,
            'extractor_args': {'youtube': {'player_client': ['ios', 'android', 'web']}}
        }

    def _format_duration(self, seconds: int) -> str:
        # Simple ISO8061 duration formatter (PTxS)
        if not seconds:
            return "PT0S"
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        duration = "PT"
        if h > 0: duration += f"{h}H"
        if m > 0: duration += f"{m}M"
        if s > 0: duration += f"{s}S"
        return duration

    def _format_date(self, date_str: str) -> str:
        # yt-dlp returns YYYYMMDD
        if not date_str or len(date_str) != 8:
            return datetime.datetime.now().isoformat() + "Z"
        try:
            dt = datetime.datetime.strptime(date_str, "%Y%m%d")
            return dt.isoformat() + "Z"
        except:
            return date_str

    def get_video_details(self, video_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        url = f"https://www.youtube.com/watch?v={video_id}"
        opts = self._get_opts()
        opts['extract_flat'] = False # Need full details
        
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    print(f"YtDlp failed to extract info for {video_id}. It returned None. Check console for upstream yt-dlp errors.")
                    return None

                # Map to YouTube API structure
                return {
                    "id": video_id,
                    "snippet": {
                        "title": info.get("title"),
                        "channelId": info.get("channel_id"),
                        "channelTitle": info.get("uploader"),
                        "publishedAt": self._format_date(info.get("upload_date")),
                        "thumbnails": {
                            "high": {
                                "url": info.get("thumbnail")
                            }
                        }
                    },
                    "statistics": {
                        "viewCount": info.get("view_count", 0),
                        "likeCount": info.get("like_count", 0),
                        "commentCount": info.get("comment_count", 0)
                    },
                    "contentDetails": {
                        "duration": self._format_duration(info.get("duration", 0))
                    }
                }
        except Exception as e:
            print(f"YtDlp error for {video_id}: {e}")
            return None

    def get_channel_stats(self, channel_id: str, session_id: Optional[str] = None) -> Optional[Dict]:
        url = f"https://www.youtube.com/channel/{channel_id}"
        opts = self._get_opts()
        
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    "id": channel_id,
                    "snippet": {
                        "title": info.get("uploader") or info.get("title"),
                        "description": info.get("description"),
                    },
                    "statistics": {
                        "subscriberCount": info.get("subscriber_count", 0), 
                        "viewCount": info.get("view_count", 0),
                        "videoCount": 0 
                    }
                }
        except Exception:
            return None

    def get_video_comments(self, video_id: str, max_comments: int = 100, session_id: Optional[str] = None) -> List[Dict]:
        url = f"https://www.youtube.com/watch?v={video_id}"
        opts = self._get_opts()
        opts['getcomments'] = True
        opts['extract_flat'] = False
        
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                comments = info.get("comments", [])
                
                result = []
                for c in comments[:max_comments]:
                    # Granular check inside loop
                    if session_id and state.is_cancelled(session_id):
                        break
                    result.append({
                        "author": c.get("author"),
                        "text": c.get("text"),
                        "likes": c.get("like_count", 0)
                    })
                return result
        except Exception:
            return []

    def get_channel_id(self, identifier: str, method: str, session_id: Optional[str] = None) -> str:
        # construct url based on method
        if method == 'forHandle':
            url = f"https://www.youtube.com/@{identifier}"
        elif method == 'forUsername':
            url = f"https://www.youtube.com/user/{identifier}"
        else: # 'id'
             return identifier # Already an ID
             
        opts = self._get_opts()
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info.get("channel_id") or info.get("id")
        except Exception:
             raise ValueError(f"Channel not found: {identifier}")

    def get_channel_videos(self, channel_id: str, start_date: str, end_date: str, session_id: Optional[str] = None) -> List[str]:
        url = f"https://www.youtube.com/channel/{channel_id}/videos"
        opts = self._get_opts()
        opts['extract_flat'] = True
        opts['dateafter'] = start_date.replace("-", "")
        opts['datebefore'] = end_date.replace("-", "")
        opts.pop('playlistend', None)
        
        videos = []
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if 'entries' in info:
                    for entry in info['entries']:
                        # Granular check
                        if session_id and state.is_cancelled(session_id):
                            break
                        videos.append(entry['id'])
        except Exception:
            pass
            
        return videos

    def get_playlist_items(self, playlist_id: str, session_id: Optional[str] = None) -> List[str]:
        url = f"https://www.youtube.com/playlist?list={playlist_id}"
        opts = self._get_opts()
        opts['extract_flat'] = True
        
        videos = []
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if 'entries' in info:
                    for entry in info['entries']:
                        # Granular check
                        if session_id and state.is_cancelled(session_id):
                            break
                        videos.append(entry['id'])
        except Exception:
            pass
        return videos

    def get_videos_details(self, video_ids: List[str], session_id: Optional[str] = None) -> List[Dict]:
        results = []
        for vid in video_ids:
            # Granular check
            if session_id and state.is_cancelled(session_id):
                break
            details = self.get_video_details(vid, session_id)
            if details:
                results.append(details)
        return results
