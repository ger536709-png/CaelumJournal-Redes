# Motor v6 · CaelumJournal — lecciones explicativas con gráfico realista estilo plataforma (tema oscuro Caelum)
import numpy as np, cv2, math, json, re
from PIL import Image
import lib5
from lib5 import (W, H, FPS, clamp, ss, eo, back, lerp, text_patch, twidth, blend_mask, text, rrect, Cam, logo_patch)

BG = (11, 11, 12); PANEL = (17, 17, 19); BORDER = (44, 44, 49); GRID = (30, 30, 34)
TXT = (232, 232, 235); MUTE = (138, 138, 146); DIM = (90, 90, 98)
UP = (38, 166, 154); DN = (239, 83, 80); BLUE = (64, 120, 255); GOLD = (240, 185, 11); WHITE = (255, 255, 255); INK = (12, 12, 14)
COL = {'green': UP, 'red': DN, 'blue': BLUE, 'amber': GOLD, None: WHITE}

# ---------- fondo ----------
_BG = None
def make_bg():
    global _BG
    if _BG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = np.exp(-(((xx - W * .5) / (W * .9)) ** 2 + ((yy - H * .32) / (H * .5)) ** 2))
        bg = np.stack([np.full((H, W), c, np.float32) for c in BG], -1) + g[..., None] * np.array([10, 11, 16], np.float32)
        _BG = np.clip(bg, 0, 255).astype(np.uint8)
    return _BG

def glass(fr, x, y, w, h, r=28, alpha=1.0, fill=(22, 22, 25), border=BORDER):
    if alpha <= 0: return
    rrect(fr, x - 2, y - 2, w + 4, h + 4, r + 2, border, alpha)
    rrect(fr, x, y, w, h, r, fill, alpha)

def pill(fr, s, x, y, bg, fg=WHITE, size=30, alpha=1.0, fname='xb', anchor='c', pad=22, scale=1.0):
    if alpha <= 0: return
    size = size * scale; tw = twidth(s, fname, size); w = tw + pad * 2; h = size * 1.55
    x0 = x - w / 2 if anchor == 'c' else (x if anchor == 'l' else x - w)
    rrect(fr, x0, y - h / 2, w, h, h / 2, bg, alpha)
    text(fr, s, fname, size, fg, x0 + w / 2, y + size * .36, 'c', alpha)
    return w

def ov(fr, alpha, fn):
    """dibuja con cv2 sobre una copia y mezcla con alpha"""
    if alpha <= 0: return
    if alpha >= .999: fn(fr); return
    o = fr.copy(); fn(o); cv2.addWeighted(o, alpha, fr, 1 - alpha, 0, fr)

def fmt(p, d=2): return f"{p:,.{d}f}"

# ---------- datos de mercado sintéticos realistas ----------
class Series:
    """Precio a 1 minuto con volatilidad agrupada (tipo GARCH) que pasa por puntos clave; velas de `tf` minutos.
    keys: [(n_velas, precio_objetivo, vol_rel)]"""
    def __init__(self, start, keys, seed=1, sig=1.0, tf=5, t0='08:00', dec=2):
        r = np.random.default_rng(seed); self.tf = tf; self.dec = dec
        m = [start]; lv = 0.0
        for n, tgt, vr in keys:
            k = n * tf; p0 = m[-1]
            # ruido con vol agrupada
            eps = [];
            for i in range(k):
                lv = .9 * lv + .3 * r.normal(); eps.append(r.normal() * sig * vr * math.exp(.45 * lv))
            w = np.cumsum(eps); s = np.arange(1, k + 1) / k
            bridge = w - s * w[-1]                     # puente browniano -> termina exactamente en tgt
            drift = p0 + (tgt - p0) * (s ** 1.0)
            m += list(drift + bridge)
        self.m = np.array(m)
        N = (len(m) - 1) // tf; self.N = N; c = []
        for i in range(N):
            seg = self.m[i * tf:(i + 1) * tf + 1]
            c.append([seg[0], seg.max(), seg.min(), seg[-1]])
        self.c = np.array(c)
        rv = np.abs(np.diff(self.m)); self.vol = np.array([rv[i * tf:(i + 1) * tf].sum() for i in range(N)])
        self.vol = self.vol * (0.6 + 0.8 * r.random(N))
        hh, mm = map(int, t0.split(':')); self.t0 = hh * 60 + mm
    def at(self, tau):
        """velas visibles al tiempo de reproducción tau (en velas, fraccional)"""
        n = int(tau); f = tau - n
        out = self.c[:min(n, self.N)].tolist()
        if f > 0 and n < self.N:
            k = max(1, int(round(f * self.tf * 6)))
            # subpasos interpolados del minuto
            seg = self.m[n * self.tf:(n + 1) * self.tf + 1]
            xs = np.linspace(0, len(seg) - 1, self.tf * 6 + 1)[:k + 1]; sub = np.interp(xs, np.arange(len(seg)), seg)
            out.append([sub[0], sub.max(), sub.min(), sub[-1]])
        return out
    def price(self, tau):
        cs = self.at(max(tau, .01)); return cs[-1][3]
    def time(self, i):
        m = self.t0 + i * self.tf; return f"{(m // 60) % 24:02d}:{m % 60:02d}"
    def cidx(self, price, a=0, b=None, kind='close'):
        b = self.N if b is None else b
        return a + int(np.argmin(np.abs(self.c[a:b, 3] - price)))

