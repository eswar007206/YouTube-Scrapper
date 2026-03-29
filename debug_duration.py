
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.video_service import parse_iso_duration
from app.youtube import video, client

# Init backend (using yt-dlp by default if no key, but video details might need valid key or scrape)
# If using yt-dlp backend, extract_info returns different structure than API.
# Let's check what 'video.get_video_details' does.

def debug_duration():
    # Test parser
    d1 = "PT1H2M3S"
    print(f"Parsing {d1} -> {parse_iso_duration(d1)}")
    d2 = "PT45S"
    print(f"Parsing {d2} -> {parse_iso_duration(d2)}")
    
    # Test actual fetch if possible (needs a session or similar, but client.init_backend handles it)
    # We'll mock or just import the video module and see what it calls.
    # Actually, simpler to just inspect the code of video.py first.
    pass

if __name__ == "__main__":
    debug_duration()
