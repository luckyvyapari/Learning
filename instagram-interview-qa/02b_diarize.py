"""Step 2b: who spoke when (multi-speaker) using sherpa-onnx, then label the Whisper segments.
Output: data/transcripts/<code>.speakers.json  and  <code>.speakers.md  (readable, timestamped)."""
import json, subprocess, sys, tarfile, urllib.request
import numpy as np
import sherpa_onnx
from config import *
from common import ts

def ensure_models():
    MODELS.mkdir(exist_ok=True)
    seg = MODELS / "sherpa-onnx-pyannote-segmentation-3-0" / "model.onnx"
    emb = MODELS / "nemo_en_titanet_small.onnx"
    if not seg.exists():
        print("downloading", SEG_MODEL_URL, flush=True)
        tgz = MODELS / "seg.tar.bz2"
        urllib.request.urlretrieve(SEG_MODEL_URL, tgz)
        tarfile.open(tgz).extractall(MODELS); tgz.unlink()
    if not emb.exists():
        print("downloading", EMB_MODEL_URL, flush=True)
        urllib.request.urlretrieve(EMB_MODEL_URL, emb)
    return str(seg), str(emb)

def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

def make_diarizer():
    seg, emb = ensure_models()
    cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=seg), num_threads=4),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=emb, num_threads=4),
        clustering=sherpa_onnx.FastClusteringConfig(num_clusters=NUM_SPEAKERS, threshold=CLUSTER_THRESHOLD),
        min_duration_on=0.3, min_duration_off=0.5)
    return sherpa_onnx.OfflineSpeakerDiarization(cfg)

def speaker_at(turns, s, e):
    """speaker with the largest time overlap with [s, e]"""
    best, ov = None, 0.0
    for a, b, spk in turns:
        o = min(e, b) - max(s, a)
        if o > ov:
            best, ov = spk, o
    return best

def main():
    sd = None
    for tj in jfiles(TRANSCRIPTS):
        if tj.name.endswith(".speakers.json"):
            continue
        code = tj.stem
        if ONLY and code != ONLY:
            continue
        out = TRANSCRIPTS / f"{code}.speakers.json"
        t = json.loads(tj.read_text())
        if out.exists() or t.get("skipped") or not t.get("segments"):
            continue
        sd = sd or make_diarizer()
        res = sd.process(load_audio(VIDEOS / f"{code}.mp4")).sort_by_start_time()
        raw = [(r.start, r.end, f"SPEAKER_{r.speaker + 1}") for r in res]
        talk = {}
        for a, b, spk in raw:
            talk[spk] = talk.get(spk, 0) + b - a
        total = sum(talk.values()) or 1
        raw = [x for x in raw if talk[x[2]] / total >= MIN_SPEAKER_SHARE]   # drop tiny clusters
        turns, last = [], "SPEAKER_?"
        for s in t["segments"]:
            spk = speaker_at(raw, s["start"], s["end"]) or last   # silence/gap -> keep previous speaker
            last = spk
            if turns and turns[-1]["speaker"] == spk:
                turns[-1]["end"] = s["end"]; turns[-1]["text"] += " " + s["text"]
            else:
                turns.append({"start": s["start"], "end": s["end"], "speaker": spk, "text": s["text"]})
        speakers = sorted({x["speaker"] for x in turns})
        out.write_text(json.dumps({"shortcode": code, "speakers": speakers, "turns": turns}, ensure_ascii=False, indent=1))
        (TRANSCRIPTS / f"{code}.speakers.md").write_text(
            "\n\n".join(f"[{ts(x['start'])}] **{x['speaker']}:** {x['text']}" for x in turns))
        print(f"[ok] {code} speakers={len(speakers)} turns={len(turns)}", flush=True)

if __name__ == "__main__":
    main()
