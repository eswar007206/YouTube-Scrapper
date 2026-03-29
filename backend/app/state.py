from typing import Dict, Any, Optional
import threading

# Global state for simple progress tracking
# In a production scaled env this would be Redis, but in-memory is fine for this tool
class AppState:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(AppState, cls).__new__(cls)
                    cls._instance.sessions = {}
        return cls._instance
    
    def create_session(self, session_id: str, total: int):
        with self._lock:
            self.sessions[session_id] = {
                "total": total,
                "completed": 0,
                "current_video": None,
                "status": "processing",
                "errors": [],
                "output_path": None
            }
            
    def update_progress(self, session_id: str, completed: Optional[int] = None, current_video: Optional[str] = None, error: Optional[str] = None, status: Optional[str] = None, output_path: Optional[str] = None):
        with self._lock:
            if session_id not in self.sessions:
                return
            
            # Don't update if already cancelled or failed unless we are forced (e.g. finalizing)
            if self.sessions[session_id]["status"] in ["cancelled", "failed"] and status is None:
                return

            if completed is not None:
                self.sessions[session_id]["completed"] = completed
            if current_video is not None:
                self.sessions[session_id]["current_video"] = current_video
            if error is not None:
                self.sessions[session_id]["errors"].append(error)
            if status is not None:
                self.sessions[session_id]["status"] = status
            if output_path is not None:
                self.sessions[session_id]["output_path"] = output_path
    
    def cancel_session(self, session_id: str):
        with self._lock:
            if session_id in self.sessions:
                self.sessions[session_id]["status"] = "cancelled"

    def is_cancelled(self, session_id: str) -> bool:
        with self._lock:
            if session_id not in self.sessions:
                return False
            return self.sessions[session_id]["status"] == "cancelled"
                
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            return self.sessions.get(session_id)
        

    def update_total(self, session_id: str, total: int):
        with self._lock:
            if session_id in self.sessions:
                self.sessions[session_id]["total"] = total


state = AppState()
