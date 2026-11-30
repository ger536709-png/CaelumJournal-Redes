import numpy as np, cv2, math, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
T_END = 38.0
NF = int(T_END * FPS)
FH = '/home/claude/fonts/PatrickHand-Regular.ttf'
FB = '/home/claude/fonts/CaveatBrush-Regular.ttf'
FSI = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Italic.ttf'
FMONO = '/usr/share/fonts/truetype/google-fonts/ofl/anonymouspro/AnonymousPro-Bold.ttf'
FSANS = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'

BG = (11, 11, 12)
WHITE = (232, 232, 234)
GRAY = (150, 150, 154)
RED = (229, 72, 77)
GREEN = (52, 199, 120)
BLUE = (92, 150, 255)

Fy = 1420
LOAD_T = [4.0, 6.6, 9.2, 11.8, 14.4]
FALL0, LAND = 0.5, 1.3
REL_T = [19.4, 21.0, 22.6, 24.2, 25.8]
OFFS = [(70, 62, 50), (155, 60, 52), (40, 125, 56), (125, 135, 60), (210, 105, 64)]
LABELS = ['revenge trade.', 'mover el stop.', 'sobreoperar.', 'operar sin plan.', 'el FOMO.']
CHECKS = ['aceptaste la pérdida.', 'respetaste el stop.', 'máximo 2 trades al día.',
          'esperaste tu setup.', 'anotaste cada trade.']
