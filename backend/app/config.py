import os
from dotenv import load_dotenv

load_dotenv()

def get_api_keys():
    keys = []
    # Try to load up to 10 keys to be safe, though user specified 5
    for i in range(1, 11):
        key = os.getenv(f"YOUTUBE_API_KEY_{i}")
        if key:
            keys.append(key)
    return keys

# Default to empty list if not found
YOUTUBE_API_KEYS = get_api_keys()

# Default quota limit per key
DAILY_QUOTA_PER_KEY = int(os.getenv("DAILY_QUOTA_LIMIT", 10000))

# Safe usage ratio (stop using key after 65% utilization to be safe)
SAFE_USAGE_RATIO = 0.65

# Cost table
COST_VIDEO_DETAILS = 1
COST_CHANNEL_DETAILS = 1
COST_SEARCH_LIST = 100
COST_COMMENTS_LIST = 1
COST_PLAYLIST_ITEMS = 1
