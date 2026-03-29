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
        self.proxy_file = os.getenv("PROXY_FILE", "config/proxies.txt")
        self.request_delay = float(os.getenv("REQUEST_DELAY", "1.0"))
        self.rotation_enabled = os.getenv("PROXY_ROTATION", "true").lower() == "true"
        
        # Only proxy caption fetching to save bandwidth
        self.proxy_captions_only = os.getenv("PROXY_CAPTIONS_ONLY", "true").lower() == "true"
        
        self.proxies: List[str] = []
        self.proxy_cycle = None
        self.current_proxy: Optional[str] = None
        
        if self.enabled:
            self._load_proxies()
    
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
            if self.rotation_enabled:
                self.proxy_cycle = itertools.cycle(self.proxies)
                self.current_proxy = next(self.proxy_cycle)
            else:
                self.current_proxy = self.proxies[0]
            
            logger.info(f"Loaded {len(self.proxies)} proxies. Rotation: {self.rotation_enabled}")
            
        except Exception as e:
            logger.error(f"Error loading proxies: {e}")
            self.enabled = False
    
    def get_next_proxy(self) -> Optional[str]:
        """Get next proxy in rotation"""
        if not self.enabled or not self.proxies:
            return None
        
        if self.rotation_enabled and self.proxy_cycle:
            self.current_proxy = next(self.proxy_cycle)
        
        return self.current_proxy
    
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
