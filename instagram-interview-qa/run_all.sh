#!/bin/bash
# End to end: download -> transcribe -> Q&A. Resumable; re-run any time. Pass --limit N to 01.
cd "$(dirname "$0")"
export HF_HOME="$PWD/.hf_cache" TMPDIR="$PWD/.tmp"; mkdir -p "$TMPDIR"
.venv/bin/python 01_download.py "$@" && .venv/bin/python 02_transcribe.py && .venv/bin/python 02b_diarize.py && .venv/bin/python 04_translate_en.py && .venv/bin/python 03_extract_qa.py
