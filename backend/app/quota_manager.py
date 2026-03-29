from app.config import DAILY_QUOTA_PER_KEY, SAFE_USAGE_RATIO
from app.youtube.backend import QuotaExhaustedException
import threading
from datetime import date


class QuotaManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(QuotaManager, cls).__new__(cls)
                    cls._instance.keys = []
                    cls._instance.usage = {}
                    cls._instance.last_reset = date.today()
        return cls._instance


    def initialize(self, keys):
        with self._lock:
            # Append new keys instead of replacing, to support multi-source steps
            # Filter duplicates
            new_keys = [k for k in keys if k not in self.keys]
            self.keys.extend(new_keys)
            
            for key in new_keys:
                if key not in self.usage:
                    self.usage[key] = 0

    def get_key(self, cost: int):
        with self._lock:
            self._reset_if_new_day()
            safe_limit = DAILY_QUOTA_PER_KEY * SAFE_USAGE_RATIO
            
            for key in self.keys:
                current_usage = self.usage.get(key, 0)
                if current_usage + cost < safe_limit:
                    self.usage[key] += cost
                    # Log which key is being used for this request
                    key_preview = f"{key[:8]}...{key[-4:]}"
                    print(f"📡 [Quota] Using key {key_preview} | Cost: {cost} | Usage: {self.usage[key]}/{int(safe_limit)}")
                    return key
            
            raise QuotaExhaustedException("All API keys exhausted or approaching safe limit")
    
    def _reset_if_new_day(self):
        today = date.today()
        if today != self.last_reset:
            for key in self.usage:
                self.usage[key] = 0
            self.last_reset = today
   
quota_manager = QuotaManager()
