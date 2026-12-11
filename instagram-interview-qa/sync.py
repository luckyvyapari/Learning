"""One command: find new reels on the profile and run the whole pipeline on them.

    python sync.py            # check Instagram, process anything new, then exit
    python sync.py --quiet    # same, less output (used by the scheduler)

Safe to run any time and from several places at once: a lock file stops two runs overlapping,
and every step only does the missing work, so nothing is repeated.
State of the last run is written to data/sync_state.json (the HTTP endpoint reads it).
"""
import fcntl, json, os, subprocess, sys, time, shutil, requests
from datetime import datetime
from pathlib import Path
from config import *

PY = sys.executable
STATE = DATA / "sync_state.json"
LOCK = DATA / ".sync.lock"
LOG = ROOT / "logs" / "sync.log"
LOG.parent.mkdir(exist_ok=True)

STEPS = [
    ("download", ["01_download.py", "--new-only", "5"]),
    ("transcribe", ["02_transcribe.py"]),
    ("speakers", ["02b_diarize.py"]),
    ("qa", ["03_extract_qa.py"]),
    ("pending", ["07_pending.py"]),   # notes are hand-written by Claude only: no auto drafts, no auto publish
]

def write_state(**kw):
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    s.update(kw)
    STATE.write_text(json.dumps(s, indent=2))

def ollama_up():
    try:
        return requests.get(f"{OLLAMA_URL}/api/tags", timeout=3).ok
    except Exception:
        return False

def ensure_ollama():
    if ollama_up():
        return True
    exe = shutil.which("ollama") or "/opt/homebrew/bin/ollama"
    subprocess.Popen([exe, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(30):
        time.sleep(1)
        if ollama_up():
            return True
    return False

def known():
    return set(json.loads(POSTS_JSON.read_text())) if POSTS_JSON.exists() else set()

def main():
    lock = open(LOCK, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another sync is already running"); return 2

    env = {**os.environ, "HF_HOME": str(ROOT / ".hf_cache"), "TMPDIR": str(ROOT / ".tmp")}
    (ROOT / ".tmp").mkdir(exist_ok=True)
    before = known()
    write_state(running=True, started=datetime.now().isoformat(timespec="seconds"), step="starting", error=None)
    failed = None
    with open(LOG, "a") as log:
        log.write(f"\n===== sync {datetime.now():%Y-%m-%d %H:%M:%S} =====\n"); log.flush()
        if not ensure_ollama():
            failed = "ollama not reachable (install/start Ollama)"
        for name, cmd in STEPS:
            if failed:
                break
            write_state(step=name)
            rc = subprocess.run([PY, *cmd], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
            if rc:
                failed = f"step '{name}' failed (exit {rc}), see logs/sync.log"
        log.write(f"----- done, error={failed} -----\n")
    new = sorted(known() - before)
    write_state(running=False, step="idle", finished=datetime.now().isoformat(timespec="seconds"),
                new_reels=new, error=failed)
    print(f"new reels: {new or 'none'}" + (f"  ERROR: {failed}" if failed else ""))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
