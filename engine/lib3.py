import numpy as np, cv2, math, sys, os, subprocess, wave
sys.path.insert(0, '/home/claude/work')
from disc import *
from scipy.signal import butter, lfilter

def rotp(p, c, a):
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)

def pose(fr, hip, S, head, feet, hands, body=INK, k=K, kd=-1, ed=1, rot=0.0, pivot=None, hr=None, thick=1.0):
    """side-view figure from joints. feet/hands = (far, near)."""
    if rot:
        c = pivot or hip
        hip, S, head = rotp(hip, c, rot), rotp(S, c, rot), rotp(head, c, rot)
        feet = [rotp(p, c, rot) for p in feet]; hands = [rotp(p, c, rot) for p in hands]
    far = tuple(c_ + (150 - c_) * 0.45 for c_ in body)
    thk = max(int(11 * k * thick), 3); thk2 = max(int(9 * k * thick), 3)
    hr = hr or int(38 * k)
    for j, col in ((0, far), (1, body)):
        if j == 1:
            line(fr, hip, S, body, thk + 1)
        kn = ik(hip, feet[j], 66 * k, 66 * k, kd)[0]
        line(fr, hip, kn, col, thk); line(fr, kn, feet[j], col, thk)
        el = ik(S, hands[j], 54 * k, 54 * k, ed)[0]
        line(fr, S, el, col, thk2); line(fr, el, hands[j], col, thk2)
    v = (head[0] - S[0], head[1] - S[1]); d = math.hypot(*v) or 1
    line(fr, S, (S[0] + v[0] / d * 34 * k, S[1] + v[1] / d * 34 * k), body, thk2)
    head_draw(fr, head, body, hr)

def torso_pts(hip, lean, k=K):
    u = (math.sin(lean), -math.cos(lean))
    S = (hip[0] + u[0] * 125 * k, hip[1] + u[1] * 125 * k)
    head = (S[0] + math.sin(lean + 0.06) * 78 * k, S[1] - math.cos(lean + 0.06) * 78 * k)
    return S, head

def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

def mixfr(a, b, k):
    return (a.astype(np.float32) * (1 - k) + b.astype(np.float32) * k).astype(np.uint8)

def barcard(fr, x, y, w, h, label, frac, col, a=1.0, t=1.0):
    card(fr, x, y, w, h, 52, alpha=a * min(1, t / 0.3), scale=0.93 + 0.07 * min(spring(t, 0.5), 1.05))
    ctext(fr, label, FMONO, 24, MUTE, x + w / 2, y + 26, alpha=a, sp=6)
    bx, bw = x + 60, w - 120; by = y + h - 70
    pts = rr_pts(bw, 28, 14) + np.array([bx, by], np.float32)
    poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (226, 226, 230))
    ww = max(bw * min(max(frac, 0), 1), 28)
    pp = rr_pts(ww, 28, 14) + np.array([bx, by], np.float32)
    poly(fr, [tuple(p) for p in pp], (0, 0, 0), 0, True, col)

def render_parts(fn, T, key, part, n):
    nf = int(round(T * FPS)); a, b = nf * part // n, nf * (part + 1) // n
    tmp = f'/home/claude/work/{key}_{part}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30', '-r', str(FPS), '-f', 'mp4', tmp], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(fn(f / FPS, f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f'/home/claude/work/{key}_{part}.mp4')
    print(key, 'part', part)

def cli(fn, T, key, name):
    if sys.argv[1] == 'frames':
        for t in [float(x) for x in sys.argv[2:]]:
            Image.fromarray(fn(t, int(round(t * FPS)))).save(f'/home/claude/work/{key}_{t:05.2f}.png')
    else:
        render_parts(fn, T, key, int(sys.argv[2]), int(sys.argv[3]))

# ---------------- audio
SR = 44100
def lpf(x, fc):
    b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)

