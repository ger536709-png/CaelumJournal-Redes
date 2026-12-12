# Beat propio (libre de derechos) + efectos + mezcla con la voz
import numpy as np, soundfile as sf, json, sys
from scipy.signal import butter, sosfilt, resample_poly
SR = 44100
rng = np.random.default_rng(7)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / d)
def kick(g=1):
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return g * np.tanh(2.2 * np.sin(ph) * np.exp(-t * 7))
def clap(g=1):
    n = int(.35 * SR); x = rng.standard_normal(n)
    e = np.zeros(n)
    for o in (0, .011, .022): i = int(o * SR); e[i:] += env(n - i, .001, .012 if o < .02 else .13)
    return g * .55 * bp(x, 900, 5200) * e
def hat(g=1, d=.035):
    n = int(.12 * SR); return g * .22 * hp(rng.standard_normal(n), 7500) * env(n, .0005, d)
def b808(freq, dur, g=1):
    n = int(dur * SR); t = np.arange(n) / SR
    f = freq * (1 + .25 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(t / .005, 1) * np.exp(-t / (dur * .9))
    return g * np.tanh(1.8 * np.sin(ph)) * e
def bell(freq, dur, g=1):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2*np.pi*freq*t) + .5*np.sin(2*np.pi*freq*2.01*t)*np.exp(-t*6) + .25*np.sin(2*np.pi*freq*3*t)*np.exp(-t*9)
    return g * .18 * x * env(n, .003, .45)
def pad(freqs, dur, g=1):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in freqs:
        for dt in (-.12, 0, .12):
            x += np.sign(np.sin(2 * np.pi * f * (1 + dt / 100) * t + rng.random() * 6)) * .3
    x = lp(x, 1400); e = np.minimum(t / .25, 1) * np.minimum((dur - t) / .3, 1)
    return g * .05 * x * np.clip(e, 0, 1)
def whoosh(dur=.5, g=1, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        u = i / n; fc = 300 + 5000 * (u if up else 1 - u)
        out[i:i+seg] = bp(x[i:i+seg+256], fc * .6, min(fc * 1.6, 18000), 1)[:len(out[i:i+seg])]
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return g * .5 * out * e
def boom(g=1):
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 38 + 80 * np.exp(-t * 18); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    x += .35 * lp(rng.standard_normal(n), 2500) * np.exp(-t * 14)
    return g * np.tanh(1.6 * x)
def riser(dur, g=1):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    x = hp(rng.standard_normal(n), 2000) * u ** 2 * .3 + np.sin(2 * np.pi * np.cumsum(200 + 900 * u ** 2) / SR) * u ** 2 * .12
    return g * x
def pop(g=1):
    n = int(.06 * SR); t = np.arange(n) / SR
    return g * .3 * np.sin(2 * np.pi * (900 + 600 * np.exp(-t * 80)) * t) * np.exp(-t * 60)
def ding(g=1):
    a = bell(1318.5, 1.0, 2.2 * g); a[:35280] += bell(1975.5, .8, 1.4 * g); return a

def add(buf, x, t, pan=0.0):
    i = int(t * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]; l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    buf[i:i+len(x), 0] += x * l * 1.414; buf[i:i+len(x), 1] += x * r * 1.414

def music(T, bpm=140, drop=1.6, breaks=(), seed=3):
    """Trap oscuro en La menor. breaks: [(t0,t1)] tramos solo pad (respiro)."""
    buf = np.zeros((int(T * SR), 2)); beat = 60 / bpm; bar = 4 * beat
    prog = [(220.0, [220, 261.6, 329.6]), (174.6, [174.6, 220, 261.6]), (130.8, [130.8, 164.8, 196]), (196.0, [196, 246.9, 293.7])]  # Am F C G
    mel = [659.3, 523.3, 587.3, 523.3, 440, 493.9, 523.3, 392]
    nb = int(T / bar) + 1
    def inbreak(t): return any(a <= t < b for a, b in breaks)
    for b in range(nb):
        t0 = b * bar; root, ch = prog[b % 4]
        add(buf, pad([f / 1 for f in ch], bar + .2, 1.0), t0)
        if t0 < drop - .01 and t0 + bar <= drop: continue
        for s in range(16):  # semicorcheas
            t = t0 + s * beat / 4
            if t < drop or inbreak(t) or t >= T: continue
            if s in (0, 10) or (b % 2 == 1 and s == 7): add(buf, kick(.9), t)
            if s in (4, 12): add(buf, clap(.8), t, .05)
            if s % 2 == 0: add(buf, hat(.9 if s % 4 == 0 else .55), t, .3)
            elif b % 4 == 3 and s >= 12: add(buf, hat(.5, .02), t, .3)
            if s == 0: add(buf, b808(root / 2, beat * 2.4, .55), t)
            if s == 10: add(buf, b808(root / 2 * (1.5 if b % 2 else 1), beat * 1.4, .45), t)
            if s % 4 == 2 and b % 2 == 0: add(buf, bell(mel[(b * 4 + s // 4) % 8], .6, .9), t, -.25)
    return buf

def mix(name, sfx, drop, breaks=()):
    tl = json.load(open(f'tl_{name}.json')); T = tl['T']
    v, vsr = sf.read(f'voice_{name}.wav'); v = resample_poly(v, SR, vsr)[:int(T * SR)]
    v = hp(v, 80); v = v / (np.abs(v).max() + 1e-9) * .9
    m = music(T, drop=drop, breaks=breaks)
    # sidechain: baja la música cuando habla
    ve = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
    duck = 1 - .55 * np.clip(ve / .08, 0, 1)
    fx = np.zeros_like(m)
    for kind, t, g in sfx:
        x = {'whoosh': lambda: whoosh(.45, g), 'boom': lambda: boom(g), 'pop': lambda: pop(g), 'ding': lambda: ding(g),
             'riser': lambda: riser(g, .8), 'whooshd': lambda: whoosh(.4, .8, False)}[kind]()
        add(fx, x, t - (g if kind == 'riser' else 0))
    out = m * .42 * duck[:, None] + fx * .55 + np.stack([v, v], 1) * 1.0
    # fade out final
    n = len(out); fo = int(.8 * SR); out[n - fo:] *= np.linspace(1, 0, fo)[:, None]
    out = np.tanh(out * 1.1); out = out / np.abs(out).max() * .93
    sf.write(f'mix_{name}.wav', out, SR); print('mix', name, round(T, 2))