def keyinterp(keys, t):
    """keys [(t, v)] con ease suave entre claves"""
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t < tb: return lerp(va, vb, ss((t - ta) / max(tb - ta, 1e-6)))
    return keys[-1][1]
def linterp(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t < tb: return lerp(va, vb, (t - ta) / max(tb - ta, 1e-6))
    return keys[-1][1]

def nice_step(rng, n=6):
    raw = rng / n; e = 10 ** math.floor(math.log10(raw))
    for k in (1, 2, 2.5, 5, 10):
        if raw <= k * e: return k * e
    return 10 * e

# ---------- plataforma (panel de gráfico) ----------
class Platform:
    def __init__(self, S, sym='XAUUSD', desc='Oro / Dólar', tf='5m', x=36, y=250, w=1008, h=990, compact=False):
        self.S, self.sym, self.desc, self.tfl, self.compact = S, sym, desc, tf, compact
        self.x, self.y, self.w, self.h = x, y, w, h
        self.ax = 130                                   # ancho eje de precios
        self.px0, self.py0 = x + 16, y + 112             # área de trazado
        self.px1, self.py1 = x + w - self.ax, y + h - 170
        self.vy0, self.vy1 = self.py1 + 6, y + h - 74     # volumen
        if compact:
            self.py0, self.py1 = y + 84, y + h - 50; self.vy0 = self.vy1 = self.py1
        self.tau_k = [(0, 20)]; self.view_k = None; self.nvis_k = [(0, 40)]; self.extra = []
    # --- estado de vista ---
    def tau(self, t): return linterp(self.tau_k, t)
    def view(self, t):
        tau = self.tau(t); nv = keyinterp(self.nvis_k, t)
        right = keyinterp(self.view_k, t) if self.view_k else tau + 3.5
        return right - nv, right, nv
    def yrange(self, t, extra=()):
        acc_lo, acc_hi = [], []
        for dt in (0, .25, .5, .75, 1.0):        # suavizado temporal del autoescalado
            tt = max(0, t - dt); tau = self.tau(tt); l, r, _ = self.view(tt)
            cs = self.S.at(tau); a = max(0, int(l)); b = min(len(cs), int(math.ceil(r)))
            if b <= a: a = max(0, b - 1)
            seg = np.array(cs[a:b]) if b > a else np.array(cs[-1:])
            lo, hi = seg[:, 2].min(), seg[:, 1].max()
            for p in extra: lo, hi = min(lo, p), max(hi, p)
            acc_lo.append(lo); acc_hi.append(hi)
        lo, hi = np.mean(acc_lo), np.mean(acc_hi); pad = (hi - lo) * .12 + 1e-6
        return lo - pad, hi + pad
    def setup(self, t, extra=()):
        self.l, self.r, self.nv = self.view(t); self.lo, self.hi = self.yrange(t, extra); self.t = t
        self.sp = (self.px1 - self.px0) / self.nv
    def X(self, i): return self.px0 + (i - self.l + .5) * self.sp
    def Y(self, p): return self.py0 + (self.py1 - self.py0) * (1 - (p - self.lo) / (self.hi - self.lo))
    def P(self, y): return self.lo + (1 - (y - self.py0) / (self.py1 - self.py0)) * (self.hi - self.lo)
    # --- dibujo base ---
    def draw(self, fr, t, alpha=1.0, extra=(), dim=0.0):
        self.setup(t, extra); S = self.S; a = alpha
        glass(fr, self.x, self.y, self.w, self.h, 30, a, fill=PANEL)
        if a <= 0: return
        tau = self.tau(t); cs = S.at(tau); last = cs[-1] if cs else S.c[0]
        # cabecera
        hy = self.y + 46
        cv2.circle(fr, (int(self.x + 44), int(hy)), 17, GOLD if 'XAU' in self.sym else BLUE, -1, cv2.LINE_AA)
        text(fr, self.sym, 'black', 34, TXT, self.x + 74, hy + 12, 'l', a)
        sw = twidth(self.sym, 'black', 34)
        text(fr, f"· {self.tfl} · {self.desc}", 'med', 25, MUTE, self.x + 86 + sw, hy + 9, 'l', a)
        text(fr, 'EJEMPLO ILUSTRATIVO', 'mono', 18, DIM, self.x + self.w - 26, hy + 6, 'r', a, sp=2)
        o, h_, l_, c_ = last; cc = UP if c_ >= o else DN; xx = self.x + 30
        for lab, v in ((() if self.compact else (('O', o), ('H', h_), ('L', l_), ('C', c_)))):
            text(fr, lab, 'semi', 22, MUTE, xx, hy + 52, 'l', a); xx += twidth(lab, 'semi', 22) + 6
            s = fmt(v, S.dec); text(fr, s, 'semi', 22, cc, xx, hy + 52, 'l', a); xx += twidth(s, 'semi', 22) + 18
        ch = c_ - S.c[0][0]; s = '' if self.compact else (f"{'+' if ch >= 0 else ''}{fmt(ch, S.dec)}" + (f" ({ch / S.c[0][0] * 100:+.2f}%)" if abs(S.c[0][0]) > 1e-9 else ''))
        text(fr, s, 'semi', 22, UP if ch >= 0 else DN, xx + 4, hy + 52, 'l', a)
        # retícula + eje
        step = nice_step(self.hi - self.lo, 6); p = math.ceil(self.lo / step) * step
        def grid(o_):
            q = p
            while q < self.hi:
                y = int(self.Y(q)); cv2.line(o_, (int(self.px0), y), (int(self.px1), y), GRID, 1)
                q += step
            for i in range(int(self.l) - 1, int(self.r) + 2):
                if i % 12 == 0:
                    x = int(self.X(i));
                    if self.px0 < x < self.px1: cv2.line(o_, (x, int(self.py0)), (x, int(self.vy1)), GRID, 1)
            cv2.line(o_, (int(self.px1), int(self.y + 96)), (int(self.px1), int(self.vy1 + 54)), BORDER, 1)
            cv2.line(o_, (int(self.x + 4), int(self.vy1 + 6)), (int(self.x + self.w - 4), int(self.vy1 + 6)), BORDER, 1)
        ov(fr, a, grid)
        q = p
        while q < self.hi:
            y = self.Y(q)
            if y > self.py0 + 10: text(fr, fmt(q, S.dec), 'med', 22, MUTE, self.px1 + 14, y + 8, 'l', a)
            q += step
        for i in range(int(self.l) - 1, int(self.r) + 2):
            if i % 12 == 0 and i >= 0:
                x = self.X(i)
                if self.px0 + 30 < x < self.px1 - 30: text(fr, S.time(i), 'med', 21, MUTE, x, self.vy1 + (34 if self.compact else 40), 'c', a)
        # velas y volumen
        a0 = max(0, int(self.l) - 1); b0 = min(len(cs), int(self.r) + 2)
        bw = max(3, self.sp * .66); vmax = S.vol[max(0, a0):max(a0 + 1, b0)].max() + 1e-9
        def candles(o_):
            for i in range(a0, b0):
                o, h, l, c = cs[i]; x = self.X(i)
                if x < self.px0 - bw or x > self.px1: continue
                col = UP if c >= o else DN
                if dim > 0 and i < self.dim_before: col = tuple(int(lerp(v, 52, dim)) for v in col)
                cv2.line(o_, (int(round(x)), int(round(self.Y(h)))), (int(round(x)), int(round(self.Y(l)))), col, 2, cv2.LINE_AA)
                y0, y1 = sorted((self.Y(o), self.Y(c))); y1 = max(y1, y0 + 2)
                cv2.rectangle(o_, (int(round(x - bw / 2)), int(round(y0))), (int(round(x + bw / 2)), int(round(y1))), col, -1)
                vh = (self.vy1 - self.vy0) * S.vol[i] / vmax * (1 if i < len(cs) - 1 else clamp(tau - int(tau) + .1))
                vc = tuple(int(v * .38 + 8) for v in col)
                cv2.rectangle(o_, (int(round(x - bw / 2)), int(self.vy1 - vh)), (int(round(x + bw / 2)), int(self.vy1)), vc, -1)
        ov(fr, a, candles)
        self.dim_before = getattr(self, 'dim_before', 0)
        # línea de precio actual + etiqueta
        cy = self.Y(c_)
        if self.py0 < cy < self.py1:
            lib5.dline(fr, self.px0, cy, self.px1, cc, 1, 6, 6, a * .8)
            rrect(fr, self.px1 + 2, cy - 18, self.ax - 8, 36, 6, cc, a)
            text(fr, fmt(c_, S.dec), 'xb', 22, WHITE, self.px1 + 2 + (self.ax - 8) / 2, cy + 8, 'c', a)
        self.last = last; self.cs = cs; self.tau_now = tau
        return cs
    # --- herramientas de dibujo ---
    def hline(self, fr, p, col, label=None, alpha=1.0, x0=None, dash=True, th=2, tag=True):
        if alpha <= 0: return
        y = self.Y(p); x0 = self.px0 if x0 is None else max(self.px0, x0)
        if not (self.py0 - 2 < y < self.py1 + 2): return
        if dash: lib5.dline(fr, x0, y, self.px1, col, th, 12, 8, alpha)
        else: ov(fr, alpha, lambda o: cv2.line(o, (int(x0), int(y)), (int(self.px1), int(y)), col, th, cv2.LINE_AA))
        if tag:
            rrect(fr, self.px1 + 2, y - 17, self.ax - 8, 34, 6, col, alpha)
            text(fr, fmt(p, self.S.dec), 'xb', 21, WHITE, self.px1 + 2 + (self.ax - 8) / 2, y + 8, 'c', alpha)
        if label: pill(fr, label, self.px1 - 14, y - 26, col, WHITE, 22, alpha, 'xb', 'r', 14)
    def zone(self, fr, p0, p1, i0, i1, col, alpha=1.0, label=None, fill=.16):
        if alpha <= 0: return
        x0 = max(self.px0, self.X(i0) - self.sp / 2); x1 = min(self.px1, self.X(i1) + self.sp / 2) if i1 is not None else self.px1
        y0, y1 = sorted((self.Y(p0), self.Y(p1))); y0 = max(y0, self.py0); y1 = min(y1, self.py1)
        if x1 <= x0 or y1 <= y0: return
        ov(fr, alpha * fill, lambda o: cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), col, -1))
        ov(fr, alpha * .8, lambda o: cv2.rectangle(o, (int(x0), int(y0)), (int(x1), int(y1)), col, 1, cv2.LINE_AA))
        if label: text(fr, label, 'xb', 22, col, x0 + 12, y0 + 28, 'l', alpha)
    def position(self, fr, side, i0, entry, sl, tp, alpha=1.0, i1=None, qty_label=None, pnl=None, grow=1.0):
        """herramienta de posición larga/corta (caja verde objetivo + roja stop)"""
        if alpha <= 0: return
        x0 = self.X(i0) - self.sp / 2; xe = self.X(i1) + self.sp / 2 if i1 is not None else self.px1 - 10
        x1 = lerp(x0, xe, eo(grow)); x0 = max(x0, self.px0)
        ye, ys, yt = self.Y(entry), self.Y(sl), self.Y(tp)
        def box(o):
            cv2.rectangle(o, (int(x0), int(min(ye, yt))), (int(x1), int(max(ye, yt))), UP, -1)
            cv2.rectangle(o, (int(x0), int(min(ye, ys))), (int(x1), int(max(ye, ys))), DN, -1)
        ov(fr, alpha * .22, box)
        ov(fr, alpha, lambda o: cv2.line(o, (int(x0), int(ye)), (int(x1), int(ye)), (200, 200, 205), 2, cv2.LINE_AA))
        r = abs(tp - entry) / max(abs(entry - sl), 1e-9)
        cx = (x0 + x1) / 2; k = clamp(grow * 2 - 1) * alpha
        pill(fr, f"Objetivo {fmt(tp, self.S.dec)}", cx, yt + (-24 if tp > entry else 24), UP, WHITE, 21, k, 'xb', 'c', 14)
        pill(fr, f"Stop {fmt(sl, self.S.dec)}", cx, ys + (24 if sl < entry else -24), DN, WHITE, 21, k, 'xb', 'c', 14)
        lab = f"{'LARGO' if side == 'long' else 'CORTO'}" + (f" · {qty_label}" if qty_label else '') + f" · R:B 1:{r:.1f}".replace('.0', '')
        pill(fr, lab, cx, ye + (26 if side == 'long' else -26), (60, 60, 68), WHITE, 21, k, 'xb', 'c', 14)
        if pnl is not None:
            val, s = pnl; col = UP if val >= 0 else DN
            pill(fr, s, self.px1 - 16, ye, col, WHITE, 26, alpha, 'black', 'r', 18)
    def marker(self, fr, i, p, s, col, alpha=1.0, below=True, scale=1.0):
        if alpha <= 0: return
        x = self.X(i); y = self.Y(p); d = 1 if below else -1
        tip = y + d * 14; base = tip + d * 26
        pts = np.array([[x, tip], [x - 13, base], [x + 13, base]], np.int32)
        ov(fr, alpha, lambda o: cv2.fillPoly(o, [pts], col, cv2.LINE_AA))
        pill(fr, s, x, base + d * 30, col, WHITE, 24, alpha, 'black', 'c', 16, scale)
    def measure(self, fr, i0, p0, i1, p1, alpha=1.0, grow=1.0, unit=None, mult=1.0, dec=None):
        if alpha <= 0: return
        i1g = lerp(i0, i1, eo(grow)); p1g = lerp(p0, p1, eo(grow))
        x0, x1 = self.X(i0), self.X(i1g); y0, y1 = self.Y(p0), self.Y(p1g); col = UP if p1 >= p0 else DN
        ov(fr, alpha * .2, lambda o: cv2.rectangle(o, (int(x0), int(min(y0, y1))), (int(x1), int(max(y0, y1))), col, -1))
        def arr(o):
            cv2.arrowedLine(o, (int((x0 + x1) / 2), int(y0)), (int((x0 + x1) / 2), int(y1)), col, 3, cv2.LINE_AA, tipLength=.12 if abs(y1 - y0) > 40 else .3)
        ov(fr, alpha, arr)
        d = (p1g - p0) * mult; s = f"{'+' if d >= 0 else ''}{fmt(d, self.S.dec if dec is None else dec)}" + (f" {unit}" if unit else '')
        pill(fr, s, (x0 + x1) / 2, (y1 - 30) if p1 >= p0 else (y1 + 30), col, WHITE, 24, alpha * clamp(grow * 3), 'black')
    def cursor(self, fr, i, p, alpha=1.0):
        if alpha <= 0: return
        x, y = self.X(i), self.Y(p)
        lib5.dline(fr, self.px0, y, self.px1, (120, 120, 130), 1, 5, 5, alpha * .8)
        def v(o):
            for yy in range(int(self.py0), int(self.vy1), 10): cv2.line(o, (int(x), yy), (int(x), yy + 5), (120, 120, 130), 1)
        ov(fr, alpha * .8, v)
        rrect(fr, self.px1 + 2, y - 17, self.ax - 8, 34, 6, (70, 70, 78), alpha)
        text(fr, fmt(p, self.S.dec), 'xb', 21, WHITE, self.px1 + 2 + (self.ax - 8) / 2, y + 8, 'c', alpha)

