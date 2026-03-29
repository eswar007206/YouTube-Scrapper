from fastapi import APIRouter, HTTPException
from app.state import state

router = APIRouter()

@router.get("/progress/{session_id}")
def get_progress(session_id: str):
    session = state.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    return {
        "session_id": session_id,
        "total": session["total"],
        "completed": session["completed"],
        "current_video": session["current_video"],
        "status": session["status"],
        "errors": session["errors"],
        "output_path": session["output_path"]
    }

@router.post("/stop/{session_id}")
def stop_scraping(session_id: str):
    session = state.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    state.cancel_session(session_id)
    return {"message": "Stop signal sent"}
