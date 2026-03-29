from unidecode import unidecode
import re
from pathlib import Path

def sanitize_filename(text: str) -> str:
    text = unidecode(text)
    text = re.sub(r'[<>:"|?*\x00-\x1f]', '', text)
    text = re.sub(r'\s+', '-', text)
    text = text.strip('.-')
    return text[:100]

def get_unique_path(base_dir: Path, filename: str) -> Path:
    # filename should include extension
    path = base_dir / filename
    if not path.exists():
        return path
        
    stem = path.stem
    suffix = path.suffix
    counter = 1
    
    while True:
        new_path = base_dir / f"{stem}-{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1
