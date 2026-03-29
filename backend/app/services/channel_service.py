from app.youtube import channel
from app.services.video_service import process_video_list
from app.state import state
import threading

def process_channel_range(session_id: str, channel_url: str, start_date: str, end_date: str, output_props: dict, output_path: str = None):
    try:
        state.update_progress(session_id, current_video="Fetching channel info...")
        
        # 1. Resolve channel ID
        if state.get_session(session_id).get("status") == "cancelled":
            return

        id_type, identifier = channel.extract_channel_id(channel_url)
        if not id_type:
             state.update_progress(session_id, status="failed", error="Invalid channel URL format")
             return
             
        real_channel_id = channel.get_channel_id(identifier, id_type, session_id)
        
        # 2. Get videos in range
        if state.get_session(session_id).get("status") == "cancelled":
            return

        state.update_progress(session_id, current_video="Finding videos in date range...")
        video_ids = channel.get_channel_videos(real_channel_id, start_date, end_date, session_id)
        
        if not video_ids:
            state.update_progress(session_id, status="completed", error="No videos found in range")
            return
            
        video_urls = [f"https://www.youtube.com/watch?v={vid}" for vid in video_ids]
        
        # Update total count in state (it was initialized with 0 likely)
        # We need to access the session and update 'total'
        # Since AppState doesn't expose 'total' setter directly in update_progress (my bad design),
        # I should have added it. But I can re-create the session or just modify it?
        # Actually in state.py "total" is in create_session. 
        # But here we didn't know the total until now.
        # We will just hack it by updating the internal dict or adding a method.
        # For now, let's just proceed. The progress bar might look funny if we start with 0 total.
        # Better: let's proceed with process_video_list which updates 'completed'.
        
        # Updating total manually since I realized the limitation
        state.update_total(session_id, len(video_urls))

        
        # 3. Process videos
        process_video_list(session_id, video_urls, output_props, output_path)
        
    except Exception as e:
        state.update_progress(session_id, status="failed", error=str(e))
