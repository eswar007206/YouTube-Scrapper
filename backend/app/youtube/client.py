from typing import Optional, List
from app.youtube.backend import YouTubeBackend
from app.youtube.backends.hybrid import HybridBackend
from app.youtube.backends.dlp import YtDlpBackend
from app.config import YOUTUBE_API_KEYS

_current_backend: Optional[YouTubeBackend] = None

def init_backend(api_keys: List[str] = None):
    global _current_backend
    
    # Merge env keys with request keys (user keys first = priority)
    user_keys = list(api_keys) if api_keys else []
    env_keys = [k for k in YOUTUBE_API_KEYS if k not in user_keys]
    keys = user_keys + env_keys
    
    # Log which key source is being used
    if user_keys:
        print(f"🔑 [API Keys] Using {len(user_keys)} USER-PROVIDED key(s) (priority)")
        for i, key in enumerate(user_keys):
            print(f"   └─ User Key {i+1}: {key[:8]}...{key[-4:]}")
    if env_keys:
        print(f"🔑 [API Keys] Using {len(env_keys)} ENV key(s) (fallback)")
        for i, key in enumerate(env_keys):
            print(f"   └─ Env Key {i+1}: {key[:8]}...{key[-4:]}")
    if not keys:
        print("⚠️ [API Keys] No API keys available - using yt-dlp only")
    
    if len(keys) > 0:
        # Initialize QuotaManager centrally here if needed, or caller does it.
        # Ideally client should ensure QM is aware of new keys
        from app.quota_manager import quota_manager
        quota_manager.initialize(keys)
        
        _current_backend = HybridBackend()
    else:
        _current_backend = YtDlpBackend()

def get_backend() -> YouTubeBackend:
    global _current_backend
    if not _current_backend:
        # Default to DLP if not initialized, useful for testing/scripts
        print("Warning: Backend not initialized, defaulting to YtDlpBackend")
        _current_backend = YtDlpBackend()
    return _current_backend
