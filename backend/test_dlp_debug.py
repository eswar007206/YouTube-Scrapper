import sys
import os
sys.path.append(os.getcwd())

from app.youtube.backends.dlp import YtDlpBackend
from app.config import YOUTUBE_API_KEYS

def test():
    print(f"Loaded API Keys: {len(YOUTUBE_API_KEYS)}")
    backend = YtDlpBackend()
    url = "Xc6nC1AuqUA" # The ID from the user's screenshot
    print(f"Testing video ID: {url}")
    
    try:
        details = backend.get_video_details(url)
        if details:
            print("SUCCESS: Got details")
            print(details)
        else:
            print("FAILURE: Got None")
    except Exception as e:
        print(f"EXCEPTION: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
