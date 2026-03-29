#!/usr/bin/env python3
"""
Test script to verify proxy configuration and connectivity.
Tests if the proxy URL format works correctly with httpx.
"""

import httpx
import sys
from pathlib import Path

def test_proxy_format():
    """Test if the proxy URL format is valid and works with httpx"""
    
    # Read proxy from config file
    proxy_file = Path("config/proxies.txt")
    
    if not proxy_file.exists():
        print(f"❌ Proxy file not found: {proxy_file}")
        return False
    
    with open(proxy_file, 'r') as f:
        lines = f.readlines()
    
    # Get first non-comment, non-empty line
    proxy_url = None
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            proxy_url = line
            break
    
    if not proxy_url:
        print("❌ No proxy URL found in config file")
        return False
    
    print(f"📋 Testing proxy URL format...")
    print(f"   Proxy: {proxy_url[:50]}...{proxy_url[-30:]}")  # Mask middle part
    
    # Test 1: Parse proxy URL
    print("\n🔍 Test 1: Parsing proxy URL...")
    try:
        from urllib.parse import urlparse
        parsed = urlparse(proxy_url)
        print(f"   ✅ Protocol: {parsed.scheme}")
        print(f"   ✅ Host: {parsed.hostname}")
        print(f"   ✅ Port: {parsed.port}")
        print(f"   ✅ Username: {parsed.username[:20]}..." if parsed.username else "   ⚠️ No username")
        print(f"   ✅ Password: {'*' * 10}" if parsed.password else "   ⚠️ No password")
    except Exception as e:
        print(f"   ❌ Failed to parse: {e}")
        return False
    
    # Test 2: Create httpx client with proxy
    print("\n🔍 Test 2: Creating httpx client with proxy...")
    try:
        client = httpx.Client(proxy=proxy_url, timeout=10)
        print("   ✅ httpx.Client created successfully")
        client.close()
    except Exception as e:
        print(f"   ❌ Failed to create client: {e}")
        return False
    
    # Test 3: Make actual request through proxy
    print("\n🔍 Test 3: Making test request through proxy...")
    print("   Target: https://httpbin.org/ip")
    
    try:
        with httpx.Client(proxy=proxy_url, timeout=30) as client:
            response = client.get("https://httpbin.org/ip")
            
            if response.status_code == 200:
                print(f"   ✅ Request successful (status: {response.status_code})")
                print(f"   📡 Response: {response.text[:100]}")
                return True
            else:
                print(f"   ⚠️ Request returned status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
                
    except httpx.ProxyError as e:
        print(f"   ❌ Proxy error: {e}")
        print(f"   💡 This could mean:")
        print(f"      - Proxy credentials are incorrect")
        print(f"      - Proxy URL format is invalid")
        print(f"      - Proxy server is unreachable")
        return False
    except httpx.TimeoutException as e:
        print(f"   ❌ Timeout error: {e}")
        print(f"   💡 Proxy server might be slow or unreachable")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

def test_direct_connection():
    """Test direct connection without proxy for comparison"""
    print("\n🔍 Test 4: Testing direct connection (no proxy)...")
    print("   Target: https://httpbin.org/ip")
    
    try:
        response = httpx.get("https://httpbin.org/ip", timeout=10)
        if response.status_code == 200:
            print(f"   ✅ Direct connection successful")
            print(f"   📡 Response: {response.text[:100]}")
            return True
        else:
            print(f"   ⚠️ Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 PROXY CONFIGURATION TEST")
    print("=" * 60)
    
    # Test direct connection first
    direct_ok = test_direct_connection()
    
    # Test proxy
    proxy_ok = test_proxy_format()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    print(f"Direct Connection: {'✅ PASS' if direct_ok else '❌ FAIL'}")
    print(f"Proxy Connection:  {'✅ PASS' if proxy_ok else '❌ FAIL'}")
    
    if proxy_ok:
        print("\n✅ Proxy is configured correctly and working!")
    else:
        print("\n❌ Proxy configuration has issues. Check the errors above.")
        sys.exit(1)
