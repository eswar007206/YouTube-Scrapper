import pandas as pd
import csv
from typing import List, Dict

MAX_CAPTION_LENGTH = 5000  # adjust if needed
MAX_COMMENTS_LENGTH = 3000  # limit for comments in CSV


def generate_csv(videos_data: List[Dict], output_path: str, include_captions: bool = True, include_comments: bool = True):
    """
    Generate CSV summary for a list of videos.
    CSV-safe, Excel-safe, caption-safe.
    """
    rows = []

    for video in videos_data:
        spread_rate = video.get("spread_rate", 0)

        # Parse upload date first
        upload_date = video.get("published_at", "")
        if upload_date and len(upload_date) >= 10:
            # Format: YYYY-MM-DDTHH:MM:SSZ -> YYYY年MM月DD日 (Japanese format, Excel won't auto-format)
            year = upload_date[0:4]
            month = upload_date[5:7]
            day = upload_date[8:10]
            upload_date = f"{year}年{month}月{day}日"
        
        row = {
            "動画タイトル": video.get("title", ""),
            "動画URL": video.get("video_url", ""),
            "公開日": upload_date,  # Add release date early in the row
            "チャンネル名": video.get("channel_name", ""),
            "登録者数": int(video.get("subscriber_count", 0) or 0),
            "視聴回数": int(video.get("views", 0) or 0),
            "高評価数": int(video.get("likes", 0) or 0),
            "コメント数": int(video.get("comment_count", 0) or 0),
            "動画時間": video.get("duration", ""),
            "拡散率": round(float(spread_rate or 0), 2),
        }
        
        # Add rank if present (for popularity analysis)
        if "rank" in video:
            row["ランク"] = video.get("rank", "")

        if include_captions:
            captions = video.get("captions") or ""
            captions = (
                captions
                .replace("\x00", "")   # remove null bytes
                .replace("\n", " ")
                .replace("\r", " ")
            )
            captions = captions[:MAX_CAPTION_LENGTH]
            row["字幕"] = captions
        
        if include_comments:
            top_comments = video.get("top_comments") or []
            # Format comments as: "comment text (author, likes数)" separated by " | "
            comments_parts = []
            for comment in top_comments:
                text = (comment.get("text") or "").replace("\n", " ").replace("\r", " ")
                author = comment.get("author", "不明")
                likes = comment.get("likes", 0)
                comments_parts.append(f"{text} ({author}, {likes}いいね)")
            comments_str = " | ".join(comments_parts)
            comments_str = comments_str[:MAX_COMMENTS_LENGTH]
            row["視聴者コメント"] = comments_str

        rows.append(row)

    # Explicit column order (important) - 公開日 now after URL for visibility
    columns = [
        "動画タイトル",
        "動画URL",
        "公開日",
        "チャンネル名",
        "登録者数",
        "視聴回数",
        "高評価数",
        "コメント数",
        "動画時間",
        "拡散率",
    ]
    
    # Add rank column at the beginning if present in data (for popularity analysis)
    if rows and "ランク" in rows[0]:
        columns.insert(0, "ランク")
    
    if include_captions:
        columns.append("字幕")
    
    if include_comments:
        columns.append("視聴者コメント")

    df = pd.DataFrame(rows, columns=columns)

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",      # Excel UTF-8 fix (BOM)
    )

