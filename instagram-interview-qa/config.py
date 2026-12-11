from pathlib import Path

import json as _json, os as _os
_local = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "local_settings.json")  # not in git: copy local_settings.example.json
USERNAME = (_json.load(open(_local)).get("username") if _os.path.exists(_local) else None) or _os.environ.get("IG_USERNAME", "your_instagram_username")
ROOT = Path(__file__).parent
DATA = ROOT / "data"
VIDEOS = DATA / "videos"
TRANSCRIPTS = DATA / "transcripts"
QA = DATA / "qa"
POSTS_JSON = DATA / "posts.json"
CLASSIFY_JSON = DATA / "classification.json"

# --- interview detection ---
# Interviews are long. Videos shorter than this are skipped before transcription (saves hours).
MIN_INTERVIEW_SECONDS = 180
# Then a local LLM reads the transcript and confirms "is this a real interview?"

# --- speech to text (faster-whisper, local) ---
WHISPER_MODEL = "medium"     # tiny/base/small/medium/large-v3 (medium+ needed for decent Hindi)
WHISPER_DEVICE = "mps"      # Apple GPU (about 3x faster than cpu in tests); auto-falls back to cpu if it fails
WHISPER_COMPUTE = "float32"  # float32 on mps, int8 on cpu
WHISPER_BEAM = 1             # 1 = fast greedy; 5 = slower, tiny accuracy gain
WHISPER_LANG = None          # None = auto (Hindi/Hinglish/English); or "en" / "hi"

# --- local LLM (Ollama, http://localhost:11434) ---
OLLAMA_URL = "http://localhost:11434"
CLASSIFY_MODEL = "gemma3:4b"      # fast yes/no
EXTRACT_MODEL = "gemma4:latest"   # better quality Q&A; use "gemma3:4b" for speed
CHUNK_CHARS = 6000                # transcript chunk size sent to the LLM

for d in (VIDEOS, TRANSCRIPTS, QA):
    d.mkdir(parents=True, exist_ok=True)

# --- speaker separation (sherpa-onnx, local, no token) ---
DIARIZE = True
NUM_SPEAKERS = -1            # -1 = auto-detect count; or set e.g. 2 / 3 for panel interviews
MODELS = ROOT / "models"
SEG_MODEL_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2"
EMB_MODEL_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/nemo_en_titanet_small.onnx"

# --- English transcript (translated from Hinglish by the local LLM) ---
TRANSCRIPTS_EN = DATA / "transcripts_en"
TRANSCRIPTS_EN.mkdir(parents=True, exist_ok=True)
TRANSLATE_MODEL = EXTRACT_MODEL
CLUSTER_THRESHOLD = 0.9       # higher = fewer speakers; 0.5 over-split into ~40, 0.9 gives 2-3 real
MIN_SPEAKER_SHARE = 0.03      # clusters talking <3% of the time are folded into neighbours

import os
ONLY = os.environ.get("ONLY")   # process just this shortcode (used with --url runs)

def jfiles(d, pat="*.json"):
    """glob that ignores macOS '._*' AppleDouble files (appear on exFAT drives)."""
    return sorted(p for p in d.glob(pat) if not p.name.startswith("._"))