# ---------- subtítulos (oscuro) ----------
PUN = '.,;:¿?¡!…"()'
def build_words(segs, maxw=900, size=74, maxwords=4):
    pages = []
    for s in segs:
        cols = {k.lower(): v for k, v in s['cols'].items()}
        ws = s['cap'].split(); L = [len(w) + 2 for w in ws]; tot = sum(L); d = s['t1'] - s['t0']; t = s['t0']; items = []
        for w, l in zip(ws, L):
            dt = d * l / tot; items.append({'w': w, 't0': t, 't1': t + dt, 'c': COL[cols.get(w.strip(PUN).lower())]}); t += dt
        cur = []; cw = 0
        for it in items:
            ww = twidth(it['w'], 'black', size) + 24
            if cur and (cw + ww > maxw * 2 or len(cur) >= maxwords or cur[-1]['w'][-1] in '.?…:'):
                pages.append(cur); cur = []; cw = 0
            cur.append(it); cw += ww
        if cur: pages.append(cur)
    for i, p in enumerate(pages):
        p_end = pages[i + 1][0]['t0'] if i + 1 < len(pages) else p[-1]['t1'] + .6
        for it in p: it['pend'] = min(p_end, p[-1]['t1'] + .5)
    return pages
def captions(fr, pages, t, y=1390, size=74, maxw=900):
    for p in pages:
        if not (p[0]['t0'] - .05 <= t < p[0]['pend']): continue
        rows = [[]]; cw = 0
        for it in p:
            ww = twidth(it['w'], 'black', size) + 22
            if rows[-1] and cw + ww > maxw: rows.append([]); cw = 0
            rows[-1].append((it, ww)); cw += ww
        lh = size * 1.2; y0 = y - (len(rows) - 1) * lh / 2
        for r, row in enumerate(rows):
            tw = sum(w for _, w in row) - 22; x = W / 2 - tw / 2
            for it, ww in row:
                if t < it['t0'] - .02: x += ww; continue
                age = t - it['t0']; sc = 0.72 + 0.28 * back(age / .16); a = clamp(age / .06)
                active = it['t0'] <= t < it['t1'] + .05; sz = size * sc; w0 = ww - 22
                cx = x + w0 / 2; by = y0 + r * lh + size * .36
                if active and it['c'] == WHITE:
                    pw, ph = w0 * sc + 28, size * 1.12 * sc
                    rrect(fr, cx - pw / 2, by - size * .82 * sc - 8, pw, ph, 18 * sc, WHITE, a)
                    text(fr, it['w'], 'black', sz, INK, cx, by, 'c', a)
                else:
                    m, asc = text_patch(it['w'], 'black', int(sz), (0, 0, 0))
                    k = cv2.GaussianBlur(cv2.dilate(m, np.ones((7, 7), np.uint8)), (0, 0), 4)
                    wpx = m.shape[1] - 4
                    blend_mask(fr, k, cx - wpx / 2 - 2, by - asc - 2 + 4, (0, 0, 0), a * .85)
                    text(fr, it['w'], 'black', sz, it['c'], cx, by, 'c', a)
                x += ww