DD = [0, -0.8, -1.9, -3.1, -4.2, -5.4]


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def mixc(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def land_t(i):
    return LOAD_T[i] + LAND


def wval(t):
    w = sum(ss((t - land_t(i)) / 0.7) for i in range(5))
    w -= sum(ss((t - REL_T[j] - 0.5) / 0.9) for j in range(5))
    return w


def theta(t):
    return ss((t - 3.5) / 1.6) * 0.26 * (1 - ss((t - 27.0) / 2.6))


def Fx_of(t):
    return 420 + 380 * ss((t - 28.2) / 3.0)


# ---------- precomputed state (integrated over time)
def build_state():
    sc = np.zeros(NF); ph = np.zeros(NF)
    s = 0.0; p = 0.0
    for f in range(NF):
        t = f / FPS
        w = wval(t)
        v = 150 * (1 - 0.16 * w) if t < 28.3 else 0
        freq = 1.5 - 0.2 * w if t < 31.2 else 1.2
        s += v / FPS; p += 2 * math.pi * freq / FPS
        sc[f] = s; ph[f] = p
    return sc, ph


SCROLL, PHASE = build_state()

# ---------- background / textures
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.62) / (H * 0.62))
    k = np.clip(1 - d, 0, 1) ** 1.3
    base = np.array(BG, np.float32)[None, None, :]
    img = base * 0.55 + base * 0.75 * k[..., None] + np.array([2, 2, 3], np.float32) * k[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


BGIMG = make_bg()
rng = np.random.RandomState(7)
GRAIN = [(rng.randn(H, W) * 3.2).astype(np.int16) for _ in range(6)]


def make_glow(R=420):
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    return np.exp(-(xx ** 2 + yy ** 2) / (2 * (R * 0.33) ** 2))


GLOW = make_glow()

# ---------- text
_tc = {}
def text_mask(txt, font, size, spacing=0, var=None):
    key = (txt, font, size, spacing, var)
    if key in _tc:
        return _tc[key]
    f = ImageFont.truetype(font, size)
    if var:
        try:
            f.set_variation_by_axes(list(var))
        except Exception:
            pass
    if spacing:
        wd = sum(f.getlength(c) + spacing for c in txt)
    else:
        wd = f.getlength(txt)
    img = Image.new('L', (int(wd) + 40, int(size * 1.6) + 20), 0)
    d = ImageDraw.Draw(img)
    if spacing:
        x = 20
        for c in txt:
            d.text((x, 10), c, font=f, fill=255); x += f.getlength(c) + spacing
    else:
        d.text((20, 10), txt, font=f, fill=255)
    a = np.array(img)
    _tc[key] = a
    return a


def blit_mask(fr, m, x, y, color, alpha=1.0, reveal=1.0):
    if alpha <= 0.003 or reveal <= 0:
        return
    h, w = m.shape
    if reveal < 1:
        m = m.astype(np.float32)
        edge = 60
        cols = np.arange(w, dtype=np.float32)
        lim = reveal * (w + edge)
        m = m * np.clip((lim - cols) / edge, 0, 1)[None, :]
    x0, y0 = int(x), int(y)
    xa, ya = max(x0, 0), max(y0, 0)
    xb, yb = min(x0 + w, W), min(y0 + h, H)
    if xb <= xa or yb <= ya:
        return
    sub = m[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)[..., None] / 255.0 * alpha
    reg = fr[ya:yb, xa:xb].astype(np.float32)
    col = np.array(color, np.float32)[None, None, :]
    fr[ya:yb, xa:xb] = (reg * (1 - sub) + col * sub).astype(np.uint8)


def text(fr, txt, font, size, color, cx=None, x=None, y=0, alpha=1.0, reveal=1.0, spacing=0, var=None):
    m = text_mask(txt, font, size, spacing, var)
    w = m.shape[1]
    px = (cx - w / 2) if cx is not None else x - 20
    blit_mask(fr, m, px, y - 10, color, alpha, reveal)


# ---------- drawing helpers
def jit(seed, n, amp):
    r = np.random.RandomState(seed)
    return (r.rand(n, 2) - 0.5) * 2 * amp


def line(fr, p, q, col, th=8, round_caps=True):
    cv2.line(fr, (int(p[0] * 16), int(p[1] * 16)), (int(q[0] * 16), int(q[1] * 16)),
             tuple(int(c) for c in col), th, cv2.LINE_AA, 4)
    if round_caps and th > 3:
        for a in (p, q):
            cv2.circle(fr, (int(a[0] * 16), int(a[1] * 16)), max(th // 2, 1),
                       tuple(int(c) for c in col), -1, cv2.LINE_AA, 4)


def circle(fr, c, r, col, thick=-1):
    cv2.circle(fr, (int(c[0] * 16), int(c[1] * 16)), int(r), tuple(int(v) for v in col), thick, cv2.LINE_AA, 4) if False else \
        cv2.circle(fr, (int(round(c[0])), int(round(c[1]))), int(r), tuple(int(v) for v in col), thick, cv2.LINE_AA)


def poly(fr, pts, col, thick=3, closed=True, fill=None):
    arr = np.array([[int(p[0] * 16), int(p[1] * 16)] for p in pts], np.int32)
    if fill is not None:
        cv2.fillPoly(fr, [arr], tuple(int(c) for c in fill), cv2.LINE_AA, 4)
    if thick > 0:
        cv2.polylines(fr, [arr], closed, tuple(int(c) for c in col), thick, cv2.LINE_AA, 4)


def ik(H0, P, a, b, fwd=1):
    dx, dy = P[0] - H0[0], P[1] - H0[1]
    d = math.hypot(dx, dy)
    d = min(max(d, 1e-3), a + b - 0.5)
    ang = math.atan2(dy, dx)
    cosA = (a * a + d * d - b * b) / (2 * a * d)
    A = math.acos(max(-1, min(1, cosA)))
    k1 = (H0[0] + a * math.cos(ang + fwd * A), H0[1] + a * math.sin(ang + fwd * A))
    k2 = (H0[0] + a * math.cos(ang - fwd * A), H0[1] + a * math.sin(ang - fwd * A))
    return k1, k2


# ---------- stones
def stone_shape(k):
    r = np.random.RandomState(100 + k)
    n = 10
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False) + r.rand(n) * 0.3
    rad = 0.86 + r.rand(n) * 0.22
    pts = np.stack([np.cos(ang) * rad, np.sin(ang) * rad], 1)
    cr = []
    for _ in range(3):
        a = r.rand() * 6.28; b = a + 0.7 + r.rand()
        cr.append(((math.cos(a) * 0.15, math.sin(a) * 0.15), (math.cos(b) * 0.6, math.sin(b) * 0.6)))
    return pts, cr


SHAPES = [stone_shape(k) for k in range(5)]


def draw_stone(fr, k, c, rad, ang, fnum, tint=0.0, alpha=1.0):
    pts, cr = SHAPES[k]
    j = jit(fnum // 3 * 7 + k, len(pts), 1.6)
    ca, sa = math.cos(ang), math.sin(ang)
    P = []
    for (px, py), (jx, jy) in zip(pts, j):
        x = px * rad + jx; y = py * rad + jy
        P.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca))
    fill = mixc((26, 26, 29), (60, 22, 26), tint)
    line_c = mixc((205, 205, 208), RED, tint * 0.55)
    poly(fr, P, line_c, 4, True, fill)
    for (a, b) in cr:
        A = (c[0] + (a[0] * rad) * ca - (a[1] * rad) * sa, c[1] + (a[0] * rad) * sa + (a[1] * rad) * ca)
        B = (c[0] + (b[0] * rad) * ca - (b[1] * rad) * sa, c[1] + (b[0] * rad) * sa + (b[1] * rad) * ca)
        line(fr, A, B, mixc((120, 120, 124), RED, 0.5 + tint * 0.5), 2, False)


