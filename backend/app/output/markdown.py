def generate_markdown(metadata: dict, output_path: str):
    """
    Generate markdown file for video metadata in the new format.
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        # 1. Video Title
        f.write(f"# {metadata['title']}\n\n")
        
        # 2. Video URL
        f.write(f"**動画URL:** {metadata['video_url']}\n\n")
        
        # 3. Publication Date
        upload_date = metadata.get('published_at', '')
        if upload_date:
            # Format: YYYY-MM-DDTHH:MM:SSZ -> YYYY-MM-DD
            upload_date = upload_date[:10]
        f.write(f"**公開日:** {upload_date}\n\n")
        
        # 4. Channel Name
        f.write(f"**チャンネル名:** {metadata['channel_name']}\n\n")
        
        # 5. Subscriber Count
        f.write(f"**登録者数:** {metadata.get('subscriber_count', 0):,}\n\n")

        # 6. View Count
        f.write(f"**視聴回数:** {metadata.get('views', 0):,}\n\n")

        # 7. Like Count
        f.write(f"**高評価数:** {metadata.get('likes', 0):,}\n\n")

        # 8. Comment Count
        f.write(f"**コメント数:** {metadata.get('comment_count', 0):,}\n\n")
        
        # 9. Duration
        f.write(f"**動画時間:** {metadata.get('duration', '00:00:00')}\n\n")

        # 10. Diffusion Rate
        spread_rate = metadata.get('spread_rate', 0)
        f.write(f"**拡散率:** {spread_rate:.2f}\n\n")
        
        f.write("---\n\n")
        
        # Transcript Section
        f.write("## 字幕\n\n")
        captions = metadata.get('captions')
        if captions:
            f.write(f"{captions}\n\n")
        else:
            f.write("字幕はありません\n\n")
        
        f.write("---\n\n")
        
        # Viewer Comments Section
        f.write("## 視聴者コメント\n\n")
        comments = metadata.get('top_comments', [])
        
        if not comments:
            f.write("コメントがないか、コメントが無効になっています。\n")
        else:
            for comment in comments:
                # Comment text
                text = comment.get('text', '').replace('\n', ' ')
                f.write(f"{text}\n\n")
                
                # Author name
                author = comment.get('author', '不明')
                f.write(f"**投稿者:** {author}\n\n")
                
                # Like count
                likes = comment.get('likes', 0)
                f.write(f"**高評価数:** {likes:,}\n\n")
                
                f.write("---\n\n")