# ---------- marca de agua y cabecera ----------
def brand(fr, y=1712, alpha=.92):
    lg = logo_patch(); tw = twidth('CaelumJournal', 'bold', 30); h, ww = lg.shape[:2]
    w = ww + 12 + tw + 40; x = W / 2 - w / 2
    rrect(fr, x, y - h / 2 - 8, w, h + 16, (h + 16) / 2, (236, 236, 239), alpha * .95)
    x0, y0 = int(x + 18), int(y - h / 2)
    roi = fr[y0:y0 + h, x0:x0 + ww].astype(np.float32); m = lg[..., 3:4] / 255 * alpha
    fr[y0:y0 + h, x0:x0 + ww] = (roi * (1 - m) + lg[..., :3] * m).astype(np.uint8)
    text(fr, 'CaelumJournal', 'bold', 30, INK, x0 + ww + 12, y + 11, 'l', alpha)
def header(fr, num, title, t, T):
    a = 1.0
    text(fr, f"LECCIÓN {num:02d}", 'mono', 24, MUTE, 60, 120, 'l', a, sp=3)
    text(fr, title, 'black', 56, TXT, 60, 196, 'l', a)
    tw = twidth(f"LECCIÓN {num:02d}", 'mono', 24, 3)
    pill(fr, 'TRADING DESDE CERO', 60 + tw + 26 + twidth('TRADING DESDE CERO', 'xb', 20) / 2 + 16, 111, (34, 34, 40), (190, 190, 198), 20, a, 'xb')