def make_audio(T, ev, tens, warm_t, out, seed=4):
    rng = np.random.RandomState(seed)
    N = int(SR * T); t = np.arange(N) / SR
    L = np.zeros(N); R = np.zeros(N)
    def add(sig, t0, pan=0.0, g=1.0):
        i = int(t0 * SR); n = min(len(sig), N - i)
        if n <= 0 or i < 0: return
        L[i:i + n] += sig[:n] * g * (1 - max(pan, 0)); R[i:i + n] += sig[:n] * g * (1 + min(pan, 0))
    xs = np.arange(0, T, 0.05)
    te = np.interp(t, xs, [tens(x) for x in xs])
    warm = np.clip((t - warm_t) / 3.0, 0, 1) if warm_t else np.zeros(N)
    env = np.clip(t / 2.0, 0, 1) * np.clip((T - t) / 1.5, 0, 1)
    pad = np.sin(2*np.pi*55*t)*0.5 + np.sin(2*np.pi*82.4*t)*0.3*(1-warm) + np.sin(2*np.pi*58.3*t)*0.45*te*(1-warm)
    pad += warm*(np.sin(2*np.pi*110*t)*0.3 + np.sin(2*np.pi*138.6*t)*0.22 + np.sin(2*np.pi*164.8*t)*0.2)
    pad *= (0.5 + 0.5*np.sin(2*np.pi*0.11*t + 1))*0.4 + 0.6
    pad *= env*(0.10 + 0.05*te); L += pad; R += pad*0.95
    for kind, t0, p in ev:
        if kind == 'thud':
            d = np.arange(int(0.6*SR))/SR
            s = np.sin(2*np.pi*(70-25*d/0.6)*d)*np.exp(-d/0.16) + lpf(rng.randn(len(d)), 500)*np.exp(-d/0.06)*1.4
            add(s*0.9, t0, 0, 0.55*p)
        elif kind == 'tick':
            d = np.arange(int(0.25*SR))/SR
            add(np.sin(2*np.pi*p*d)*np.exp(-d/0.05)*0.5, t0, 0, 0.5)
        elif kind == 'whoosh':
            d = np.arange(int(0.8*SR))/SR
            add(lpf(rng.randn(len(d)), 1200)*np.sin(np.pi*d/0.8)**2*0.3, t0, 0, 0.7)
        elif kind == 'chime':
            d = np.arange(int(2.0*SR))/SR
            s = (np.sin(2*np.pi*p*d)+0.35*np.sin(2*np.pi*p*2.01*d)+0.15*np.sin(2*np.pi*p*3*d))*np.exp(-d/0.7)
            add(s*0.18, t0, 0.2, 1.0)
        elif kind == 'buzz':
            d = np.arange(int(0.35*SR))/SR
            add(np.sign(np.sin(2*np.pi*110*d))*np.exp(-d/0.2)*0.12 + lpf(rng.randn(len(d)),400)*0.05, t0, 0, 1.0)
        elif kind == 'rain':
            d = np.arange(int(p*SR))/SR
            add(lpf(rng.randn(len(d)), 5000)*np.sin(np.pi*d/p)**1.5*0.14, t0, 0, 1.0)
        elif kind == 'hit':
            d = np.arange(int(0.3*SR))/SR
            add((lpf(rng.randn(len(d)), 900)*np.exp(-d/0.05) + np.sin(2*np.pi*95*d)*np.exp(-d/0.09))*0.8, t0, 0, 0.8*p)
        elif kind == 'swell':
            d = np.arange(int(3.0*SR))/SR
            add(sum(np.sin(2*np.pi*f*d) for f in (261.6,329.6,392.0,523.25))*(np.sin(np.pi*d/3.0)**2)*0.05, t0, 0, 1.0)
    pk = max(np.abs(L).max(), np.abs(R).max()); g = 0.8/pk
    pcm = np.stack([L*g, R*g], 1)*np.clip((T-t)/0.6, 0, 1)[:, None]
    with wave.open(out, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((pcm*32767).astype(np.int16).tobytes())
