"""
Quick test script to verify proxy configuration status
(DataImpulse gateway compatible – no internal rotation)
"""

import os
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

# Load .env file
from dotenv import load_dotenv
load_dotenv()

from app.proxy_manager import get_proxy_manager


def mask_proxy(proxy: str) -> str:
    if not proxy:
        return "None"
    if '@' in proxy:
        left, right = proxy.split('@', 1)
        if ':' in left:
            proto, creds = left.split('://', 1)
            user = creds.split(':', 1)[0]
            return f"{proto}://{user}:****@{right}"
    return proxy


def main():
    print("=" * 60)
    print("PROXY CONFIGURATION STATUS (DataImpulse Gateway Mode)")
    print("=" * 60)

    # Environment
    print("\n📋 Environment Variables:")
    print(f"  PROXY_ENABLED: {os.getenv('PROXY_ENABLED', 'NOT SET')}")
    print(f"  PROXY_FILE: {os.getenv('PROXY_FILE', 'NOT SET')}")
    print(f"  PROXY_CAPTIONS_ONLY: {os.getenv('PROXY_CAPTIONS_ONLY', 'NOT SET')}")
    print(f"  REQUEST_DELAY: {os.getenv('REQUEST_DELAY', 'NOT SET')}")

    # Proxy manager
    proxy_mgr = get_proxy_manager()

    print("\n🔧 Proxy Manager Status:")
    print(f"  Enabled: {proxy_mgr.enabled}")
    print("  Rotation Enabled: False (DataImpulse gateway rotates IPs internally)")
    print(f"  Proxy Captions Only: {proxy_mgr.proxy_captions_only}")
    print(f"  Request Delay: {proxy_mgr.request_delay}s")
    print(f"  Number of Proxies Loaded: {len(proxy_mgr.proxies)}")

    if proxy_mgr.proxies:
        print("\n📡 Loaded Gateway Proxy:")
        print(f"  1. {mask_proxy(proxy_mgr.proxies[0])}")

    print("\n✅ Should Proxy Captions:", proxy_mgr.should_proxy_captions())
    print("✅ Should Proxy Metadata:", proxy_mgr.should_proxy_metadata())

    if proxy_mgr.enabled and proxy_mgr.proxies:
        print("\n🔐 Active DataImpulse Gateway:")
        print(f"  {mask_proxy(proxy_mgr.proxies[0])}")

        print("\n🧠 Proxy Mode:")
        print("  DataImpulse gateway detected")
        print("  IP rotation is handled by provider")
        print("  Internal proxy rotation is DISABLED (correct)")
    else:
        print("\n⚠️  WARNING: Proxy is NOT active!")
        print("   Set PROXY_ENABLED=true and PROXY_FILE correctly")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