def progress(fr, t, T):
    cv2.rectangle(fr, (0, 0), (W, 8), (34, 34, 38), -1); cv2.rectangle(fr, (0, 0), (int(W * t / T), 8), (236, 236, 239), -1)

# ---------- tarjetas reutilizables ----------
def stat_card(fr, big, sub, col, a, y=560, scale=1.0, src=None):
    if a <= 0: return
    w, h = 900, 420; x = W / 2 - w / 2
    glass(fr, x, y, w, h, 36, a)
    text(fr, big, 'black', 150 * scale, col, W / 2, y + 220, 'c', a)
    text(fr, sub, 'semi', 36, TXT, W / 2, y + 300, 'c', a)
    if src: text(fr, src, 'med', 22, MUTE, W / 2, y + 360, 'c', a)
def eq_card(fr, lines, a, y=640, w=920):
    """lines: [(texto, color, tamaño, alpha_rel)]"""
    if a <= 0: return
    h = sum(l[2] * 1.5 for l in lines) + 70; x = W / 2 - w / 2
    glass(fr, x, y, w, h, 32, a)
    yy = y + 40
    for s, col, sz, ar in lines:
        yy += sz * 1.5; text(fr, s, 'black' if sz >= 48 else 'bold', sz, col, W / 2, yy - sz * .4, 'c', a * ar)
