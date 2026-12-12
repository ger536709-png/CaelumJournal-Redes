# Motor v5 · CaelumJournal — subtítulos dinámicos, cámara, gráfico de velas animado
import numpy as np, cv2, math, json, functools
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
INK = (17, 17, 19); MUTE = (120, 120, 128); LINE = (225, 225, 230); BG = (243, 243, 245); WHITE = (255, 255, 255)
GREEN = (22, 163, 74); RED = (220, 38, 38); BLUE = (37, 99, 235); AMBER = (217, 140, 6)
COL = {'green': GREEN, 'red': RED, 'blue': BLUE, 'amber': AMBER, None: INK}
FD = '/usr/share/fonts/opentype/inter/'
FONTS = {'black': FD + 'InterDisplay-Black.otf', 'xb': FD + 'InterDisplay-ExtraBold.otf', 'bold': FD + 'InterDisplay-Bold.otf',
         'semi': FD + 'InterDisplay-SemiBold.otf', 'med': FD + 'InterDisplay-Medium.otf',
         'mono': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf',
         'serif': '/home/claude/fonts5/InstrumentSerif-Italic.ttf'}
@functools.lru_cache(None)
def font(name, size): return ImageFont.truetype(FONTS[name], max(4, int(size)))

def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x, s=1.9): x = clamp(x); x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def spring(t, k=1.0):
    if t <= 0: return 0.
    return 1 - math.exp(-7 * t / k) * math.cos(13 * t / k)
def lerp(a, b, u): return a + (b - a) * u
def mixc(a, b, u): return tuple(int(lerp(a[i], b[i], clamp(u))) for i in range(3))

