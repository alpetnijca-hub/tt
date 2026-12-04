#!/bin/bash
# Laedt das deutsche piper-Stimmmodell (ca. 63 MB).
# Wird nur gebraucht, wenn kein Fish-Audio-Key gesetzt ist.
set -e
cd "$(dirname "$0")"
B="https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/medium"
curl -sSL --fail -o de_thorsten.onnx.json "$B/de_DE-thorsten-medium.onnx.json"
curl -sSL --fail -o de_thorsten.onnx      "$B/de_DE-thorsten-medium.onnx"
echo "Stimmmodell geladen: $(du -h de_thorsten.onnx | cut -f1)"
