"""
Test script to verify proxy is being used for caption fetching
"""
import sys
import logging
from pathlib import Path

# Setup logging to see all messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Import caption fetcher
from app.youtube.captions import get_captions

def test_caption_fetch():
    print("=" * 70)
    print("TESTING CAPTION FETCHING WITH PROXY")
    print("=" * 70)
    
    # Test with a known video that has captions
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # "Me at the zoo" - first YouTube video
    
    print(f"\n🎬 Testing with video: {test_url}")
    print("\n📋 Watch the logs below to verify proxy usage:\n")
    
    result = get_captions(test_url)
    
    print("\n" + "=" * 70)
    if result:
        print("✅ SUCCESS: Captions fetched successfully!")
        print(f"📝 Caption preview (first 200 chars): {result[:200]}...")
    else:
        print("❌ FAILED: Could not fetch captions")
    print("=" * 70)
    
    return result is not None

if __name__ == "__main__":
    success = test_caption_fetch()
    sys.exit(0 if success else 1)
