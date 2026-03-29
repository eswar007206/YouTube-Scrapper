
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.youtube.captions import get_captions
import yt_dlp


def debug_captions(url):
    print(f"--- Debugging {url} ---")
    
    print("Calling get_captions...")
    result = get_captions(url)
    if result:
        print(f"Result length: {len(result)}")
        print(f"Preview: {result[:100]}...")
    else:
        print("Result: None")
    print("\n")

if __name__ == "__main__":
    # Regular video
    # debug_captions("https://youtu.be/XTe1sPqoNSo")
    
    # Short
    debug_captions("https://youtu.be/2pniUb19_hY")
