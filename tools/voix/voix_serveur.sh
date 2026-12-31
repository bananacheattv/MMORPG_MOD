#!/usr/bin/env bash
# Installe (1er lancement) puis demarre le programme de voix. Python 3.10 a 3.13 requis.
set -e
cd "$(dirname "$0")"
export VOIX_MODELES="${VOIX_MODELES:-$PWD/modeles}"
if [ ! -f env/.pret ]; then
  python3 -m venv env
  env/bin/python -m pip install --upgrade pip
  env/bin/python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu || env/bin/python -m pip install torch torchaudio
  env/bin/python -m pip install qwen-tts faster-whisper soundfile huggingface_hub imageio-ffmpeg
  touch env/.pret
fi
exec env/bin/python serveur.py "$@"