def dim(fr, a):
    if a > 0: cv2.addWeighted(fr, 1 - .55 * a, np.zeros_like(fr), 0, 0, fr)

def app_card(fr, a, t, y=360):
    """vista ilustrativa de la app (promo ligera)"""
    if a <= 0: return
    w, h = 900, 840; x = W / 2 - w / 2
    glass(fr, x, y, w, h, 40, a, fill=(18, 18, 21))
    lg = logo_patch(); lh, lw = lg.shape[:2]
    rrect(fr, x + 36, y + 34, lw + 24, lh + 16, 14, (236, 236, 239), a)
    y0 = int(y + 42); x0 = int(x + 48)
    roi = fr[y0:y0 + lh, x0:x0 + lw].astype(np.float32); m = lg[..., 3:4] / 255 * a
    fr[y0:y0 + lh, x0:x0 + lw] = (roi * (1 - m) + lg[..., :3] * m).astype(np.uint8)
    text(fr, 'CaelumJournal', 'black', 40, TXT, x + 60 + lw + 24, y + 82, 'l', a)
    text(fr, 'Vista de ejemplo', 'med', 22, MUTE, x + w - 36, y + 80, 'r', a)
    # puntaje
    cx, cy = x + 170, y + 290; k = eo(clamp((t) / 1.2))
    def ring(o):
        cv2.ellipse(o, (int(cx), int(cy)), (105, 105), -90, 0, 360, (40, 40, 46), 16, cv2.LINE_AA)
        cv2.ellipse(o, (int(cx), int(cy)), (105, 105), -90, 0, 360 * .82 * k, UP, 16, cv2.LINE_AA)
    ov(fr, a, ring)
    text(fr, f"{int(82 * k)}", 'black', 76, TXT, cx, cy + 26, 'c', a)
    text(fr, 'Caelum Score', 'semi', 24, MUTE, cx, cy + 150, 'c', a)
    # curva de capital
    gx0, gy0, gw, gh = x + 330, y + 170, 530, 240
    rng = np.random.default_rng(4); e = np.cumsum(rng.normal(.35, 1, 40)); e = (e - e.min()) / (e.max() - e.min())
    n = max(2, int(len(e) * k)); pts = np.array([[gx0 + i / (len(e) - 1) * gw, gy0 + gh - e[i] * gh] for i in range(n)], np.int32)
    ov(fr, a, lambda o: cv2.polylines(o, [pts], False, UP, 4, cv2.LINE_AA))
    text(fr, 'Curva de capital', 'semi', 22, MUTE, gx0, gy0 - 14, 'l', a)
    # métricas
    mets = [('Trades', '37', TXT), ('Win rate', '54%', TXT), ('R promedio', '+0.8R', UP), ('Regla rota', '3', DN)]
    for j, (lab, v, c) in enumerate(mets):
        mx = x + 36 + j * 212; my = y + 480
        rrect(fr, mx, my, 196, 130, 20, (26, 26, 30), a)
        text(fr, lab, 'semi', 22, MUTE, mx + 98, my + 42, 'c', a); text(fr, v, 'black', 44, c, mx + 98, my + 102, 'c', a * clamp(k * 1.5))
    # trades recientes
    rows = [('XAUUSD', 'LARGO', '+2.0R', UP), ('NAS100', 'CORTO', '-1.0R', DN)]
    for j, (s1, s2, s3, c) in enumerate(rows):
        ry = y + 660 + j * 70
        rrect(fr, x + 36, ry, w - 72, 58, 14, (26, 26, 30), a)
        text(fr, s1, 'bold', 26, TXT, x + 60, ry + 38, 'l', a); text(fr, s2, 'semi', 24, MUTE, x + 300, ry + 38, 'l', a)
        text(fr, s3, 'black', 28, c, x + w - 60, ry + 38, 'r', a)

