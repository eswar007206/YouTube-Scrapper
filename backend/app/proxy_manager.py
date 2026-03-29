import os
import logging
from typing import Optional, List
from pathlib import Path
import itertools

logger = logging.getLogger(__name__)


class ProxyManager:
    """
    Manages proxy rotation and configuration for YouTube data fetching.
    Optimized for bandwidth efficiency with 5GB proxy limit.
    """
    
    def __init__(self):
        self.enabled = os.getenv("PROXY_ENABLED", "false").lower() == "true"
        self.proxy_file = os.getenv("PROXY_FILE", "/proxies.txt")
        self.request_delay = float(os.getenv("REQUEST_DELAY", "1.0"))
        # DataImpulse rotates IPs internally — do NOT rotate in code NOT
        self.rotation_enabled = False

        
        # Only proxy caption fetching to save bandwidth
        self.proxy_captions_only = os.getenv("PROXY_CAPTIONS_ONLY", "true").lower() == "true"
        
        self.proxies: List[str] = []
        self.proxy_cycle = None
        self.current_proxy: Optional[str] = None
        
        logger.info(f"ProxyManager initialized - PROXY_ENABLED={self.enabled}")
        logger.info(f"Proxy settings - file={self.proxy_file}, delay={self.request_delay}s, rotation={self.rotation_enabled}, captions_only={self.proxy_captions_only}")
        
        if self.enabled:
            self._load_proxies()
        else:
            logger.warning("⚠️ PROXY IS DISABLED - Set PROXY_ENABLED=true in .env to enable")
    
    def _load_proxies(self):
        """Load proxies from file"""
        proxy_path = Path(self.proxy_file)
        
        if not proxy_path.exists():
            logger.warning(f"Proxy file not found: {self.proxy_file}. Proxy support disabled.")
            self.enabled = False
            return
        
        try:
            with open(proxy_path, 'r') as f:
                lines = f.readlines()
            
            # Parse proxies (skip comments and empty lines)
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    self.proxies.append(line)
            
            if not self.proxies:
                logger.warning("No valid proxies found in file. Proxy support disabled.")
                self.enabled = False
                return
            
            # Initialize rotation
            # DataImpulse gateway: always use the same proxy string
            self.current_proxy = self.proxies[0]
            self.proxy_cycle = None

            logger.info("🧠 Using DataImpulse gateway mode (no internal rotation)")

            
        except Exception as e:
            logger.error(f"Error loading proxies: {e}")
            self.enabled = False
    
    def get_next_proxy(self) -> Optional[str]:
        """Get next proxy in rotation"""
        if not self.enabled or not self.proxies:
            logger.debug("Proxy not enabled or no proxies available")
            return None
        
        # Always return the same gateway
        # DataImpulse rotates IPs automatically

        
        # Mask password in logs for security
        masked = self._mask_proxy_password(self.current_proxy)
        logger.info(f"🌍 Using DataImpulse gateway: {masked}")
        
        return self.current_proxy
    
    def _mask_proxy_password(self, proxy_url: str) -> str:
        """Mask password in proxy URL for logging"""
        import re
        # Match pattern: protocol://username:password@host:port
        pattern = r'(https?://[^:]+:)([^@]+)(@.+)'
        return re.sub(pattern, r'\1****\3', proxy_url)
    
    def get_httpx_proxies(self) -> Optional[dict]:
        """
        Get proxy configuration for httpx client.
        Returns dict format: {"http://": "proxy_url", "https://": "proxy_url"}
        """
        proxy = self.get_next_proxy()
        if not proxy:
            return None
        
        # Support both http and https
        return {
            "http://": proxy,
            "https://": proxy
        }
    
    def get_ytdlp_proxy(self) -> Optional[str]:
        """
        Get proxy configuration for yt-dlp.
        Returns single proxy URL string.
        """
        return self.get_next_proxy()
    
    def get_delay(self) -> float:
        """Get configured delay between requests"""
        return self.request_delay
    
    def should_proxy_captions(self) -> bool:
        """Check if captions should use proxy"""
        return self.enabled
    
    def should_proxy_metadata(self) -> bool:
        """Check if metadata fetching should use proxy"""
        return self.enabled and not self.proxy_captions_only


# Global instance
_proxy_manager = None


def get_proxy_manager() -> ProxyManager:
    """Get global proxy manager instance"""
    global _proxy_manager
    if _proxy_manager is None:
        _proxy_manager = ProxyManager()
    return _proxy_manager
