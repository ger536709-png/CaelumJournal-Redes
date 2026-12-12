# Motor v5 (voz + subtítulos dinámicos + gráfico animado + beat propio)
Preparar: `pip install kokoro-onnx soundfile opencv-python-headless scipy`; modelo en /home/claude/tts:
- https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
- https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
Fuente serif: engine/fonts/InstrumentSerif-Italic.ttf → /home/claude/fonts5/. Logo: /home/claude/repo/engine/logo_official.png.
Pasos (desde engine/v5): `python3 tts.py BE` → `python3 v_be.py frames 1 5 9` (revisar) → `python3 v_be.py audio` → `python3 v_be.py render` → ffmpeg mezcla con `-af loudnorm=I=-14:TP=-1.5`. Música: `music2` (chill-hop melódico 96 BPM, nivel bajo, sin saturar) — Gerardo la prefirió a la trap saturada.
Guion nuevo: agregar lista en scripts.py y copiar v_fvg.py como plantilla de escenas.