# ---------- render ----------
def render(name, T, scene_fn, cam, pages, out, frames=None, num=1, title=''):
    import subprocess, multiprocessing as mp
    BGI = make_bg()
    def frame(i):
        t = i / FPS; fr = BGI.copy()
        scene_fn(fr, t)
        fr = cam.apply(fr, t)
        header(fr, num, title, t, T)
        captions(fr, pages, t)
        brand(fr); progress(fr, t, T)
        return fr
    if frames is not None:
        for t in frames: Image.fromarray(frame(int(t * FPS))).save(f'{out}_{t:05.1f}.png')
        return
    n = int(T * FPS); lib5._FRAME = frame
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with mp.get_context('fork').Pool(mp.cpu_count()) as pool:
        for fr in pool.imap(lib5._call, range(n), chunksize=8): p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

def mux(video, mix, out):
    import subprocess
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', out], check=True)

# ---------- utilidades de tiempo por segmento ----------
class TL:
    def __init__(self, name):
        tl = json.load(open(f'tl_{name}.json')); self.T = tl['T']; self.segs = tl['segs']
        self.S = {s['id']: (s['t0'], s['t1']) for s in tl['segs']}
    def a(self, sid, f=0.): t0, t1 = self.S[sid]; return t0 + f * (t1 - t0)
    def U(self, t, sid, a=0., b=1.):
        t0, t1 = self.S[sid]; d = t1 - t0; return clamp((t - (t0 + a * d)) / max((b - a) * d, 1e-3))
