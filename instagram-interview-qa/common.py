"""Shared helpers."""
import json
from config import *

def ts(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60:02d}:{sec % 60:02d}"

def load_turns(code):
    """Speaker turns [{start,end,speaker,text}] if diarized, else None."""
    p = TRANSCRIPTS / f"{code}.speakers.json"
    return json.loads(p.read_text())["turns"] if p.exists() else None

def labeled_text(code, plain: str) -> str:
    """Transcript text with 'SPEAKER_n:' labels when available, else plain text."""
    turns = load_turns(code)
    if not turns:
        return plain
    return "\n".join(f"{t['speaker']}: {t['text']}" for t in turns)
