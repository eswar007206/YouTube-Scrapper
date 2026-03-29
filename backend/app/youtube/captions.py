from typing import Optional, Dict, Any
import re
import yt_dlp
import httpx
import json

def extract_video_id(url: str) -> str:
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    return url.rsplit("/", 1)[-1]


def get_captions(video_id_or_url: str) -> Optional[str]:
    try:
        # Construct URL
        if "youtube.com" not in video_id_or_url and "youtu.be" not in video_id_or_url:
            url = f"https://www.youtube.com/watch?v={video_id_or_url}"
        else:
            url = video_id_or_url

        ydl_opts = {
            'skip_download': True,
            'dload_header': True, # To get headers if needed? No
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False, # Must be False to get subtitles info
            # 'writesubtitles': True, # These flags control DOWNLOADING, but we just want info map
            # 'writeautomaticsub': True,
            # But according to docs, we need to request them to see them in info sometimes?
            # Actually extract_info should return available subtitles in info dict regardless.
            # But let's set them just in case logic depends on it.
            'subtitleslangs': ['all'],
            'check_formats': False, # Fix for Shorts where formats might not be found in finding metadata
            'ignoreerrors': True, # Ensure we don't crash on format errors if check_formats doesn't cover it
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if not info:
                return None
            
            # 1. Manual subtitles (prioritized)
            manual_subs = info.get('subtitles', {})
            # 2. Automatic captions
            auto_subs = info.get('automatic_captions', {})
            
            print(f"DEBUG: Manual subs keys: {list(manual_subs.keys())}")
            print(f"DEBUG: Auto subs keys: {list(auto_subs.keys())}")

            # Preferred languages order
            langs = ['ja', 'en']
            
            # Search manual first
            for lang in langs:
                if manual_subs and lang in manual_subs:
                    print(f"DEBUG: Found manual {lang}")
                    content = fetch_and_parse(manual_subs[lang], ydl)
                    if content: return content
                # Try partial match (e.g. ja-JP for ja)
                if manual_subs:
                    for l in manual_subs:
                        if l.startswith(lang):
                            print(f"DEBUG: Found manual partial {l} for {lang}")
                            content = fetch_and_parse(manual_subs[l], ydl)
                            if content: return content

            # Search auto second
            for lang in langs:
                if auto_subs and lang in auto_subs:
                     print(f"DEBUG: Found auto {lang}")
                     content = fetch_and_parse(auto_subs[lang], ydl)
                     if content: return content
                if auto_subs:
                    for l in auto_subs:
                        if l.startswith(lang):
                            print(f"DEBUG: Found auto partial {l} for {lang}")
                            content = fetch_and_parse(auto_subs[l], ydl)
                            if content: return content

            # Fallback: ANY manual
            if manual_subs:
                first_lang = next(iter(manual_subs))
                print(f"DEBUG: Fallback to manual {first_lang}")
                return fetch_and_parse(manual_subs[first_lang], ydl)
            
            # Fallback: ANY auto
            if auto_subs:
                first_lang = next(iter(auto_subs))
                print(f"DEBUG: Fallback to auto {first_lang}")
                return fetch_and_parse(auto_subs[first_lang], ydl)

        return None

    except Exception as e:
        print(f"Caption fetch (dlp) failed for {video_id_or_url}: {e}")
        return None


def fetch_and_parse(formats: list, ydl) -> Optional[str]:
    # formats is a list of dicts: {'url': '...', 'ext': '...'}
    # Helper to find best format
    
    # Priority: json3 > vtt > ttml > srv1
    fmt_map = {f['ext']: f for f in formats}
    
    target = None
    if 'json3' in fmt_map:
        target = fmt_map['json3']
    elif 'vtt' in fmt_map:
        target = fmt_map['vtt']
    elif 'ttml' in fmt_map:
        target = fmt_map['ttml']
    elif 'srv1' in fmt_map:
        target = fmt_map['srv1']
    else:
        # take anything
        if formats: target = formats[0]
        
    if not target:
        print("DEBUG: No suitable format found in", [f['ext'] for f in formats])
        return None
        
    url = target['url']
    ext = target['ext']
    
    try:
        # Use ydl to fetch
        raw_bytes = ydl.urlopen(url).read()
        content = raw_bytes.decode('utf-8', errors='ignore')
        
        if ext == 'json3':
            return parse_json3(content)
        elif ext == 'vtt':
            return parse_vtt(content)
        elif ext == 'ttml' or ext == 'srv1':
            return strip_tags(content)
        else:
             return strip_tags(content)
             
    except Exception as e:
        print(f"Error fetching/parsing caption url: {e}")
        return None

def parse_json3(raw: str) -> str:
    try:
        data = json.loads(raw)
        events = data.get('events', [])
        parts = []
        for event in events:
            segs = event.get('segs', [])
            for seg in segs:
                utf8 = seg.get('utf8')
                if utf8 and utf8 != '\n':
                    parts.append(utf8)
        
        full = "".join(parts)
        # normalize whitespace
        full = re.sub(r"\s+", " ", full)
        return full.strip()
    except:
        return ""

def parse_vtt(raw: str) -> str:
    lines = raw.splitlines()
    text_lines = []
    for line in lines:
        if "-->" in line: continue
        if not line.strip(): continue
        if line.strip().upper() == "WEBVTT": continue
        # timestamp line check might need more regex if '-->' is not consistent?
        # Standard VTT has '00:00:00.000 --> ...'
        
        # Remove tags like <c.color...>
        clean = re.sub(r"<[^>]+>", "", line)
        text_lines.append(clean)
    
    full = " ".join(text_lines)
    full = re.sub(r"\s+", " ", full)
    return full.strip()

def strip_tags(raw: str) -> str:
    return re.sub(r"<[^>]+>", " ", raw).strip()