def fade(t, a, b, k=.3): return clamp((t - a + .01) / k) * (1 - ss((t - b) / k))

def rows_card(fr, a, t, t0, title, rows, y=440, rh=112, src=None, vw=None, stagger=.35, hl=()):
    """tarjeta con filas (etiqueta, valor, color_valor) que aparecen en cascada"""
    if a <= 0: return
    h = 110 + len(rows) * rh + (60 if src else 20); glass(fr, 70, y, 940, h, 36, a)
    text(fr, title, 'mono', 24, MUTE, W / 2, y + 70, 'c', a, sp=2)
    for j, row in enumerate(rows):
        l, v, c = row[:3]; k = clamp((t - t0 - .3 - j * stagger) / .25) * a
        yy = y + 110 + j * rh
        rrect(fr, 110, yy, 860, rh - 16, 18, (30, 40, 70) if j in hl else (28, 28, 33), k)
        sz = 30 if twidth(l, 'bold', 30) < (vw or 560) else 25
        text(fr, l, 'bold', sz, TXT, 140, yy + (rh - 16) / 2 + 11, 'l', k)
        text(fr, v, 'black', 42, c, 940, yy + (rh - 16) / 2 + 15, 'r', k)
    if src: text(fr, src, 'med', 22, MUTE, W / 2, y + h - 30, 'c', a)
def two_col(fr, a, t, t0, left, right, y=470, lc=BLUE, rc=GOLD):
    """comparación en 2 columnas: left/right = (titulo, [líneas])"""
    if a <= 0: return
    for j, (col, (tt, lines), cc) in enumerate(((0, left, lc), (1, right, rc))):
        k = clamp((t - t0 - j * .5) / .3) * a; x = 70 + j * 480
        h = 150 + len(lines) * 74; glass(fr, x, y, 460, h, 32, k)
        pill(fr, tt, x + 230, y + 70, cc, INK if cc == GOLD else WHITE, 34, k, 'black', 'c', 26)
        for q, ln in enumerate(lines):
            kk = clamp((t - t0 - j * .5 - .3 - q * .25) / .25) * k
            text(fr, ln, 'bold', 30, TXT, x + 230, y + 170 + q * 74, 'c', kk)
