from app.youtube import channel, video
from app.output import markdown, file_utils
from app.state import state
from pathlib import Path
from datetime import datetime, timedelta
import logging


def process_popularity_check(session_id: str, channel_urls: list, output_props: dict, output_path: str = None, days_filter: int = None, top_n: int = None, bottom_n: int = None):
    # Import duration parser (lazy import to avoid circular dependency issues if any, though likely fine at top)
    from app.services.video_service import parse_iso_duration
    """
    Process popularity check for multiple channels.
    Fetches all videos from uploads playlist, sorts by views, and returns top N and bottom N.
    """
    # Setup base output directory
    if output_path:
        base_output_dir = Path(output_path)
    else:
        base_output_dir = Path("../output")
    base_output_dir.mkdir(exist_ok=True, parents=True)
    
    # Defaults
    # Defaults
    top_n = top_n or 30
    bottom_n = bottom_n or 30
    top_n = min(top_n, 30)
    bottom_n = min(bottom_n, 30)
    

    all_videos_data = []
    
    try:
        state.update_progress(session_id, current_video="チャンネルから動画を取得中...")
        
        # Process each channel
        for idx, channel_url in enumerate(channel_urls):
            try:
                state.update_progress(
                    session_id, 
                    completed=idx,
                    current_video=f"チャンネル {idx+1}/{len(channel_urls)} を処理中..."
                )
                
                # Check for cancellation
                if state.get_session(session_id).get("status") == "cancelled":
                    print(f"Session {session_id} cancelled during channel crawl.")
                    return

                
                # Extract channel ID
                id_type, identifier = channel.extract_channel_id(channel_url)
                if not id_type:
                    state.update_progress(session_id, error=f"無効なチャンネルURL: {channel_url}")
                    continue
                
                real_channel_id = channel.get_channel_id(identifier, id_type, session_id)
                
                # Get channel stats including uploads playlist ID
                chan_stats = channel.get_channel_stats(real_channel_id, session_id)
                if not chan_stats:
                    state.update_progress(session_id, error=f"チャンネル情報が見つかりません: {channel_url}")
                    continue
                    
                uploads_id = chan_stats.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
                if not uploads_id:
                    state.update_progress(session_id, error=f"アップロードプレイリストが見つかりません: {channel_url}")
                    continue

                # Get all video IDs from uploads playlist
                video_ids = channel.get_playlist_items(uploads_id, session_id)
                
                if not video_ids:
                    state.update_progress(session_id, error=f"チャンネル {channel_url} に動画が見つかりませんでした")
                    continue
                
                state.update_progress(session_id, current_video=f"動画詳細を取得中 ({len(video_ids)}件)...")
                
                # Get details for all videos in batches
                video_details_list = video.get_videos_details(video_ids, session_id)
                
                # Get subscriber count for spread rate calculation
                sub_count = int(chan_stats["statistics"]["subscriberCount"]) if "statistics" in chan_stats else 0
                
                for details in video_details_list:
                    try:
                        snippet = details["snippet"]
                        stats = details.get("statistics", {})
                        
                        metadata = {
                            "title": snippet["title"],
                            "video_url": f"https://www.youtube.com/watch?v={details['id']}",
                            "channel_name": snippet["channelTitle"],
                            "subscriber_count": sub_count,
                            "views": int(stats.get("viewCount", 0)),
                            "likes": int(stats.get("likeCount", 0)),
                            "comment_count": int(stats.get("commentCount", 0)),
                            "likes": int(stats.get("likeCount", 0)),
                            "comment_count": int(stats.get("commentCount", 0)),
                            "published_at": snippet["publishedAt"],
                            "duration": parse_iso_duration(details.get("contentDetails", {}).get("duration", "PT0S"))
                        }
                        
                        # Calculate spread rate
                        if sub_count > 0:
                            metadata["spread_rate"] = metadata["views"] / sub_count
                        else:
                            metadata["spread_rate"] = 0
                        
                        all_videos_data.append(metadata)
                        
                    except Exception as e:
                        logging.error(f"Error processing video details: {e}")
                        continue
                
                # Update progress after channel is done
                state.update_progress(session_id, completed=idx+1)
                
            except Exception as e:
                state.update_progress(session_id, error=f"チャンネル {channel_url} の処理エラー: {str(e)}")
                continue
        
        if not all_videos_data:
            state.update_progress(session_id, status="completed", error="動画が見つかりませんでした")
            return
        
        # Filter by date if requested
        if days_filter:
            from datetime import timezone
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_filter)
            filtered_data = []
            for v in all_videos_data:
                # published_at is usually ISO format string, sometimes with Z
                pub_str = v.get("published_at", "")
                if pub_str:
                    try:
                        # Simple cleanup for Z
                        if pub_str.endswith('Z'):
                            pub_str = pub_str[:-1] + '+00:00'
                        pub_dt = datetime.fromisoformat(pub_str)
                        # Ensure timezone awareness
                        if pub_dt.tzinfo is None:
                            pub_dt = pub_dt.replace(tzinfo=timezone.utc)
                            
                        if pub_dt >= cutoff_date:
                            filtered_data.append(v)
                    except ValueError:
                        # Fallback or strict? If parse fails, maybe include or exclude.
                        # Safe to exclude if we can't determine date
                        continue
            all_videos_data = filtered_data

        if not all_videos_data:
            state.update_progress(session_id, status="completed", error="条件に一致する動画が見つかりませんでした")
            return

        # Sort by views
        all_videos_data.sort(key=lambda x: x["views"], reverse=True)
        
        # Get top N and bottom N
        top_videos = all_videos_data[:top_n]
        # Get bottom N of popular videos (least views)
        bottom_videos = all_videos_data[-bottom_n:] if all_videos_data else []
        
        # Create popularity directory
        popularity_dir = base_output_dir / "popularity_analysis"
        popularity_dir.mkdir(exist_ok=True)
        
        # Generate timestamp for filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Generate combined summary CSV if requested
        if "csv" in output_props.get("formats", []):
            state.update_progress(session_id, current_video="CSVファイルを生成中...")
            
            from app.output import csv_writer
            
            # Combine top and bottom videos with ranking info
            combined_videos = []
            for idx, v in enumerate(top_videos, 1):
                video_with_rank = v.copy()
                video_with_rank["rank"] = f"Top {idx}"
                combined_videos.append(video_with_rank)
            
            if bottom_videos:
                for idx, v in enumerate(bottom_videos, 1):
                    video_with_rank = v.copy()
                    video_with_rank["rank"] = f"Bottom {idx}"
                    combined_videos.append(video_with_rank)
            
            # Single summary CSV with all top and bottom videos (no captions/comments - those are in the detailed files)
            summary_csv_path = popularity_dir / f"popularity_summary_{timestamp}.csv"
            csv_writer.generate_csv(combined_videos, str(summary_csv_path), include_captions=False, include_comments=False)
                
        # --- Trigger Full Scrape for identified videos (with captions and comments) ---
        from app.services.video_service import process_video_list
        
        # Prepare list for detailed scrape
        videos_to_scrape = [v["video_url"] for v in top_videos]
        if bottom_videos:
            videos_to_scrape.extend([v["video_url"] for v in bottom_videos])
            
        # Deduplicate just in case
        videos_to_scrape = list(set(videos_to_scrape))
        
        if videos_to_scrape:
            # Files will be saved directly in popularity_analysis folder (no nested folders)
            
            # Scrape details
            state.update_progress(session_id, current_video=f"Running detailed scrape for {len(videos_to_scrape)} videos...")
            
            # Re-use output formats and enable captions and comments
            detail_output_props = output_props.copy()
            detail_output_props["include_captions"] = True
            detail_output_props["include_comments"] = True
            
            result = process_video_list(session_id, videos_to_scrape, detail_output_props, output_path=str(popularity_dir))
            # process_video_list updates progress internally, so we align with that.
        
        state.update_progress(
            session_id, 
            status="completed", 
            completed=len(channel_urls),
            output_path=str(popularity_dir.absolute())
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        state.update_progress(session_id, status="failed", error=str(e))


