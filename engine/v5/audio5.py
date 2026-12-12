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

# ---------- v2: música más armoniosa (chill-hop melódico), sin saturación ----------
def reverb(x, dur=1.6, wet=.22, seed=5):
    r = np.random.default_rng(seed); n = int(dur * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 4.2); ir = lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    from scipy.signal import fftconvolve
    y = np.stack([fftconvolve(x[:, c], ir if c == 0 else np.roll(ir, 331))[:len(x)] for c in range(2)], 1)
    return x * (1 - wet) + y * wet
def ep(freq, dur, g=1):  # piano eléctrico suave
    n = int(dur * SR); t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * freq * 2 * t) * 1.2 * np.exp(-t * 5)
    x = np.sin(2 * np.pi * freq * t + mod) * (1 + .15 * np.sin(2 * np.pi * 4.5 * t))
    e = np.minimum(t / .008, 1) * np.exp(-t / 1.1) * np.clip((dur - t) / .15, 0, 1)
    return g * .11 * x * e
def softkick(g=1):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 35); return g * .8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
def snap(g=1):
    n = int(.2 * SR); return g * .22 * bp(rng.standard_normal(n), 1500, 6000) * env(n, .001, .045)
def shaker(g=1):
    n = int(.08 * SR); return g * .07 * hp(rng.standard_normal(n), 6000) * env(n, .004, .022)
def subbass(freq, dur, g=1):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.minimum(t / .02, 1) * np.clip((dur - t) / .08, 0, 1)
    return g * .32 * (np.sin(2 * np.pi * freq * t) + .15 * np.sin(4 * np.pi * freq * t)) * e
def pluck(freq, g=1):
    n = int(.7 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) + .3 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 8)
    return g * .08 * x * env(n, .002, .25)
def music2(T, bpm=96, drop=1.6, breaks=()):
    buf = np.zeros((int(T * SR) + SR * 2, 2)); beat = 60 / bpm; bar = 4 * beat
    prog = [(110.0, [220, 261.6, 329.6, 392.0]), (87.3, [174.6, 220, 261.6, 329.6]),
            (65.4, [196, 246.9, 261.6, 329.6]), (98.0, [196, 246.9, 293.7, 329.6])]  # Am7 Fmaj7 Cmaj7 G6
    mel = [659.3, 587.3, 523.3, 440, 523.3, 587.3, 659.3, 784]
    def inbreak(t): return any(a <= t < b for a, b in breaks)
    for b in range(int(T / bar) + 1):
        t0 = b * bar; root, ch = prog[b % 4]
        for j, f in enumerate(ch): add(buf, ep(f, bar * .98, .9), t0 + j * .012, (j - 1.5) * .25)
        if not inbreak(t0 + beat * 2.5) and t0 + beat * 2 >= drop:
            for j, f in enumerate(ch[1:]): add(buf, ep(f, beat * 1.4, .45), t0 + beat * 2.5 + j * .01, .2)
        for s in range(16):
            t = t0 + s * beat / 4 + (beat / 4 * .18 if s % 2 else 0)  # swing
            if t < drop or inbreak(t) or t >= T: continue
            if s in (0, 7, 10): add(buf, softkick(.9 if s == 0 else .65), t)
            if s in (4, 12): add(buf, snap(1), t, .1)
            if s % 2 == 0: add(buf, shaker(1 if s % 4 == 2 else .6), t, .35)
            if s == 0: add(buf, subbass(root, beat * 2.6, 1), t)
            if s == 10: add(buf, subbass(root * (1.5 if b % 2 else 1), beat * 1.4, .8), t)
            if s % 4 == 0 and b % 2 == 1: add(buf, pluck(mel[(b * 2 + s // 4) % 8], 1), t, -.3)
    return reverb(buf, wet=.25)[:int(T * SR)]

def mix2(name, sfx, drop, breaks=()):
    tl = json.load(open(f'tl_{name}.json')); T = tl['T']
    v, vsr = sf.read(f'voice_{name}.wav'); v = resample_poly(v, SR, vsr)[:int(T * SR)]
    v = hp(v, 80); v = v / (np.abs(v).max() + 1e-9) * .9
    m = music2(T, drop=drop, breaks=breaks); m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * .05   # nivel fijo bajo
    ve = np.convolve(np.abs(v), np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
    duck = 1 - .35 * np.clip(ve / .06, 0, 1)
    fx = np.zeros_like(m)
    for kind, t, g in sfx:
        gg = g * .55
        x = {'whoosh': lambda: whoosh(.45, gg * .7), 'boom': lambda: lp(boom(gg * .6), 900), 'pop': lambda: pop(gg),
             'ding': lambda: ding(gg * .7), 'riser': lambda: riser(g, .4), 'whooshd': lambda: whoosh(.4, .5, False)}[kind]()
        add(fx, x, t - (g if kind == 'riser' else 0))
    out = m * duck[:, None] + fx * .35 + np.stack([v, v], 1)
    n = len(out); fo = int(1.0 * SR); out[n - fo:] *= np.linspace(1, 0, fo)[:, None]
    out = out / np.abs(out).max() * .89
    sf.write(f'mix_{name}.wav', out, SR)
    def db(x): return round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1)
    print('mix2', name, 'voz', db(v), 'música', db(m * duck[:, None]), 'fx', db(fx * .35))
