#!/usr/bin/env bash
# One-time setup: Python packages + the Kokoro voice model (about 340 MB, from GitHub).
set -e
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
mkdir -p models
[ -f models/kokoro-v1.0.onnx ] || curl -L -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -L -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
command -v ffmpeg >/dev/null || echo "Please install ffmpeg (Mac: brew install ffmpeg, Windows: winget install ffmpeg, Linux: apt install ffmpeg)"
echo "Setup done."
