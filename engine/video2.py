import numpy as np, cv2, math, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/work')
import video as V
from video import (W, H, FPS, ss, mixc, wval, theta, Fx_of, land_t, LOAD_T, REL_T, FALL0, LAND,
                   SCROLL, PHASE, ik, line, poly, jit, text, text_mask, DD, LABELS, CHECKS)

FBLK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FBLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FSEMI = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
FMED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
FMONO = V.FMONO

INK = (17, 17, 19)
RED = (230, 57, 64)
GREEN = (20, 168, 98)
MUTE = (122, 122, 130)
K = 1.28
FY = 1500
END = 34.2

# ---------------- background
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = yy / H
    top = np.array([247, 247, 249], np.float32); bot = np.array([221, 222, 227], np.float32)
    img = top[None, None, :] * (1 - t[..., None]) + bot[None, None, :] * t[..., None]
    d = np.hypot((xx - W * 0.5) / (W * 0.7), (yy - H * 0.22) / (H * 0.4))
    img += (np.clip(1 - d, 0, 1) ** 1.6)[..., None] * 8
    return np.clip(img, 0, 255).astype(np.uint8)


BG2 = make_bg()
rng = np.random.RandomState(5)
GR = [(rng.randn(H, W) * 1.1).astype(np.int16) for _ in range(4)]

# ---------------- chrome sprites
def shade(m, red=0.0, sigma_f=0.04, contrast=2.3, fq=1.0):
    S = m.shape[0]
    sg = S * sigma_f
    hgt = cv2.GaussianBlur(m, (0, 0), sg)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    nx, ny = -gx * sg, -gy * sg
    ln = np.sqrt(nx ** 2 + ny ** 2 + 1); nx /= ln; ny /= ln
    band = 0.5 + 0.5 * np.sin(fq * (4.4 * ny + 2.2 * nx) + 0.5)
    ch = 0.05 + 0.95 * band ** contrast
    spec = np.exp(-((nx + 0.35) ** 2 + (ny + 0.45) ** 2) * 16) * 0.9
    val = np.clip(ch * 205 + spec * 70, 0, 255)
    r = val * (1 + red * 0.25) + red * 30
    g = val * (1 - red * 0.55)
    b = val * (1 - red * 0.5) * 1.0 + (1 - red) * 4
    rgb = np.stack([r, g, b], -1)
    return np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)


def c_mask(S, a0=38, a1=322, seed=0):
    sc = 3; N = S * sc
    img = Image.new('L', (N, N), 0); d = ImageDraw.Draw(img)
    cx = cy = N / 2
    a0r, a1r = math.radians(a0), math.radians(a1)
    for i in range(521):
        a = a0r + (a1r - a0r) * i / 520; tt = i / 520
        Rv = N * 0.33 * (1 + 0.035 * math.sin(a * 2 + 0.6 + seed))
        T = N * 0.085 * (0.55 + 0.75 * math.sin(math.pi * tt) ** 0.6 + 0.12 * math.sin(a * 3 + seed))
        x = cx + Rv * math.cos(a); y = cy + Rv * math.sin(a)
        d.ellipse((x - T, y - T, x + T, y + T), fill=255)
    return np.array(img.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255


def pebble_mask(k, rad):
    S = int(rad * 2.5); sc = 3
    r = np.random.RandomState(100 + k)
    n = 9
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False) + r.rand(n) * 0.3
    rr = 0.84 + r.rand(n) * 0.2
    pts = [(S * sc / 2 + math.cos(a) * q * rad * sc, S * sc / 2 + math.sin(a) * q * rad * sc) for a, q in zip(ang, rr)]
    img = Image.new('L', (S * sc, S * sc), 0)
    ImageDraw.Draw(img).polygon(pts, fill=255)
    m = np.array(img.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), rad * 0.12)



