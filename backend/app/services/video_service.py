from app.youtube import video, comments, captions, channel
from app.output import markdown, file_utils
from app.state import state
from pathlib import Path
import logging
import re


def process_video_list(session_id: str, video_urls: list, output_props: dict, output_path: str = None):
    # Setup base output directory
    if output_path:
        base_output_dir = Path(output_path)
    else:
        base_output_dir = Path("../output")
    base_output_dir.mkdir(exist_ok=True, parents=True)
    
    successful_count = 0
    channel_name_for_csv = None
    all_videos_data = []
    
    for idx, url in enumerate(video_urls):
        try:
            # Check for cancellation
            if state.get_session(session_id).get("status") == "cancelled":
                print(f"Session {session_id} cancelled.")
                break

            state.update_progress(session_id, current_video=f"Processing {idx+1}/{len(video_urls)}")
            
            # Extract ID
            video_id = video.extract_video_id(url)
            if not video_id:
                state.update_progress(session_id, error=f"Invalid URL: {url}")
                continue
                
            # Get details
            details = video.get_video_details(video_id, session_id)
            if not details:
                state.update_progress(session_id, error=f"Video not found (private/deleted): {url}")
                continue
                
            # Parse stats
            snippet = details["snippet"]
            stats = details.get("statistics", {})
            content = details.get("contentDetails", {})
            channel_id = snippet["channelId"]
            
            # Get channel stats for sub count (needed for spread rate)
            chan_stats = channel.get_channel_stats(channel_id, session_id)
            sub_count = int(chan_stats["statistics"]["subscriberCount"]) if chan_stats else 0
            
            # Build metadata object
            metadata = {
                "title": snippet["title"],
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "channel_name": snippet["channelTitle"],
                "subscriber_count": sub_count,
                "views": int(stats.get("viewCount", 0)),
                "likes": int(stats.get("likeCount", 0)),
                "comment_count": int(stats.get("commentCount", 0)),
                "duration": parse_iso_duration(content.get("duration", "PT0S")), # Raw iso format for now, formatted in MD
                "thumbnail_url": snippet["thumbnails"]["high"]["url"],
                "published_at": snippet["publishedAt"]
            }
            
            # Calculate spread rate
            if sub_count > 0:
                metadata["spread_rate"] = metadata["views"] / sub_count
            else:
                metadata["spread_rate"] = 0
                
            # Get captions
            # Get captions
            try:
                if output_props.get("include_captions", True):
                    metadata["captions"] = captions.get_captions(metadata["video_url"])
                else:
                    metadata["captions"] = None
            except Exception as e:
                print("Caption error:", e)
                metadata["captions"] = None
            
            # Get comments
            # Get comments
            try:
                if output_props.get("include_comments", True):
                    limit = output_props.get("comments_limit", 100)
                    metadata["top_comments"] = comments.get_video_comments(video_id, limit, session_id)
                    # Sort comments by likes in descending order
                    metadata["top_comments"] = sorted(
                        metadata["top_comments"], 
                        key=lambda x: x.get("likes", 0), 
                        reverse=True
                    )
                else:
                    metadata["top_comments"] = []
            except Exception:
                metadata["top_comments"] = []
                
            # Save files directly in output folder (no nested channel folders)
            channel_clean = file_utils.sanitize_filename(metadata["channel_name"])
            
            if not channel_name_for_csv:
                channel_name_for_csv = channel_clean
            
            # Generate MD
            if "md" in output_props.get("formats", []):
                date_str = metadata["published_at"][:10]
                title_clean = file_utils.sanitize_filename(metadata["title"])
                filename = f"{date_str}_{title_clean}.md"
                path = file_utils.get_unique_path(base_output_dir, filename)
                
                markdown.generate_markdown(metadata, str(path))
                state.update_progress(session_id, current_video=f"Saved {filename}")
                
            all_videos_data.append(metadata)
            successful_count += 1
            state.update_progress(session_id, completed=successful_count)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            state.update_progress(session_id, error=f"Error processing {url}: {str(e)}")
            
    # Generate CSV if requested (saved directly in output folder)
    if "csv" in output_props.get("formats", []) and all_videos_data:
        csv_path = base_output_dir / "summary.csv"
        # Import csv writer here to avoid circular dep if any
        from app.output import csv_writer
        include_captions = output_props.get("include_captions", True)
        include_comments = output_props.get("include_comments", True)
        csv_writer.generate_csv(all_videos_data, str(csv_path), include_captions=include_captions, include_comments=include_comments)
            
    # Finalize - output path is now just the base directory
    final_path = str(base_output_dir.absolute())
    state.update_progress(session_id, status="completed", output_path=final_path)

def parse_iso_duration(duration: str) -> str:
    match = re.match(
        r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",
        duration or ""
    )

    if not match:
        return "00:00:00"

    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