# ---------- texto ----------
@functools.lru_cache(4096)
def text_patch(s, fname, size, color, sp=0):
    f = font(fname, size)
    if sp:
        ws = [f.getlength(c) for c in s]; tw = int(sum(ws) + sp * (len(s) - 1)) + 4
    else:
        tw = int(f.getlength(s)) + 4
    asc, desc = f.getmetrics(); th = asc + desc + 4
    im = Image.new('L', (max(tw, 1), th), 0); d = ImageDraw.Draw(im)
    if sp:
        x = 2
        for c, w_ in zip(s, ws): d.text((x, 2), c, font=f, fill=255); x += w_ + sp
    else:
        d.text((2, 2), s, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255.
    return a, asc
def twidth(s, fname, size, sp=0): return text_patch(s, fname, int(size), (0, 0, 0), sp)[0].shape[1] - 4
def blend_mask(fr, mask, x, y, color, alpha=1.0):
    h, w = mask.shape; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0.003: return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * alpha
    roi = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (roi * (1 - m) + np.array(color, np.float32) * m).astype(np.uint8)
def text(fr, s, fname, size, color, x, y, anchor='c', alpha=1.0, sp=0):
    """y = línea base aprox. anchor: l/c/r"""
    m, asc = text_patch(s, fname, int(size), (0, 0, 0), sp)
    w = m.shape[1] - 4
    xx = x - 2 - (w / 2 if anchor == 'c' else w if anchor == 'r' else 0)
    blend_mask(fr, m, xx, y - asc - 2, color, alpha)
    return w

# ---------- formas ----------
def rrect_mask(w, h, r):
    m = np.zeros((h, w), np.uint8); r = int(min(r, w // 2, h // 2))
    cv2.rectangle(m, (r, 0), (w - 1 - r, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - 1 - r), 255, -1)
    for cx, cy in ((r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255.
@functools.lru_cache(256)
def _rr(w, h, r): return rrect_mask(w, h, r)
@functools.lru_cache(256)
def _shadow(w, h, r, blur=40):
    pad = blur * 2; m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = _rr(w, h, r)
    m = cv2.GaussianBlur(m, (0, 0), blur / 2.2); return m, pad
def rrect(fr, x, y, w, h, r, color, alpha=1.0):
    w, h = int(w), int(h)
    if w < 2 or h < 2: return
    blend_mask(fr, _rr(w, h, int(r)), x, y, color, alpha)
def card(fr, x, y, w, h, r=40, color=WHITE, alpha=1.0, scale=1.0, shadow=0.12, border=None):
    if alpha <= 0.01: return
    cx, cy = x + w / 2, y + h / 2; w2, h2 = int(w * scale), int(h * scale); x2, y2 = cx - w2 / 2, cy - h2 / 2
    if w2 < 4 or h2 < 4: return
    if shadow:
        m, pad = _shadow(w2, h2, int(r * scale)); blend_mask(fr, m, x2 - pad, y2 - pad + 18, (0, 0, 0), alpha * shadow)
    if border:
        rrect(fr, x2 - 2, y2 - 2, w2 + 4, h2 + 4, r * scale + 2, border, alpha)
    rrect(fr, x2, y2, w2, h2, r * scale, color, alpha)
def roi_draw(fr, alpha, fn):
    if alpha >= 0.99: fn(fr); return
    if alpha <= 0.01: return
    ov = fr.copy(); fn(ov); cv2.addWeighted(ov, alpha, fr, 1 - alpha, 0, fr)
def bgr(c): return (c[0], c[1], c[2])  # trabajamos en RGB todo el tiempo
def dline(fr, x0, y, x1, color, th=3, dash=16, gap=10, alpha=1.0):
    def f(o):
        x = x0
        while x < x1:
            cv2.line(o, (int(x), int(y)), (int(min(x + dash, x1)), int(y)), color, th, cv2.LINE_AA); x += dash + gap
    roi_draw(fr, alpha, f)

# ---------- fondo ----------
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = 1 - 0.06 * (((xx - W / 2) / W) ** 2 + ((yy - H * .38) / H) ** 2) * 2.4
    bg = np.stack([np.full((H, W), c, np.float32) for c in (246, 246, 248)], -1) * g[..., None]
    # retícula de puntos sutil
    for y in range(40, H, 60):
        for x in range(30, W, 60): bg[y - 1:y + 2, x - 1:x + 2] -= 14
    return np.clip(bg, 0, 255).astype(np.uint8)
BGIMG = None
GRAIN = None
def grain(i):
    global GRAIN
    if GRAIN is None:
        r = np.random.default_rng(1); GRAIN = [r.integers(-3, 4, (H // 2, W // 2), dtype=np.int16) for _ in range(6)]
    g = GRAIN[i % 6]; return cv2.resize(g.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.int16)

LOGO = None
def logo_patch(h=58):
    global LOGO
    if LOGO is None:
        im = Image.open('/home/claude/repo/engine/logo_official.png').convert('RGBA')
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32); LOGO = a
    return LOGO
def brand(fr, y=1585, alpha=0.95):
    lg = logo_patch(); tw = twidth('CaelumJournal', 'bold', 34); w = lg.shape[1] + 14 + tw; x = W / 2 - w / 2
    h, ww = lg.shape[:2]; x0, y0 = int(x), int(y - h / 2)
    roi = fr[y0:y0 + h, x0:x0 + ww].astype(np.float32); m = lg[..., 3:4] / 255 * alpha
    fr[y0:y0 + h, x0:x0 + ww] = (roi * (1 - m) + lg[..., :3] * m).astype(np.uint8)
    text(fr, 'CaelumJournal', 'bold', 34, INK, x + ww + 14, y + 12, 'l', alpha)

# ---------- cámara ----------
class Cam:
    def __init__(self): self.keys = []; self.punches = []; self.shakes = []
    def key(self, t, z, cx=W / 2, cy=H / 2): self.keys.append((t, z, cx, cy)); self.keys.sort()
    def punch(self, t, amt=0.07): self.punches.append((t, amt))
    def shake(self, t, amt=14, dur=0.35): self.shakes.append((t, amt, dur))
    def at(self, t):
        if not self.keys: z, cx, cy = 1, W / 2, H / 2
        else:
            z, cx, cy = self.keys[0][1:]
            for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(self.keys, self.keys[1:]):
                if t0 <= t < t1: u = ss((t - t0) / max(t1 - t0, 1e-3)); z, cx, cy = lerp(z0, z1, u), lerp(x0, x1, u), lerp(y0, y1, u); break
                if t >= t1: z, cx, cy = z1, x1, y1
        for t0, a in self.punches:
            if 0 <= t - t0 < .6: z *= 1 + a * math.exp(-(t - t0) * 9) * (1 if t - t0 > .03 else (t - t0) / .03)
        dx = dy = 0
        for t0, a, d in self.shakes:
            if 0 <= t - t0 < d:
                k = a * (1 - (t - t0) / d); dx += k * math.sin(t * 91); dy += k * math.cos(t * 77)
        return z, cx, cy, dx, dy
    def apply(self, fr, t):
        z, cx, cy, dx, dy = self.at(t)
        if abs(z - 1) < 1e-3 and abs(dx) < .3 and abs(dy) < .3: return fr
        M = np.float32([[z, 0, (1 - z) * cx + dx], [0, z, (1 - z) * cy + dy]])
        return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------- subtítulos ----------
def build_words(segs, maxw=860, size=86, maxwords=4):
    pages = []
    for s in segs:
        ws = s['cap'].split(); L = [len(w) + 2 for w in ws]; tot = sum(L); d = s['t1'] - s['t0']
        t = s['t0']; items = []
        for w, l in zip(ws, L):
            dt = d * l / tot
            # pausa tras puntuación
            items.append({'w': w, 't0': t, 't1': t + dt, 'c': COL[s['cols'].get(w)]}); t += dt
        cur = []; cw = 0
        for it in items:
            ww = twidth(it['w'], 'black', size) + 26
            if cur and (cw + ww > maxw * 2 or len(cur) >= maxwords or cur[-1]['w'][-1] in '.?…:'):
                pages.append(cur); cur = []; cw = 0
            cur.append(it); cw += ww
        if cur: pages.append(cur)
    for i, p in enumerate(pages):
        p_end = pages[i + 1][0]['t0'] if i + 1 < len(pages) else p[-1]['t1'] + .6
        for it in p: it['pend'] = min(p_end, p[-1]['t1'] + .5)
    return pages
def captions(fr, pages, t, y=1300, size=86, maxw=860):
    for p in pages:
        if not (p[0]['t0'] - .05 <= t < p[0]['pend']): continue
        # filas
        rows = [[]]; cw = 0
        for it in p:
            ww = twidth(it['w'], 'black', size) + 24
            if rows[-1] and cw + ww > maxw: rows.append([]); cw = 0
            rows[-1].append((it, ww)); cw += ww
        lh = size * 1.18; y0 = y - (len(rows) - 1) * lh / 2
        for r, row in enumerate(rows):
            tw = sum(w for _, w in row) - 24; x = W / 2 - tw / 2
            for it, ww in row:
                if t < it['t0'] - .02: x += ww; continue
                age = t - it['t0']; sc = 0.7 + 0.3 * back(age / .16); a = clamp(age / .06)
                active = it['t0'] <= t < it['t1'] + .05
                sz = size * sc; w0 = ww - 24
                cx = x + w0 / 2; by = y0 + r * lh + size * .36
                if active and it['c'] == INK:
                    pw, ph = w0 * sc + 30, size * 1.12 * sc
                    rrect(fr, cx - pw / 2, by - size * .82 * sc - 8, pw, ph, 22 * sc, INK, a)
                    text(fr, it['w'], 'black', sz, WHITE, cx, by, 'c', a)
                else:
                    # contorno blanco para legibilidad
                    m, asc = text_patch(it['w'], 'black', int(sz), (0, 0, 0))
                    k = cv2.dilate(m, np.ones((9, 9), np.uint8))
                    wpx = m.shape[1] - 4
                    blend_mask(fr, k, cx - wpx / 2 - 2, by - asc - 2, WHITE, a * .9)
                    text(fr, it['w'], 'black', sz, it['c'], cx, by, 'c', a)
                x += ww

# ---------- gráfico de velas ----------
def gen_candles(start, keys, seed=1, vol=1.0):
    """keys: [(n, objetivo_cierre)] -> lista OHLC con caminata dirigida"""
    r = np.random.default_rng(seed); out = []; p = start
    for n, tgt in keys:
        for i in range(n):
            rem = n - i; step = (tgt - p) / rem
            c = p + step + r.normal(0, .35 * vol)
            if i == n - 1: c = tgt
            o = p; h = max(o, c) + abs(r.normal(0, .35 * vol)); l = min(o, c) - abs(r.normal(0, .35 * vol))
            out.append([o, h, l, c]); p = c
    return out
def sub_path(c, S=12):
    o, h, l, cl = c
    pts = [o, l, h, cl] if cl >= o else [o, h, l, cl]
    xs = np.linspace(0, 3, S); return np.interp(xs, [0, 1, 2, 3], pts)
class Chart:
    def __init__(self, x, y, w, h, lo, hi, nvis=24):
        self.x, self.y, self.w, self.h, self.lo, self.hi, self.nvis = x, y, w, h, lo, hi, nvis
    def py(self, p): return self.y + self.h * (1 - (p - self.lo) / (self.hi - self.lo))
    def px(self, i, off=0): sp = self.w / self.nvis; return self.x + (i - off + .5) * sp
    def ohlc_at(self, candles, tau):
        out = []; n = int(math.ceil(tau))
        for i in range(min(n, len(candles))):
            if i < int(tau): out.append(candles[i])
            else:
                f = tau - i; sp = sub_path(candles[i]); k = max(1, int(f * len(sp)))
                seg = sp[:k]; out.append([seg[0], max(seg), min(seg), seg[-1]])
        return out
    def draw(self, fr, candles, tau, off=0, alpha=1.0, dim_before=None, hl=()):
        sp = self.w / self.nvis; bw = max(6, sp * .62)
        cs = self.ohlc_at(candles, tau)
        def f(o):
            for i, (op, h, l, c) in enumerate(cs):
                x = self.px(i, off)
                if x < self.x - sp or x > self.x + self.w + sp: continue
                col = GREEN if c >= op else RED
                if dim_before is not None and i not in hl and i < dim_before: col = mixc(col, (200, 200, 205), .55)
                cv2.line(o, (int(x), int(self.py(h))), (int(x), int(self.py(l))), col, max(3, int(bw * .14)), cv2.LINE_AA)
                y0, y1 = sorted((self.py(op), self.py(c))); y1 = max(y1, y0 + 3)
                cv2.rectangle(o, (int(x - bw / 2), int(y0)), (int(x + bw / 2), int(y1)), col, -1, cv2.LINE_AA)
        roi_draw(fr, alpha, f)
        return cs
    def hline(self, fr, p, color, label=None, alpha=1.0, dash=True, x0=None, th=4, side='r'):
        y = self.py(p); xa = self.x if x0 is None else x0
        if dash: dline(fr, xa, y, self.x + self.w, color, th, alpha=alpha)
        else: roi_draw(fr, alpha, lambda o: cv2.line(o, (int(xa), int(y)), (int(self.x + self.w), int(y)), color, th, cv2.LINE_AA))
        if label:
            tw = twidth(label, 'mono', 26) + 28
            lx = self.x + self.w - tw if side == 'r' else xa
            rrect(fr, lx, y - 22, tw, 44, 12, color, alpha)
            text(fr, label, 'mono', 26, WHITE, lx + tw / 2, y + 10, 'c', alpha)
    def zone(self, fr, p0, p1, x0, x1, color, alpha=0.18, label=None, lalpha=1.0):
        y0, y1 = sorted((self.py(p0), self.py(p1)))
        def f(o): cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), color, -1)
        roi_draw(fr, alpha, f)
        def g(o): cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), color, 3, cv2.LINE_AA)
        roi_draw(fr, min(1, alpha * 4) * lalpha, g)
        if label: text(fr, label, 'xb', 34, color, x0 + 16, y0 + 44 if y1 - y0 > 60 else y0 - 14, 'l', lalpha)
    def price_tag(self, fr, p, color=INK, alpha=1.0):
        y = self.py(p); s = f'{p:,.1f}'
        rrect(fr, self.x + self.w + 6, y - 20, 96, 40, 10, color, alpha); text(fr, s, 'mono', 22, WHITE, self.x + self.w + 54, y + 8, 'c', alpha)

# ---------- utilidades de escena ----------
def chip(fr, s, x, y, color=INK, fg=WHITE, size=32, alpha=1.0, scale=1.0, fname='xb', anchor='c'):
    tw = twidth(s, fname, size * scale); w = tw + 48 * scale; h = size * 1.75 * scale
    xx = x - w / 2 if anchor == 'c' else x
    rrect(fr, xx, y - h / 2, w, h, h / 2, color, alpha); text(fr, s, fname, size * scale, fg, xx + w / 2, y + size * .36 * scale, 'c', alpha)
    return w
def stamp(fr, s, t, x, y, size, color, fname='black', alpha=1.0, rot=0):
    if t < 0: return
    sc = lerp(1.9, 1, back(t / .22, 1.4)); a = clamp(t / .08) * alpha
    text(fr, s, fname, size * sc, color, x, y + size * .35 * sc, 'c', a)
def eyebrow(fr, s, y, alpha=1.0, color=MUTE):
    w = twidth(s, 'mono', 26, 6); cv2.circle(fr, (int(W / 2 - w / 2 - 22), int(y - 9)), 8, BLUE, -1, cv2.LINE_AA) if alpha > .5 else None
    text(fr, s, 'mono', 26, color, W / 2, y, 'c', alpha, sp=6)
def progress(fr, t, T):
    cv2.rectangle(fr, (0, 0), (W, 10), (225, 225, 230), -1); cv2.rectangle(fr, (0, 0), (int(W * t / T), 10), INK, -1)

# ---------- render ----------
def render(name, T, scene_fn, cam, pages, out, frames=None, sfx_flash=()):
    import subprocess, multiprocessing as mp
    global BGIMG
    BGIMG = make_bg()
    def frame(i):
        t = i / FPS; fr = BGIMG.copy()
        scene_fn(fr, t)
        fr = cam.apply(fr, t)
        captions(fr, pages, t)
        brand(fr); progress(fr, t, T)
        for tf in sfx_flash:
            if 0 <= t - tf < .12: cv2.addWeighted(fr, 1 - .55 * (1 - (t - tf) / .12), np.full_like(fr, 255), .55 * (1 - (t - tf) / .12), 0, fr)
        fr = np.clip(fr.astype(np.int16) + grain(i)[..., None], 0, 255).astype(np.uint8)
        return fr
    if frames is not None:
        for t in frames:
            Image.fromarray(frame(int(t * FPS))).save(f'{out}_{t:05.1f}.png')
        return
    n = int(T * FPS)
    global _FRAME; _FRAME = frame
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with mp.get_context('fork').Pool(mp.cpu_count()) as pool:
        for fr in pool.imap(_call, range(n), chunksize=8): p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
_FRAME = None
def _call(i): return _FRAME(i)
