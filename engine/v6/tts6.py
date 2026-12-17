import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import scripts6 as scripts
name = sys.argv[1]; segs = getattr(scripts, name)
k = Kokoro("/home/claude/tts/kokoro.onnx", "/home/claude/tts/voices.bin")
SR = 24000; out = [np.zeros(int(0.25 * SR), np.float32)]; tl = []; t = 0.25
for sg in segs:
    sid, spoken, cap, cols = sg[:4]
    s, sr = k.create(spoken, voice="em_alex", speed=float(__import__("os").environ.get("SPD", "1.12")), lang="es")
    s = s.astype(np.float32)
    # recorta silencios de los extremos
    env = np.abs(s) > 0.01; i0 = max(0, np.argmax(env) - 400); i1 = len(s) - max(0, np.argmax(env[::-1]) - 1200)
    s = s[i0:i1]
    d = len(s) / SR
    tl.append({'id': sid, 't0': t, 't1': t + d, 'cap': cap, 'cols': cols, 'orig': sg[4] if len(sg) > 4 else None})
    gap = 0.22
    out += [s, np.zeros(int(gap * SR), np.float32)]; t += d + gap
out.append(np.zeros(int(1.2 * SR), np.float32))
v = np.concatenate(out); sf.write(f"voice_{name}.wav", v, SR)
json.dump({'T': len(v) / SR, 'segs': tl}, open(f"tl_{name}.json", 'w'), ensure_ascii=False, indent=1)
print(name, round(len(v) / SR, 2), [(x['id'], round(x['t1'] - x['t0'], 2)) for x in tl])