def pebble_sprite(k, rad, red):
    S = int(rad * 2.5); sc = 3
    r = np.random.RandomState(100 + k)
    n = 9
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False) + r.rand(n) * 0.3
    rr = 0.84 + r.rand(n) * 0.2
    pts = [(S * sc / 2 + math.cos(a) * q * rad * sc, S * sc / 2 + math.sin(a) * q * rad * sc) for a, q in zip(ang, rr)]
    img = Image.new('L', (S * sc, S * sc), 0)
    ImageDraw.Draw(img).polygon(pts, fill=255)
    big = np.array(img)
    big = cv2.GaussianBlur(big, (0, 0), rad * sc * 0.07)
    m = cv2.resize(big, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m = np.clip((m - 0.5) * 6 + 0.5, 0, 1)
    dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    d = dist / max(dist.max(), 1)
    z = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * rad * 0.95
    z = cv2.GaussianBlur(z, (0, 0), 2.0)
    gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
    nx, ny, nz = -gx, -gy, np.ones_like(gx)
    ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx /= ln; ny /= ln; nz /= ln
    L = np.array([-0.45, -0.6, 0.66]); L /= np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    spec = diff ** 28
    rim = np.clip(ny, 0, 1) * (1 - nz) ** 1.2
    val = 26 + 135 * diff ** 1.2 + 150 * spec + 95 * rim
    if red:
        rgb = np.stack([val * 1.0 + 38, val * 0.34, val * 0.38], -1)
    else:
        rgb = np.stack([val * 0.72, val * 0.74, val * 0.80], -1)
    return np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)