# ---------- figure
def figure(fr, t, f, w, th, Fx, glow_col, glow_a, body_col, stride, raise_k, fn):
    ph = PHASE[f]
    gy = lambda x: Fy - math.tan(th) * (x - Fx)
    phi = 0.05 + 0.085 * w
    bob = (3 + 3 * (1 - w / 6)) * abs(math.sin(ph)) * stride
    hip = (Fx, gy(Fx) - 112 + 4 * w + bob)
    u = (math.sin(phi), -math.cos(phi))
    r = (-math.cos(phi), -math.sin(phi))
    S = (hip[0] + u[0] * 125, hip[1] + u[1] * 125)
    psi = phi + 0.06 + 0.05 * w
    head = (S[0] + math.sin(psi) * 78, S[1] - math.cos(psi) * 78)
    A = 62 - 6 * w; L = 34 - 3 * w
    J = jit(fn // 3, 12, 1.1)
    far = tuple(c * 0.62 for c in body_col)
    legs = []
    for s_i, s in enumerate((1, -1)):
        pl = ph + (0 if s == 1 else math.pi)
        fx = Fx + (-12 if s == 1 else 12) + A * math.sin(pl) * stride
        fy = gy(fx) - L * max(0, math.cos(pl)) * stride
        kn = ik(hip, (fx, fy), 66, 66, 1)[0]
        legs.append((kn, (fx, fy), s))
    # glow
    if glow_a > 0.01:
        cx, cy = int((hip[0] + S[0]) / 2), int((hip[1] + S[1]) / 2)
        R = GLOW.shape[0] // 2
        x0, y0 = cx - R, cy - R
        xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + 2 * R, W), min(y0 + 2 * R, H)
        g = GLOW[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * glow_a
        reg = fr[ya:yb, xa:xb].astype(np.float32)
        fr[ya:yb, xa:xb] = np.clip(reg + g * np.array(glow_col, np.float32), 0, 255).astype(np.uint8)
    # far leg then torso etc.
    kn, ft, _ = legs[1]
    line(fr, hip, kn, far, 9); line(fr, kn, ft, far, 9)
    # far arm
    cw = ss(w * 2)
    def arm(side):
        sw = math.sin(ph + (0 if side == 0 else math.pi)) * 40 * stride
        hand_free = (S[0] + sw, S[1] + 98)
        hand_load = (S[0] + r[0] * 40 - u[0] * 28 + side * 8, S[1] + r[1] * 40 - u[1] * 28 + 10 * side)
        hand_up = (S[0] + 55, S[1] - 105)
        hd = (hand_free[0] * (1 - cw) + hand_load[0] * cw, hand_free[1] * (1 - cw) + hand_load[1] * cw)
        if side == 0:
            hd = (hd[0] * (1 - raise_k) + hand_up[0] * raise_k, hd[1] * (1 - raise_k) + hand_up[1] * raise_k)
        el = ik(S, hd, 54, 54, -1)[0] if side == 0 else ik(S, hd, 54, 54, -1)[0]
        return el, hd
    el1, h1 = arm(1)
    line(fr, S, el1, far, 8); line(fr, el1, h1, far, 8)
    # straps
    if w > 0.05:
        line(fr, (S[0] + r[0] * 4, S[1] + r[1] * 4), (hip[0] + u[0] * 70 + r[0] * 66, hip[1] + u[1] * 70 + r[1] * 66),
             mixc((90, 90, 94), RED, 0.4), 4, False)
    line(fr, hip, S, body_col, 10)
    kn, ft, _ = legs[0]
    line(fr, hip, kn, body_col, 10); line(fr, kn, ft, body_col, 10)
    el0, h0 = arm(0)
    line(fr, S, el0, body_col, 9); line(fr, el0, h0, body_col, 9)
    neck = (S[0] + math.sin(psi) * 34, S[1] - math.cos(psi) * 34)
    line(fr, S, neck, body_col, 8)
    circle(fr, head, 38, mixc((170, 170, 174), body_col, 0.6), -1)
    return hip, u, r, S


# ---------- scene
def ground(fr, t, f, th, Fx, fn):
    gy = lambda x: Fy - math.tan(th) * (x - Fx)
    xs = np.arange(-30, W + 40, 24)
    j = jit(fn // 4 + 3, len(xs), 1.4)
    pts = [(x + jx, gy(x) + jy) for x, (jx, jy) in zip(xs, j)]
    poly(fr, pts, (225, 225, 228), 5, False)
    sc = SCROLL[f]
    rr = np.random.RandomState(11)
    base = rr.rand(16) * 1500
    for i, s in enumerate(base):
        x = ((s - sc) % 1500) - 150
        if x < -20 or x > W + 20:
            continue
        y = gy(x)
        if i % 3 == 0:
            for dx, h in ((-5, 14), (0, 20), (6, 12)):
                line(fr, (x, y - 2), (x + dx * 0.6, y - h), (150, 150, 154), 2, False)
        else:
            line(fr, (x, y + 22), (x + 14 + (i % 4) * 5, y + 22), (70, 70, 74), 2, False)


def shake_off(t):
    s = 0.0
    for i in range(5):
        d = t - land_t(i)
        if 0 <= d < 0.5:
            s += (9 + i) * math.exp(-d / 0.12) * math.sin(d * 75)
    d = t - 31.5
    if 0 <= d < 0.4:
        s += 4 * math.exp(-d / 0.1) * math.sin(d * 70)
    return s


def draw_scene(t, f):
    fn = f
    fr = BGIMG.copy()
    w = wval(t)
    th = theta(t)
    Fx = Fx_of(t)
    wn = min(max(w / 5, 0), 1)
    stride = 1 - ss((t - 31.0) / 0.6)
    raise_k = ss((t - 31.8) / 0.6)
    gdone = ss((t - 26.6) / 2.0)
    body = mixc(mixc((225, 225, 228), RED, wn * 0.9), (225, 240, 230), gdone)
    glow_col = RED if w > 0.3 or t < 26 else GREEN
    glow_a = 0.0
    if t < 26.5:
        glow_a = 0.55 * wn ** 1.4
    gl_green = ss((t - 29.0) / 1.5) * (1 - ss((t - 33.0) / 1.0)) * 0.45
    ground(fr, t, f, th, Fx, fn)
    gy = lambda x: Fy - math.tan(th) * (x - Fx)

    # compute hip frame early (needed for stones) — draw figure after stones
    phi = 0.05 + 0.085 * w
    bob = (3 + 3 * (1 - w / 6)) * abs(math.sin(PHASE[f])) * stride
    hip0 = (Fx, gy(Fx) - 112 + 4 * w + bob)
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))

    # flag
    fk = ss((t - 27.3) / 0.9)
    if fk > 0.01:
        fx = 905; base = gy(fx); top = base - 360 * fk
        line(fr, (fx, base), (fx, top), (230, 230, 232), 6)
        if fk > 0.7:
            q = ss((fk - 0.7) / 0.3)
            wave = [(fx + 6 + i * 26 * q, top + 8 + math.sin(t * 4 + i * 0.8) * 5 * (i / 6.0) + i * 2.0) for i in range(7)]
            bot = [(p[0], p[1] + 96 * q) for p in reversed(wave)]
            poly(fr, wave + bot, (230, 230, 232), 3, True, GREEN)
            text(fr, 'fondeada', FH, 28, (8, 30, 18), x=fx + 24, y=top + 38, alpha=q)

    # stones (behind figure)
    for k in range(5):
        c_land = land_t(k)
        t_rel = REL_T[4 - k]
        tl0 = LOAD_T[k] + FALL0
        rad = OFFS[k][2]
        tint = min(1.0, wn + 0.2)
        cl = (hip0[0] + u[0] * OFFS[k][0] + r[0] * OFFS[k][1], hip0[1] + u[1] * OFFS[k][0] + r[1] * OFFS[k][1])
        ang = 0.15 * k + math.sin(t * 2 + k) * 0.02
        if tl0 <= t < c_land:
            e = ((t - tl0) / (c_land - tl0)) ** 2
            start = (cl[0], 700)
            p = (cl[0], start[1] + (cl[1] - start[1]) * e)
            draw_stone(fr, k, p, rad, ang + (1 - e) * 1.2, fn, tint)
        elif c_land <= t < t_rel:
            draw_stone(fr, k, cl, rad, ang, fn, tint)
        elif t >= t_rel:
            tau = t - t_rel
            if tau < 0.45:
                e = (tau / 0.45) ** 2
                xg = cl[0]
                gp = (xg + (-math.sin(th)) * rad, gy(xg) + (-math.cos(th)) * rad)
                p = (cl[0] + (gp[0] - cl[0]) * e, cl[1] + (gp[1] - cl[1]) * e)
                draw_stone(fr, k, p, rad, ang + e * 0.8, fn, tint)
            else:
                tt = tau - 0.45
                xg0 = cl[0]
                dist = 90 * tt + 520 * tt * tt
                xg = xg0 - dist
                if xg > -rad * 2:
                    gp = (xg + (-math.sin(th)) * rad, gy(xg) + (-math.cos(th)) * rad)
                    draw_stone(fr, k, gp, rad, ang + 0.8 - dist / rad, fn, tint)

    figure(fr, t, f, w, th, Fx, glow_col, glow_a, body, stride, raise_k, fn)
    if gl_green > 0.01:
        cx, cy = int(Fx), int(gy(Fx) - 200)
        R = GLOW.shape[0] // 2
        x0, y0 = cx - R, cy - R
        xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + 2 * R, W), min(y0 + 2 * R, H)
        g = GLOW[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * gl_green
        reg = fr[ya:yb, xa:xb].astype(np.float32)
        fr[ya:yb, xa:xb] = np.clip(reg + g * np.array(GREEN, np.float32), 0, 255).astype(np.uint8)

    # counter
    ddv = float(np.interp(w, range(6), DD))
    ccol = mixc(mixc(WHITE, RED, wn), GREEN, gdone)
    s = '0%' if abs(ddv) < 0.05 else ('%.1f%%' % ddv).replace('-', '-')
    text(fr, 'drawdown: ' + s, FH, 80, ccol, cx=W / 2, y=150, alpha=min(1, t / 0.4))

    # hook
    if t < 3.9:
        al = 1 - ss((t - 3.2) / 0.6)
        lines = [('nadie quema', WHITE, FB), ('una cuenta', WHITE, FB), ('de golpe.', RED, FB)]
        for i, (tx, col, fo) in enumerate(lines):
            rv = ss((t - 0.25 - i * 0.7) / 0.75)
            text(fr, tx, fo, 150, col, cx=W / 2, y=360 + i * 170, alpha=al, reveal=rv)
    # falling-stone labels
    for k in range(5):
        a0 = LOAD_T[k]
        d = t - a0
        if 0 <= d < 1.9:
            al = ss(d / 0.35) * (1 - ss((d - 1.45) / 0.4))
            col = mixc(WHITE, RED, ss((d - 0.4) / 0.3))
            text(fr, LABELS[k], FH, 74, col, cx=W / 2, y=560 - 14 * (1 - ss(d / 0.35)), alpha=al)
    # beat lines
    if 16.5 <= t < 19.2:
        al = ss((t - 16.5) / 0.5) * (1 - ss((t - 18.7) / 0.5))
        text(fr, 'y aun así seguías subiendo.', FH, 70, GRAY if False else (190, 190, 194), cx=W / 2, y=700, alpha=al)
    # checklist
    for j in range(5):
        d = t - (REL_T[j] + 0.45)
        if d >= 0:
            al = ss(d / 0.4) * (1 - ss((t - 33.0) / 0.6))
            yy = 300 + j * 82 - 10 * (1 - ss(d / 0.4))
            ck = ss(d / 0.3)
            p1 = (70, yy + 40); p2 = (84, yy + 56); p3 = (112, yy + 22)
            col = tuple(int(c * al) for c in GREEN)
            if ck > 0.05:
                line(fr, p1, p2, col, 6); line(fr, p2, p3, col, 6)
            text(fr, CHECKS[j], FH, 58, WHITE, x=140, y=yy, alpha=al)
    # closing lines
    if t >= 30.6:
        al = 1 - ss((t - 33.6) / 0.5)
        text(fr, 'no te faltaba estrategia.', FH, 76, WHITE, cx=W / 2, y=800, alpha=ss((t - 30.6) / 0.6) * al)
        text(fr, 'te sobraban malas decisiones.', FB, 96, RED, cx=W / 2, y=900, alpha=ss((t - 31.8) / 0.6) * al)
    # brand caption
    text(fr, 'CAELUMJOURNAL', FMONO, 26, (255, 255, 255), cx=W / 2, y=1830, alpha=0.32 * (1 - ss((t - 33.6) / 0.5)), spacing=9)

    # shake
    sh = shake_off(t)
    if abs(sh) > 0.3:
        M = np.float32([[1, 0, 0], [0, 1, sh]])
        fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return fr


# ---------- end card
def chrome_c(S=520):
    sc = 3
    N = S * sc
    img = Image.new('L', (N, N), 0)
    d = ImageDraw.Draw(img)
    cx = cy = N / 2
    a0, a1 = math.radians(38), math.radians(322)
    steps = 500
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        tt = i / steps
        Rv = N * 0.34 * (1 + 0.035 * math.sin(a * 2 + 0.6))
        T = N * 0.085 * (0.55 + 0.75 * math.sin(math.pi * tt) ** 0.6 + 0.12 * math.sin(a * 3))
        x = cx + Rv * math.cos(a); y = cy + Rv * math.sin(a)
        d.ellipse((x - T, y - T, x + T, y + T), fill=255)
    m = np.array(img.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255
    hgt = cv2.GaussianBlur(m, (0, 0), S * 0.028)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    k = 14.0
    nx, ny = -gx * k, -gy * k
    nz = np.ones_like(nx)
    ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx /= ln; ny /= ln
    band = 0.5 + 0.5 * np.sin(4.2 * ny + 2.0 * nx + 0.4)
    chrome = 0.12 + 0.88 * band ** 1.6
    spec = np.exp(-((nx + 0.35) ** 2 + (ny + 0.45) ** 2) * 18) * 0.9
    rim = np.clip(1 - hgt * 1.6, 0, 1) * 0.0
    val = np.clip(chrome * 215 + spec * 60, 0, 255)
    rgb = np.stack([val * 0.97, val * 0.99, val * 1.03], -1)
    rgba = np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)
    return rgba


_LOGO = None


def draw_endcard(t):
    global _LOGO
    if _LOGO is None:
        _LOGO = chrome_c(520)
    t0 = t - 34.2
    fr = BGIMG.copy()
    a = ss(t0 / 0.7) * (1 - ss((t - 37.5) / 0.5))
    ys = 6 * (1 - ss(t0 / 1.0))
    # logo
    lg = _LOGO.astype(np.float32)
    h, w, _ = lg.shape
    x0 = int(W / 2 - w / 2); y0 = int(640 + ys * 4)
    reg = fr[y0:y0 + h, x0:x0 + w].astype(np.float32)
    al = lg[..., 3:4] / 255 * a
    fr[y0:y0 + h, x0:x0 + w] = (reg * (1 - al) + lg[..., :3] * al).astype(np.uint8)
    # wordmark
    text(fr, 'CaelumJournal', FSANS, 108, (240, 240, 242), cx=W / 2, y=1210 + ys, alpha=a, var=(14, 560))
    text(fr, 'TU DIARIO DE TRADING', FMONO, 30, GRAY, cx=W / 2, y=1350, alpha=a * ss((t0 - 0.5) / 0.6), spacing=10)
    text(fr, 'anota cada trade. suelta lo que pesa.', FSI, 58, (200, 200, 204), cx=W / 2, y=1450, alpha=a * ss((t0 - 1.1) / 0.7))
    return fr


def draw(t, f):
    if t >= 34.2:
        fr = draw_endcard(t)
    else:
        fr = draw_scene(t, f)
        if t > 33.6:
            k = 1 - ss((t - 33.6) / 0.6)
            fr = (fr.astype(np.float32) * k).astype(np.uint8)
    g = GRAIN[f % 6]
    out = np.clip(fr.astype(np.int16) + g[..., None], 0, 255).astype(np.uint8)
    return out


def render(i):
    SC = [(0, 16.5), (16.5, 27.0), (27.0, 34.2), (34.2, 38.0)]
    a, b = SC[i]
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    tmp = f'/home/claude/work/scene{i}.tmp.mp4'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30',
           '-r', str(FPS), '-f', 'mp4', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(draw(f / FPS, f).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, f'/home/claude/work/scene{i}.mp4')
    print('scene', i, 'rc', rc)


if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        ts = [float(x) for x in sys.argv[2:]]
        for t in ts:
            f = int(round(t * FPS))
            Image.fromarray(draw(t, f)).save(f'/home/claude/work/test_{t:05.2f}.png')
    else:
        render(int(sys.argv[2]))
