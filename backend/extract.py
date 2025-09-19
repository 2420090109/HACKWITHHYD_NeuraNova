from pathlib import Path
import os

def extract_text_from_txt_bytes(bts):
    try:
        txt = bts.decode('utf-8', errors='ignore')
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        return [{ "line": i+1, "text": line } for i, line in enumerate(lines)]
    except Exception:
        return []

def extract(path):
    # Try extension-based extraction for local files (used when demo running locally)
    p = Path(path)
    if p.exists():
        if p.suffix.lower() == '.txt':
            return extract_text_from_txt_bytes(p.read_bytes())
    return []