def logo_sprite(width, blur=0.0):
    im = cv2.cvtColor(cv2.imread('/home/claude/work/logo_official.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    h, w = im.shape[:2]
    sc = width / w
    im = cv2.resize(im, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    if blur > 0:
        pad = int(blur * 4)
        im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(246, 246, 247, 0))
        im = cv2.GaussianBlur(im, (0, 0), blur)
    return im


BLOB_A = logo_sprite(760, 5.0)
BLOB_B = logo_sprite(330, 2.5)
LOGO_S = logo_sprite(50, 0.0)
OFFS = [(round(a * K), round(b * K), round(c * K)) for a, b, c in V.OFFS]
PEB = [(pebble_sprite(k, OFFS[k][2], False), pebble_sprite(k, OFFS[k][2], True)) for k in range(5)]


def paste(fr, spr, cx, cy, ang=0.0, alpha=1.0, scale=1.0):
    h, w = spr.shape[:2]
    d = int(math.hypot(h, w) * scale) + 6
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -math.degrees(ang), scale)
    M[0, 2] += d / 2 - w / 2; M[1, 2] += d / 2 - h / 2
    wr = cv2.warpAffine(spr, M, (d, d), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    x0, y0 = int(cx - d / 2), int(cy - d / 2)
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + d, W), min(y0 + d, H)
    if xb <= xa or yb <= ya:
        return
    s = wr[ya - y0:yb - y0, xa - x0:xb - x0]
    a = s[..., 3:4].astype(np.float32) / 255 * alpha
    reg = fr[ya:yb, xa:xb].astype(np.float32)
    fr[ya:yb, xa:xb] = (reg * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)


# ---------------- cards
def rr_pts(w, h, r):
    pts = []
    for (cx, cy, a0) in ((w - r, r, -90), (w - r, h - r, 0), (r, h - r, 90), (r, r, 180)):
        for a in range(a0, a0 + 91, 6):
            pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    return np.array(pts, np.float32)


def card(fr, x, y, w, h, rad=46, alpha=1.0, scale=1.0, shadow=0.20, tint=None):
    if alpha <= 0.01 or w < 4 or h < 4:
        return
    cx, cy = x + w / 2, y + h / 2
    w2, h2 = w * scale, h * scale
    x, y = cx - w2 / 2, cy - h2 / 2
    pad = 80
    x0, y0 = int(x - pad), int(y - pad)
    ww, hh = int(w2 + 2 * pad), int(h2 + 2 * pad)
    mask = np.zeros((hh, ww), np.uint8)
    pts = rr_pts(w2, h2, min(rad, h2 / 2 - 1)) + np.array([pad, pad], np.float32)
    cv2.fillPoly(mask, [(pts * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    sh = cv2.GaussianBlur(mask, (0, 0), 28).astype(np.float32) / 255 * shadow * alpha
    sh = np.roll(sh, 22, axis=0)
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + ww, W), min(y0 + hh, H)
    if xb <= xa or yb <= ya:
        return
    sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    reg = fr[ya:yb, xa:xb].astype(np.float32)
    reg *= (1 - sh[sl])[..., None]
    m = mask[sl].astype(np.float32)[..., None] / 255 * alpha
    gy = np.linspace(0, 1, hh, dtype=np.float32)[sl[0]][:, None, None]
    fill = (255 - 8 * gy) * np.ones((1, 1, 3), np.float32)
    if tint is not None:
        fill = fill * 0.0 + np.array(tint, np.float32)
    reg = reg * (1 - m) + fill * m
    edge = (mask - cv2.erode(mask, np.ones((3, 3), np.uint8)))[sl].astype(np.float32)[..., None] / 255 * 0.55 * alpha
    reg = reg * (1 - edge) + np.array([232, 232, 236], np.float32) * edge
    fr[ya:yb, xa:xb] = np.clip(reg, 0, 255).astype(np.uint8)


def ctext(fr, txt, font, size, col, cx, ytop, alpha=1.0, reveal=1.0, sp=None):
    sp = -int(size * 0.035) if sp is None else sp
    text(fr, txt, font, size, col, cx=cx, y=ytop, alpha=alpha, reveal=reveal, spacing=sp)


def twidth(txt, font, size, sp=None):
    sp = -int(size * 0.035) if sp is None else sp
    f = ImageFont.truetype(font, size)
    return sum(f.getlength(c) + sp for c in txt)


def fit(txt, font, maxw, size):
    w = twidth(txt, font, size)
    return size if w <= maxw else int(size * maxw / w)


def spring(d, dur=0.45):
    if d <= 0:
        return 0.0
    x = min(d / dur, 1)
    return 1 - math.exp(-6 * x) * math.cos(9 * x) if x < 1 else 1.0


def ring(fr, c, r, col, alpha, th=4):
    r = int(r)
    x0, y0 = int(c[0] - r - 8), int(c[1] - r - 8)
    s = 2 * r + 16
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + s, W), min(y0 + s, H)
    if xb <= xa or yb <= ya:
        return
    reg = fr[ya:yb, xa:xb]
    ov = reg.copy()
    cv2.ellipse(ov, (int(c[0] - xa), int((c[1] - ya))), (r, int(r * 0.32)), 0, 0, 360, col, th, cv2.LINE_AA)
    fr[ya:yb, xa:xb] = cv2.addWeighted(ov, alpha, reg, 1 - alpha, 0)


# ---------------- figure
def figure(fr, t, f, w, th, Fx, body, far, stride, raise_k, fn):
    ph = PHASE[f]
    gy = lambda x: FY - math.tan(th) * (x - Fx)
    phi = 0.05 + 0.085 * w
    bob = (3 + 3 * (1 - w / 6)) * abs(math.sin(ph)) * stride * K
    hip = (Fx, gy(Fx) - 112 * K + 4 * w * K + bob)
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))
    S = (hip[0] + u[0] * 125 * K, hip[1] + u[1] * 125 * K)
    psi = phi + 0.06 + 0.05 * w
    head = (S[0] + math.sin(psi) * 78 * K, S[1] - math.cos(psi) * 78 * K)
    A = (62 - 6 * w) * K; L = (34 - 3 * w) * K
    thk = int(11 * K); thk2 = int(9 * K)
    legs = []
    for s in (1, -1):
        pl = ph + (0 if s == 1 else math.pi)
        fx = Fx + (-12 if s == 1 else 12) * K + A * math.sin(pl) * stride
        fy = gy(fx) - L * max(0, math.cos(pl)) * stride
        kn = ik(hip, (fx, fy), 66 * K, 66 * K, 1)[0]
        legs.append((kn, (fx, fy)))
    cw = ss(w * 2)

    def arm(side):
        sw = math.sin(ph + (0 if side == 0 else math.pi)) * 40 * K * stride
        free = (S[0] + sw, S[1] + 98 * K)
        load = (S[0] + r[0] * 40 * K - u[0] * 28 * K + side * 8, S[1] + r[1] * 40 * K - u[1] * 28 * K + 10 * side)
        up = (S[0] + 50 * K, S[1] - 105 * K)
        hd = (free[0] * (1 - cw) + load[0] * cw, free[1] * (1 - cw) + load[1] * cw)
        if side == 0:
            hd = (hd[0] * (1 - raise_k) + up[0] * raise_k, hd[1] * (1 - raise_k) + up[1] * raise_k)
        return ik(S, hd, 54 * K, 54 * K, -1)[0], hd

    kn, ft = legs[1]
    line(fr, hip, kn, far, thk); line(fr, kn, ft, far, thk)
    el1, h1 = arm(1)
    line(fr, S, el1, far, thk2); line(fr, el1, h1, far, thk2)
    if w > 0.05:
        line(fr, (S[0] + r[0] * 4, S[1] + r[1] * 4), (hip[0] + u[0] * 70 * K + r[0] * 66 * K, hip[1] + u[1] * 70 * K + r[1] * 66 * K),
             (90, 90, 98), 5, False)
    line(fr, hip, S, body, thk + 1)
    kn, ft = legs[0]
    line(fr, hip, kn, body, thk); line(fr, kn, ft, body, thk)
    el0, h0 = arm(0)
    line(fr, S, el0, body, thk2); line(fr, el0, h0, body, thk2)
    neck = (S[0] + math.sin(psi) * 34 * K, S[1] - math.cos(psi) * 34 * K)
    line(fr, S, neck, body, thk2)
    hr = int(38 * K)
    cv2.circle(fr, (int(head[0]), int(head[1])), hr, tuple(int(c) for c in body), -1, cv2.LINE_AA)
    # glossy highlight
    cv2.ellipse(fr, (int(head[0]), int(head[1])), (hr - 9, hr - 9), 0, 200, 262, (235, 235, 240), 3, cv2.LINE_AA)
    return hip, u, r


def glow(fr, cx, cy, col, a):
    if a < 0.01:
        return
    R = V.GLOW.shape[0] // 2
    cx, cy = int(cx), int(cy)
    x0, y0 = cx - R, cy - R
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + 2 * R, W), min(y0 + 2 * R, H)
    g = V.GLOW[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * a
    reg = fr[ya:yb, xa:xb].astype(np.float32)
    fr[ya:yb, xa:xb] = (reg * (1 - g) + np.array(col, np.float32) * g).astype(np.uint8)


def shake_off(t):
    s = 0.0
    for i in range(5):
        d = t - land_t(i)
        if 0 <= d < 0.5:
            s += (11 + i) * math.exp(-d / 0.12) * math.sin(d * 75)
    d = t - 31.6
    if 0 <= d < 0.4:
        s += 4 * math.exp(-d / 0.1) * math.sin(d * 70)
    return s


def draw_scene(t, f):
    fr = BG2.copy()
    w = wval(t); th = theta(t); Fx = Fx_of(t)
    wn = min(max(w / 5, 0), 1)
    stride = 1 - ss((t - 31.0) / 0.6)
    raise_k = ss((t - 31.8) / 0.6)
    gdone = ss((t - 26.6) / 2.0)
    gy = lambda x: FY - math.tan(th) * (x - Fx)

    # decor blob A (behind everything)
    paste(fr, BLOB_A, 800, 520 + 16 * math.sin(t * 0.6), 2.5 + 0.22 * math.sin(t * 0.35))
    # floor
    xs = np.arange(-30, W + 40, 24)
    jj = jit(f // 4 + 3, len(xs), 1.4)
    gp = [(x + a, gy(x) + b) for x, (a, b) in zip(xs, jj)]
    floor = gp + [(W + 40, H + 10), (-30, H + 10)]
    poly(fr, floor, (0, 0, 0), 0, True, (203, 204, 210))
    paste(fr, BLOB_B, 930, 1720 + 10 * math.sin(t * 0.5 + 1), -0.6 + 0.2 * math.sin(t * 0.3))
    poly(fr, gp, INK, 6, False)
    sc = SCROLL[f]
    rr = np.random.RandomState(11)
    base = rr.rand(16) * 1500
    for i, s in enumerate(base):
        x = ((s - sc) % 1500) - 150
        if x < -20 or x > W + 20:
            continue
        y = gy(x)
        if i % 3 == 0:
            for dx, hh in ((-5, 16), (0, 24), (6, 14)):
                line(fr, (x, y - 2), (x + dx * 0.6, y - hh), (70, 70, 78), 2, False)
        else:
            line(fr, (x, y + 26), (x + 16 + (i % 4) * 5, y + 26), (160, 160, 168), 3, False)

    # flag
    fk = ss((t - 27.3) / 0.9)
    fx = 880
    if fk > 0.01:
        base_y = gy(fx); top = base_y - 400 * fk
        line(fr, (fx, base_y), (fx, top), INK, 7)
        if fk > 0.7:
            q = ss((fk - 0.7) / 0.3)
            wave = [(fx + 4 + i * 19 * q, top + 8 + math.sin(t * 4 + i * 0.8) * 5 * (i / 6.0) + i * 2.0) for i in range(7)]
            bot = [(p[0], p[1] + 92 * q) for p in reversed(wave)]
            poly(fr, wave + bot, GREEN, 0, True, GREEN)
            text(fr, 'fondeada', FSEMI, 21, (255, 255, 255), x=fx + 14, y=top + 42, alpha=q)

    phi = 0.05 + 0.085 * w
    bob = (3 + 3 * (1 - w / 6)) * abs(math.sin(PHASE[f])) * stride * K
    hip0 = (Fx, gy(Fx) - 112 * K + 4 * w * K + bob)
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))

    # glows
    if t < 26.5:
        glow(fr, (hip0[0] + hip0[0] + u[0] * 125 * K) / 2, hip0[1] - 60, (255, 90, 96), 0.40 * wn ** 1.4)
    g2 = ss((t - 29.0) / 1.5) * (1 - ss((t - 33.0) / 1.0)) * 0.34
    glow(fr, Fx, gy(Fx) - 210, (80, 220, 150), g2)

    # stones
    for k in range(5):
        c_land = land_t(k); t_rel = REL_T[4 - k]; tl0 = LOAD_T[k] + FALL0
        rad = OFFS[k][2]
        tint = min(1.0, wn + 0.15)
        spr = PEB[k][1] if tint > 0.55 else PEB[k][0]
        cl = (hip0[0] + u[0] * OFFS[k][0] + r[0] * OFFS[k][1], hip0[1] + u[1] * OFFS[k][0] + r[1] * OFFS[k][1])
        ang = 0.15 * k + math.sin(t * 2 + k) * 0.02
        if tl0 <= t < c_land:
            e = ((t - tl0) / (c_land - tl0)) ** 2
            p = (cl[0], 700 + (cl[1] - 700) * e)
            paste(fr, spr, p[0], p[1], ang + (1 - e) * 1.2)
        elif c_land <= t < t_rel:
            paste(fr, spr, cl[0], cl[1], ang)
            d = t - c_land
            if d < 0.5:
                ring(fr, (cl[0], cl[1] + rad * 0.9), 30 + d * 420, (120, 120, 128), 0.45 * (1 - d / 0.5), 4)
        elif t >= t_rel:
            tau = t - t_rel
            if tau < 0.45:
                e = (tau / 0.45) ** 2
                gpx = (cl[0] - math.sin(th) * rad, gy(cl[0]) - math.cos(th) * rad)
                paste(fr, spr, cl[0] + (gpx[0] - cl[0]) * e, cl[1] + (gpx[1] - cl[1]) * e, ang + e * 0.8)
            else:
                tt = tau - 0.45
                dist = 90 * tt + 520 * tt * tt
                xg = cl[0] - dist
                if xg > -rad * 2:
                    gpx = (xg - math.sin(th) * rad, gy(xg) - math.cos(th) * rad)
                    paste(fr, spr, gpx[0], gpx[1], ang + 0.8 - dist / rad)

    body = mixc(mixc(INK, (190, 30, 44), wn * 0.9), (14, 60, 40), gdone * 0.0)
    far = tuple(c + (150 - c) * 0.45 for c in body)
    figure(fr, t, f, w, th, Fx, body, far, stride, raise_k, f)

    # ---- UI cards
    ddv = float(np.interp(w, range(6), DD))
    vcol = mixc(mixc(INK, RED, wn), GREEN, gdone)
    val = '0%' if abs(ddv) < 0.05 else ('%.1f%%' % ddv)
    cp = spring(t, 0.5)
    card(fr, W / 2 - 300, 150, 600, 190, 56, alpha=min(1, t / 0.3), scale=0.92 + 0.08 * cp)
    ctext(fr, 'DRAWDOWN', FMONO, 27, MUTE, W / 2, 176, alpha=min(1, t / 0.5), sp=8)
    ctext(fr, val, FBLK, 104, vcol, W / 2, 205, alpha=min(1, t / 0.5))

    # hook
    if t < 4.1:
        hk = spring(t, 0.5) * (1 - ss((t - 3.3) / 0.6))
        card(fr, 60, 410, 960, 560, 64, alpha=min(1, t / 0.25) * (1 - ss((t - 3.3) / 0.6)), scale=0.94 + 0.06 * min(spring(t, 0.5), 1.05))
        lines = [('Nadie quema', INK), ('una cuenta', INK), ('de golpe.', RED)]
        for i, (tx, col) in enumerate(lines):
            d = t - (0.25 + i * 0.5)
            a = ss(d / 0.45) * (1 - ss((t - 3.3) / 0.6))
            ctext(fr, tx, FBLK, 150, col, W / 2, 440 + i * 170 + 26 * (1 - ss(d / 0.45)), alpha=a, sp=-6)

    # falling labels
    for k in range(5):
        d = t - LOAD_T[k]
        if 0 <= d < 1.95:
            a = ss(d / 0.3) * (1 - ss((d - 1.5) / 0.4))
            col = mixc(INK, RED, ss((d - 0.45) / 0.3))
            wtx = twidth(LABELS[k], FBLD, 66) + 150
            sc_ = 0.9 + 0.1 * min(spring(d, 0.4), 1.1)
            card(fr, W / 2 - wtx / 2, 500, wtx, 140, 70, alpha=a, scale=sc_)
            cv2.circle(fr, (int(W / 2 - wtx / 2 + 62), 570), 13, tuple(int(c) for c in RED), -1, cv2.LINE_AA) if a > 0.5 else None
            ctext(fr, LABELS[k], FBLD, 66, col, W / 2 + 20, 534, alpha=a)

    # beat
    if 16.5 <= t < 19.3:
        a = ss((t - 16.5) / 0.4) * (1 - ss((t - 18.8) / 0.45))
        txt = 'y aun así seguías subiendo.'
        wtx = twidth(txt, FMED, 56) + 110
        card(fr, W / 2 - wtx / 2, 520, wtx, 128, 64, alpha=a, scale=0.94 + 0.06 * min(spring(t - 16.5, 0.4), 1.05))
        ctext(fr, txt, FMED, 56, (60, 60, 68), W / 2, 553, alpha=a)

    # checklist card (grows with each item)
    T0s = [REL_T[j] + 0.45 for j in range(5)]
    cnt = sum(ss((t - T0s[j] + 0.2) / 0.45) for j in range(5))
    clist_a = 1 - ss((t - 30.0) / 0.5)
    if cnt > 0.02 and clist_a > 0.01:
        hgt = 64 + 96 * cnt
        card(fr, 60, 400, 960, hgt, 56, alpha=clist_a)
        for j in range(5):
            d = t - T0s[j]
            if d < -0.1:
                continue
            a = ss((d + 0.05) / 0.4) * clist_a
            yy = 400 + 40 + j * 96 + 14 * (1 - ss((d + 0.05) / 0.4))
            cx0, cy0 = 128, int(yy + 46)
            cv2.circle(fr, (cx0, cy0), 31, tuple(int(c * a + 255 * (1 - a)) for c in GREEN), -1, cv2.LINE_AA)
            if d > 0.05:
                kk = ss(d / 0.3)
                p1 = (cx0 - 13, cy0 + 1); p2 = (cx0 - 3, cy0 + 12); p3 = (cx0 + 15, cy0 - 10)
                pm = (p2[0] + (p3[0] - p2[0]) * min(max(kk * 2 - 1, 0), 1), p2[1] + (p3[1] - p2[1]) * min(max(kk * 2 - 1, 0), 1))
                q2 = (p1[0] + (p2[0] - p1[0]) * min(kk * 2, 1), p1[1] + (p2[1] - p1[1]) * min(kk * 2, 1))
                line(fr, p1, q2, (255, 255, 255), 7);
                if kk > 0.5:
                    line(fr, p2, pm, (255, 255, 255), 7)
            text(fr, CHECKS[j], FSEMI, 54, INK, x=190, y=yy + 14, alpha=a, spacing=-2)

    # closing
    if t >= 30.7:
        d = t - 30.7
        a = min(1, d / 0.3) * (1 - ss((t - 33.6) / 0.5))
        card(fr, 60, 400, 960, 470, 64, alpha=a, scale=0.94 + 0.06 * min(spring(d, 0.5), 1.05))
        s1 = fit('No te faltaba estrategia.', FSEMI, 820, 62)
        ctext(fr, 'No te faltaba estrategia.', FSEMI, s1, (80, 80, 88), W / 2, 440, alpha=a * ss(d / 0.4))
        for i, tx in enumerate(['Te sobraban', 'malas decisiones.']):
            s2 = fit('malas decisiones.', FBLK, 840, 118)
            dd = d - 0.6 - i * 0.35
            ctext(fr, tx, FBLK, s2, RED, W / 2, 540 + i * 132 + 22 * (1 - ss(dd / 0.4)), alpha=a * ss(dd / 0.4), sp=-5)

    if t >= 30.7:
        ctext(fr, 'Información general, no asesoría financiera.', FMED, 26, MUTE, W / 2, 800, alpha=a * ss((t - 32.4) / 0.5), sp=0)

    # camera: slow push-in + shake
    s = 1.0 + 0.04 * min(t / 34.0, 1)
    sh = shake_off(t)
    M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * 1150 + sh]])
    fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # footer: official logo + name
    fa = 1 - ss((t - 33.6) / 0.5)
    tw = twidth('CaelumJournal', FBLD, 30, -1)
    lw = LOGO_S.shape[1]
    x0 = W / 2 - (lw + 14 + tw) / 2
    paste(fr, LOGO_S, x0 + lw / 2, 1838, 0.0, fa)
    text(fr, 'CaelumJournal', FBLD, 30, (60, 60, 68), x=x0 + lw + 14, y=1822, alpha=0.9 * fa, spacing=-1)
    return fr


def draw(t, f):
    fr = draw_scene(t, f)
    if t > 33.6:
        k = ss((t - 33.6) / 0.6)
        fr = (fr.astype(np.float32) * (1 - k) + np.array([247, 247, 249], np.float32) * k).astype(np.uint8)
    g = GR[f % 4]
    return np.clip(fr.astype(np.int16) + g[..., None], 0, 255).astype(np.uint8)


def render(i):
    SC = [(0, 12.0), (12.0, 24.0), (24.0, END)]
    a, b = SC[i]
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    tmp = f'/home/claude/work/n{i}.tmp.mp4'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30',
           '-r', str(FPS), '-f', 'mp4', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(draw(f / FPS, f).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, f'/home/claude/work/n{i}.mp4')
    print('scene', i, 'rc', rc)


if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        for t in [float(x) for x in sys.argv[2:]]:
            Image.fromarray(draw(t, int(round(t * FPS)))).save(f'/home/claude/work/n_{t:05.2f}.png')
    else:
        render(int(sys.argv[2]))
