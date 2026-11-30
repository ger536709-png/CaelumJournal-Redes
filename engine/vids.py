import numpy as np, cv2, math, sys, os, subprocess
sys.path.insert(0, '/home/claude/work')
from video2 import *
from video2 import rr_pts

PEBK = [PEB[i] for i in range(5)]
CHIP_RED = PEB[2][1]; CHIP_GRAY = PEB[2][0]
CHIP_R = OFFS[2][2]
SHADE = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ------------------------------------------------------------- figure
def figure2(fr, ph, Fx, gy, body, w=0.0, stride=1.0, raise_k=0.0, sit=0.0, k=K, load=True):
    far = tuple(c + (150 - c) * 0.45 for c in body)
    phi = 0.05 + 0.085 * w - 0.05 * sit
    bob = 6 * abs(math.sin(ph)) * stride * k * (1 - sit)
    hip = (Fx - 22 * k * sit, gy(Fx) - 112 * k * (1 - 0.72 * sit) + 4 * w * k + bob)
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))
    S = (hip[0] + u[0] * 125 * k, hip[1] + u[1] * 125 * k)
    psi = phi + 0.06 + 0.05 * w
    head = (S[0] + math.sin(psi) * 78 * k, S[1] - math.cos(psi) * 78 * k)
    A = (62 - 6 * w) * k; L = (34 - 3 * w) * k
    thk = max(int(11 * k), 3); thk2 = max(int(9 * k), 3)
    legs = []
    for s in (1, -1):
        pl = ph + (0 if s == 1 else math.pi)
        fx = Fx + (-12 if s == 1 else 12) * k + A * math.sin(pl) * stride
        fy = gy(fx) - L * max(0, math.cos(pl)) * stride
        sx = Fx + (60 + 16 * (s == -1)) * k
        fx = fx * (1 - sit) + sx * sit
        fy = fy * (1 - sit) + gy(sx) * sit
        kn = ik(hip, (fx, fy), 66 * k, 66 * k, -1)[0]
        legs.append((kn, (fx, fy)))
    cw = ss(w * 2) if load else 0.0

    def arm(side):
        sw = math.sin(ph + (0 if side == 0 else math.pi)) * 40 * k * stride
        free = (S[0] + sw, S[1] + 98 * k)
        ld = (S[0] + r[0] * 40 * k - u[0] * 28 * k + side * 8, S[1] + r[1] * 40 * k - u[1] * 28 * k + 10 * side)
        up = (S[0] + 50 * k, S[1] - 105 * k)
        hd = (free[0] * (1 - cw) + ld[0] * cw, free[1] * (1 - cw) + ld[1] * cw)
        if side == 0:
            hd = (hd[0] * (1 - raise_k) + up[0] * raise_k, hd[1] * (1 - raise_k) + up[1] * raise_k)
        return ik(S, hd, 54 * k, 54 * k, 1)[0], hd

    kn, ft = legs[1]
    line(fr, hip, kn, far, thk); line(fr, kn, ft, far, thk)
    el1, h1 = arm(1)
    line(fr, S, el1, far, thk2); line(fr, el1, h1, far, thk2)
    if load and w > 0.05:
        line(fr, (S[0] + r[0] * 4, S[1] + r[1] * 4), (hip[0] + u[0] * 70 * k + r[0] * 66 * k, hip[1] + u[1] * 70 * k + r[1] * 66 * k), (90, 90, 98), 5, False)
    line(fr, hip, S, body, thk + 1)
    kn, ft = legs[0]
    line(fr, hip, kn, body, thk); line(fr, kn, ft, body, thk)
    el0, h0 = arm(0)
    line(fr, S, el0, body, thk2); line(fr, el0, h0, body, thk2)
    neck = (S[0] + math.sin(psi) * 34 * k, S[1] - math.cos(psi) * 34 * k)
    line(fr, S, neck, body, thk2)
    hr = int(38 * k)
    cv2.circle(fr, (int(head[0]), int(head[1])), hr, tuple(int(c) for c in body), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (int(head[0]), int(head[1])), (max(hr - 9, 2), max(hr - 9, 2)), 0, 200, 262, (235, 235, 240), 3, cv2.LINE_AA)
    return hip, u, r, head


# ------------------------------------------------------------- shared scene parts
def build_cad(T, cad):
    """cad(t)->(freq, speed). returns phase[], pos[] arrays"""
    n = int(T * FPS) + 2
    ph = np.zeros(n); pos = np.zeros(n)
    p = 0.0; s = 0.0
    for f in range(n):
        fq, v = cad(f / FPS)
        p += 2 * math.pi * fq / FPS; s += v / FPS
        ph[f] = p; pos[f] = s
    return ph, pos


def base(t, f, gyf, scroll, back=None, blobs=True):
    fr = BG2.copy()
    if blobs:
        paste(fr, BLOB_A, 800, 520 + 16 * math.sin(t * 0.6), 2.5 + 0.22 * math.sin(t * 0.35))
    if back:
        back(fr)
    xs = np.arange(-30, W + 40, 24)
    jj = jit(f // 4 + 3, len(xs), 1.4)
    gp = [(x + a, gyf(x) + b) for x, (a, b) in zip(xs, jj)]
    poly(fr, gp + [(W + 40, H + 10), (-30, H + 10)], (0, 0, 0), 0, True, (203, 204, 210))
    if blobs:
        paste(fr, BLOB_B, 930, 1720 + 10 * math.sin(t * 0.5 + 1), -0.6 + 0.2 * math.sin(t * 0.3))
    poly(fr, gp, INK, 6, False)
    rr = np.random.RandomState(11)
    for i, s in enumerate(rr.rand(16) * 1500):
        x = ((s - scroll) % 1500) - 150
        if x < -20 or x > W + 20:
            continue
        y = gyf(x)
        if i % 3 == 0:
            for dx, hh in ((-5, 16), (0, 24), (6, 14)):
                line(fr, (x, y - 2), (x + dx * 0.6, y - hh), (70, 70, 78), 2, False)
        else:
            line(fr, (x, y + 26), (x + 16 + (i % 4) * 5, y + 26), (160, 160, 168), 3, False)
    return fr


def pill(fr, txt, font, size, cx, ytop, a, col=INK, dot=None, sc=1.0, h=130):
    if a <= 0.01:
        return
    wtx = twidth(txt, font, size) + (150 if dot is not None else 110)
    card(fr, cx - wtx / 2, ytop, wtx, h, h // 2, alpha=a, scale=sc)
    if dot is not None and a > 0.5:
        cv2.circle(fr, (int(cx - wtx / 2 + 60), int(ytop + h / 2)), 13, tuple(int(c) for c in dot), -1, cv2.LINE_AA)
    ctext(fr, txt, font, size, col, cx + (20 if dot is not None else 0), ytop + h / 2 - size * 0.52, alpha=a)


def hook(fr, t, lines, t_out=3.4):
    a_out = 1 - ss((t - t_out) / 0.6)
    if a_out <= 0.01:
        return
    n = len(lines); hh = 130 + 145 * n
    card(fr, 60, 410, 960, hh, 64, alpha=min(1, t / 0.25) * a_out, scale=0.94 + 0.06 * min(spring(t, 0.5), 1.05))
    for i, (tx, col) in enumerate(lines):
        d = t - (0.25 + i * 0.5)
        a = ss(d / 0.45) * a_out
        s = fit(tx, FBLK, 860, 150)
        ctext(fr, tx, FBLK, s, col, W / 2, 440 + i * 170 + 26 * (1 - ss(d / 0.45)), alpha=a, sp=-6)


def closing(fr, t, t0, l1, l2, tfade):
    if t < t0:
        return
    d = t - t0
    a = min(1, d / 0.3) * (1 - ss((t - tfade) / 0.5))
    card(fr, 60, 400, 960, 470, 64, alpha=a, scale=0.94 + 0.06 * min(spring(d, 0.5), 1.05))
    s1 = fit(l1, FSEMI, 820, 62)
    ctext(fr, l1, FSEMI, s1, (80, 80, 88), W / 2, 440, alpha=a * ss(d / 0.4))
    s2 = min(fit(x, FBLK, 840, 118) for x in l2)
    for i, tx in enumerate(l2):
        dd = d - 0.6 - i * 0.35
        ctext(fr, tx, FBLK, s2, RED, W / 2, 540 + i * 132 + 22 * (1 - ss(dd / 0.4)), alpha=a * ss(dd / 0.4), sp=-5)
    ctext(fr, 'Información general, no asesoría financiera.', FMED, 26, MUTE, W / 2, 800, alpha=a * ss((d - 1.6) / 0.5), sp=0)


def counter(fr, t, label, val, vcol, h=190, a=1.0, wc=600):
    cp = spring(t, 0.5)
    card(fr, W / 2 - wc / 2, 150, wc, h, 56, alpha=min(1, t / 0.3) * a, scale=0.92 + 0.08 * cp)
    ctext(fr, label, FMONO, 24, MUTE, W / 2, 176, alpha=min(1, t / 0.5) * a, sp=6)
    ctext(fr, val, FBLK, 100, vcol, W / 2, 205, alpha=min(1, t / 0.5) * a)


def segbar(fr, x0, x1, y, h, n, filled, a=1.0):
    gap = 14
    sw = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        xa = x0 + i * (sw + gap)
        pts = rr_pts(sw, h, h / 2) + np.array([xa, y], np.float32)
        poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (226, 226, 230))
        fr_i = min(max(filled - i, 0), 1)
        if fr_i > 0.01:
            c = SHADE((245, 160, 20), (240, 70, 70), i / max(n - 1, 1))
            ww = sw * fr_i
            pp = rr_pts(max(ww, h), h, h / 2)
            pp[:, 0] = np.clip(pp[:, 0], 0, ww)
            poly(fr, [tuple(p + np.array([xa, y], np.float32)) for p in pp], (0, 0, 0), 0, True, c)


def tint(fr, col, a):
    if a > 0.01:
        fr[:] = (fr.astype(np.float32) * (1 - a) + np.array(col, np.float32) * a).astype(np.uint8)


def finish(fr, t, f, T, shakes=(), hold_cam=1150):
    s = 1.0 + 0.04 * min(t / T, 1)
    sh = 0.0
    for tl in shakes:
        d = t - tl
        if 0 <= d < 0.5:
            sh += 11 * math.exp(-d / 0.12) * math.sin(d * 75)
    M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * hold_cam + sh]])
    fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    fa = 1 - ss((t - (T - 0.7)) / 0.5)
    tw = twidth('CaelumJournal', FBLD, 30, -1)
    lw = LOGO_S.shape[1]
    x0 = W / 2 - (lw + 14 + tw) / 2
    paste(fr, LOGO_S, x0 + lw / 2, 1838, 0.0, fa)
    text(fr, 'CaelumJournal', FBLD, 30, (60, 60, 68), x=x0 + lw + 14, y=1822, alpha=0.9 * fa, spacing=-1)
    if t > T - 0.6:
        k = ss((t - (T - 0.6)) / 0.6)
        fr = (fr.astype(np.float32) * (1 - k) + np.array([247, 247, 249], np.float32) * k).astype(np.uint8)
    g = GR[f % 4]
    return np.clip(fr.astype(np.int16) + g[..., None], 0, 255).astype(np.uint8)


def tick(fr, cx, cy, col, a=1.0, s=1.0):
    cv2.circle(fr, (int(cx), int(cy)), int(31 * s), tuple(int(c * a + 255 * (1 - a)) for c in col), -1, cv2.LINE_AA)
    line(fr, (cx - 13 * s, cy + 1 * s), (cx - 3 * s, cy + 12 * s), (255, 255, 255), 7)
    line(fr, (cx - 3 * s, cy + 12 * s), (cx + 15 * s, cy - 10 * s), (255, 255, 255), 7)


def cross(fr, cx, cy, col, a=1.0, s=1.0):
    cv2.circle(fr, (int(cx), int(cy)), int(31 * s), tuple(int(c * a + 255 * (1 - a)) for c in col), -1, cv2.LINE_AA)
    line(fr, (cx - 12 * s, cy - 12 * s), (cx + 12 * s, cy + 12 * s), (255, 255, 255), 7)
    line(fr, (cx + 12 * s, cy - 12 * s), (cx - 12 * s, cy + 12 * s), (255, 255, 255), 7)


def pebble_at(fr, spr, c, ang=0.0, scale=1.0, alpha=1.0):
    paste(fr, spr, c[0], c[1], ang, alpha, scale)


# =============================================================== V1  riesgo por operación
T1 = 28.4
LA = [6.0 + 1.9 * k for k in range(4)]
B0 = 18.8
LB = [B0 + 0.5 * j for j in range(8)]
RESET = 15.9
POSB = [(50, 60), (105, 60), (160, 58), (50, 108), (105, 110), (160, 108), (78, 155), (135, 155)]
BSC = 0.42


def v1_n(t):
    nA = sum(ss((t - (x + 1.05)) / 0.5) for x in LA) * (1 - ss((t - RESET) / 0.6))
    nB = sum(ss((t - (x + 0.85)) / 0.3) for x in LB)
    return nA, nB


def v1_cad(t):
    nA, nB = v1_n(t)
    w = nA + nB * 0.5
    st = 1 - ss((t - 12.4) / 0.5) * (1 - ss((t - 16.0) / 0.6)) - ss((t - 23.5) / 0.5)
    st = min(max(st, 0), 1)
    return 1.5 - 0.2 * w, 150 * (1 - 0.16 * w) * st


V1PH, V1POS = build_cad(T1, v1_cad)


def v1(t, f):
    nA, nB = v1_n(t)
    w = nA + nB * 0.5
    st = 1 - ss((t - 12.4) / 0.5) * (1 - ss((t - 16.0) / 0.6)) - ss((t - 23.5) / 0.5)
    st = min(max(st, 0), 1)
    gyf = lambda x: FY
    fr = base(t, f, gyf, V1POS[f])
    Fx = 420
    wn = min(w / 4, 1)
    hipref = (Fx, FY - 112 * K + 4 * w * K)
    phi = 0.05 + 0.085 * w
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))
    if wn > 0.05:
        glow(fr, Fx - 30, FY - 230, (255, 90, 96), 0.40 * wn ** 1.3)
    # barriers
    for (ta, tb) in ((12.3, RESET), (23.5, 99)):
        ba = ss((t - ta) / 0.4) * (1 - ss((t - tb) / 0.4))
        if ba > 0.02:
            bx = Fx + 330
            col = tuple(int(c * ba + 235 * (1 - ba)) for c in RED)
            line(fr, (bx, FY), (bx, FY - 330), col, 8)
            card(fr, bx - 150, FY - 470, 300, 100, 50, alpha=ba, scale=0.9 + 0.1 * spring(t - ta, 0.4))
            ctext(fr, 'límite del día', FSEMI, 38, RED, bx, FY - 470 + 30, alpha=ba, sp=-1)
    # pebbles
    landing = []
    for k in range(4):
        tl = LA[k] + 1.05
        if LA[k] + 0.35 <= t < tl:
            e = ((t - (LA[k] + 0.35)) / (tl - LA[k] - 0.35)) ** 2
            cl = (hipref[0] + u[0] * OFFS[k][0] + r[0] * OFFS[k][1], hipref[1] + u[1] * OFFS[k][0] + r[1] * OFFS[k][1])
            pebble_at(fr, PEB[k][1], (cl[0], 720 + (cl[1] - 720) * e), 0.15 * k + (1 - e) * 1.2)
        elif t >= tl:
            cl = (hipref[0] + u[0] * OFFS[k][0] + r[0] * OFFS[k][1], hipref[1] + u[1] * OFFS[k][0] + r[1] * OFFS[k][1])
            if t < RESET:
                pebble_at(fr, PEB[k][1], cl, 0.15 * k)
                d = t - tl
                if d < 0.5:
                    ring(fr, (cl[0], cl[1] + OFFS[k][2] * 0.9), 30 + d * 420, (120, 120, 128), 0.45 * (1 - d / 0.5), 4)
            else:
                d = (t - RESET) / 0.9
                if d < 1:
                    pebble_at(fr, PEB[k][1], (cl[0] - 120 * d, cl[1] - 260 * d), 0.15 * k + d, 1 - 0.5 * d, 1 - d)
    for j in range(8):
        tl = LB[j] + 0.85
        pos = POSB[j]
        cl = (hipref[0] + u[0] * pos[0] * K + r[0] * pos[1] * K, hipref[1] + u[1] * pos[0] * K + r[1] * pos[1] * K)
        if LB[j] + 0.25 <= t < tl:
            e = ((t - (LB[j] + 0.25)) / (tl - LB[j] - 0.25)) ** 2
            pebble_at(fr, CHIP_RED, (cl[0], 760 + (cl[1] - 760) * e), 0.3 * j + (1 - e) * 1.2, BSC)
        elif t >= tl:
            pebble_at(fr, CHIP_RED, cl, 0.3 * j, BSC)
            d = t - tl
            if d < 0.4:
                ring(fr, (cl[0], cl[1] + 22), 18 + d * 220, (120, 120, 128), 0.4 * (1 - d / 0.4), 3)
    body = mixc(INK, (190, 30, 44), min(wn, 1) * 0.9)
    figure2(fr, V1PH[f], Fx, gyf, body, w=w, stride=st)
    # counter
    if t < RESET + 0.6:
        val = '-$%d' % round(250 * nA); nseg = 4; fill = nA
    else:
        val = '-$%d' % round(125 * nB); nseg = 8; fill = nB
    frac = (fill / nseg)
    vcol = mixc(INK, RED, frac)
    counter(fr, t, 'PÉRDIDA DEL DÍA · LÍMITE $1,000', val, vcol, h=262, wc=860)
    segbar(fr, 190, 890, 345, 22, nseg, fill, 1.0)
    # text
    hook(fr, t, [('Cuatro pérdidas', INK), ('y se acaba', INK), ('el día.', RED)], 3.4)
    a = ss((t - 3.9) / 0.4) * (1 - ss((t - 5.6) / 0.4))
    pill(fr, 'con $250 por trade', FBLD, 62, W / 2, 520, a, INK, None, 0.92 + 0.08 * min(spring(t - 3.9, 0.4), 1.05))
    for k in range(4):
        d = t - LA[k]
        if 0 <= d < 1.7:
            a = ss(d / 0.3) * (1 - ss((d - 1.3) / 0.4))
            pill(fr, '-$250', FBLK, 66, W / 2, 520, a, RED, RED, 0.9 + 0.1 * min(spring(d, 0.4), 1.05))
    a = ss((t - 13.0) / 0.4) * (1 - ss((t - 15.2) / 0.4))
    pill(fr, 'Día terminado.', FBLD, 66, W / 2, 520, a, INK, RED)
    a = ss((t - 16.5) / 0.4) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, 'con $125 por trade', FBLD, 62, W / 2, 520, a, INK, None)
    a = ss((t - (LB[3] + 0.9)) / 0.4) * (1 - ss((t - (LB[3] + 2.4)) / 0.4))
    pill(fr, 'mitad del límite', FBLD, 62, W / 2, 520, a, INK, GREEN)
    closing(fr, t, 24.3, 'Menos riesgo por trade:', ['más trades antes', 'del límite.'], 27.5)
    shakes = [x + 1.05 for x in LA] + [x + 0.85 for x in LB[:4]]
    return finish(fr, t, f, T1, shakes)


# =============================================================== V2  piensa en R
T2 = 26.2
RSEQ = [-1, 2, -1, 3, -1, 2]
CUM = [0]
for _r in RSEQ:
    CUM.append(CUM[-1] + _r)
DXN = 260; HPR = 95; VSP = 104.0; TS2 = 3.8
NOTE = ['tocó tu stop', 'ganaste el doble', 'tocó tu stop', 'ganaste el triple', 'tocó tu stop', 'ganaste el doble']


def rcurve(x):
    if x <= 0:
        return 0.0
    i = int(x // DXN)
    if i >= len(RSEQ):
        return float(CUM[-1])
    u = x / DXN - i
    return CUM[i] + (CUM[i + 1] - CUM[i]) * ss(u)


def v2_cad(t):
    run = ss((t - TS2) / 0.5) * (1 - ss((t - 21.0) / 0.5))
    return 1.5, VSP * run


V2PH, V2POS = build_cad(T2, v2_cad)


def v2(t, f):
    wx = V2POS[f]
    Fx = 400
    Rf = rcurve(wx)
    gyf = lambda x: FY - HPR * (rcurve(wx + (x - Fx)) - Rf)
    fr = base(t, f, gyf, wx)
    # zero-R dashed baseline
    y0 = FY + HPR * Rf
    for xx in range(0, W, 46):
        cv2.line(fr, (xx, int(y0)), (xx + 24, int(y0)), (150, 150, 160), 3, cv2.LINE_AA)
    ctext(fr, '0R', FMONO, 28, MUTE, 80, y0 - 44, alpha=1, sp=4)
    passed = 0
    for i in range(1, len(CUM)):
        sx = Fx + i * DXN - wx
        if -40 < sx < W + 40:
            cv2.circle(fr, (int(sx), int(gyf(sx))), 13, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(fr, (int(sx), int(gyf(sx))), 13, INK, 4, cv2.LINE_AA)
        if wx >= i * DXN - 6:
            passed = i
    st = 1 - ss((t - 21.0) / 0.5)
    figure2(fr, V2PH[f], Fx, gyf, INK, w=0.0, stride=st, raise_k=ss((t - 21.6) / 0.6), load=False)
    tot = CUM[passed]
    vcol = GREEN if tot > 0 else (RED if tot < 0 else INK)
    counter(fr, t, 'TOTAL EN R', ('%+dR' % tot) if tot != 0 else '0R', vcol)
    hook(fr, t, [('Piensa en R,', INK), ('no en', INK), ('dólares.', RED)], 3.2)
    a = ss((t - 3.5) / 0.4) * (1 - ss((t - 5.8) / 0.4))
    pill(fr, '1R = lo que arriesgas', FBLD, 62, W / 2, 520, a, INK, None, 0.92 + 0.08 * min(spring(t - 3.5, 0.4), 1.05))
    shakes = []
    for i in range(1, len(CUM)):
        ti = TS2 + 0.0 + (i * DXN) / VSP + 0.5 + 0.0
        # arrival time approx (ease-in offset .25s)
        ti = TS2 + 0.25 + i * DXN / VSP
        d = t - (ti - 0.3)
        if 0 <= d < 1.9:
            a = ss(d / 0.3) * (1 - ss((d - 1.5) / 0.4))
            win = RSEQ[i - 1] > 0
            cw, chh = 460, 200
            cx = W / 2
            card(fr, cx - cw / 2, 480, cw, chh, 48, alpha=a, scale=0.9 + 0.1 * min(spring(d, 0.4), 1.05), tint=(14, 14, 16) if win else None)
            ctext(fr, '%+dR' % RSEQ[i - 1] if win else '-%dR' % abs(RSEQ[i - 1]), FBLK, 92, (255, 255, 255) if win else RED, cx, 498, alpha=a)
            ctext(fr, NOTE[i - 1], FMED, 30, (200, 200, 205) if win else MUTE, cx, 600, alpha=a, sp=0)
            shakes.append(ti) if False else None
    closing(fr, t, 21.6, '1R es lo que arriesgas.', ['Así comparas', 'cualquier trade.'], 25.0)
    return finish(fr, t, f, T2)


# =============================================================== V4  pérdida diaria (gauge)
T4 = 27.0
LOSS4 = [5.2, 8.4, 11.6]
SIGN_T = 15.0


def gauge_p(t):
    p = sum(ss((t - (x + 0.9)) / 0.6) for x in LOSS4) / 3.0
    return p * (1 - ss((t - 20.2) / 0.9))


def v4_cad(t):
    arrive = ss((t - 14.2) / 0.8)
    run = ss((t - 3.4) / 0.5) * (1 - arrive)
    run2 = ss((t - 21.6) / 0.6) * (1 - ss((t - 24.0) / 0.6))
    return 1.4, 130 * (run + run2 * 0.0)


V4PH, V4POS = build_cad(T4, v4_cad)


def draw_gauge(fr, t, p):
    cx, cy, R = W // 2, 440, 205
    card(fr, W / 2 - 330, 140, 660, 410, 64, alpha=min(1, t / 0.3), scale=0.92 + 0.08 * spring(t, 0.5))
    ctext(fr, 'PÉRDIDA DEL DÍA', FMONO, 24, MUTE, W / 2, 168, alpha=1, sp=6)
    n = 60
    for i in range(n):
        a0 = 180 + i * 180 / n
        c = SHADE((60, 200, 120), (240, 70, 70), i / (n - 1)) if i / (n - 1) < 0.5 else SHADE((245, 170, 30), (240, 70, 70), (i / (n - 1) - 0.5) * 2)
        if i / (n - 1) < 0.5:
            c = SHADE((60, 200, 120), (245, 170, 30), (i / (n - 1)) * 2)
        cv2.ellipse(fr, (cx, cy), (R, R), 0, a0, a0 + 180 / n + 1.2, tuple(int(v) for v in c), 34, cv2.LINE_AA)
    ang = math.radians(180 + 180 * p)
    tip = (cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang))
    line(fr, (cx, cy), tip, INK, 9)
    cv2.circle(fr, (cx, cy), 20, tuple(int(c) for c in INK), -1, cv2.LINE_AA)
    vcol = mixc(INK, RED, p)
    ctext(fr, '%d%% del límite' % round(100 * p), FBLK, 64, vcol, W / 2, 462, alpha=1)


def v4(t, f):
    wx = V4POS[f]
    gyf = lambda x: FY
    Fx = 400
    night = ss((t - 16.2) / 1.2) * (1 - ss((t - 19.4) / 1.5))
    dawn = ss((t - 19.4) / 1.5)

    def back(fr):
        if night > 0.02:
            m = tuple(int(235 - 20 * night * 0 ) for _ in range(3))
            cv2.circle(fr, (860, 820), 70, (250, 250, 255), -1, cv2.LINE_AA)
            cv2.circle(fr, (835, 800), 62, tuple(int(v) for v in (232, 233, 238)), -1, cv2.LINE_AA)
            tint(fr, (0, 0, 0), 0) if False else None
        if dawn > 0.02 and t < 23.5:
            sy = 1050 - 330 * dawn
            glow(fr, 860, sy, (255, 200, 110), 0.5 * dawn * (1 - ss((t - 22.0) / 1.5)))
            cv2.circle(fr, (860, int(sy)), 62, (255, 190, 80), -1, cv2.LINE_AA)
    fr = base(t, f, gyf, wx, back=back)
    p = gauge_p(t)
    nloss = sum(ss((t - (x + 0.9)) / 0.5) for x in LOSS4)
    w = nloss * (1 - ss((t - 15.2) / 0.4)) * 1.3
    sit = ss((t - 15.6) / 0.8) * (1 - ss((t - 21.4) / 0.8))
    # stop sign
    sa = ss((t - 12.0) / 0.5) * (1 - ss((t - 21.6) / 0.5))
    sx = Fx + 330 - 0  # sign sits fixed ahead; ground scrolls to make it approach
    sx = Fx + 330 + max(0.0, 900 - (wx - 0)) * 0 + (0 if t > 14.2 else max(0, (14.2 - t)) * 130)
    if sa > 0.02:
        pole = tuple(int(c * sa + 235 * (1 - sa)) for c in (90, 90, 98))
        line(fr, (sx, FY), (sx, FY - 300), pole, 10)
        oc = (sx, FY - 360)
        ptsr = [(oc[0] + 90 * math.cos(math.radians(22.5 + 45 * i)), oc[1] + 90 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        poly(fr, ptsr, (255, 255, 255), 5, True, tuple(int(c * sa + 235 * (1 - sa)) for c in RED))
        ctext(fr, 'STOP', FBLK, 54, (255, 255, 255), sx, oc[1] - 30, alpha=sa, sp=-1)
    # pebbles on back (three red chips)
    phi = 0.05 + 0.085 * w - 0.05 * sit
    hipy = FY - 112 * K * (1 - 0.72 * sit) + 4 * w * K
    hip = (Fx - 22 * K * sit, hipy)
    u = (math.sin(phi), -math.cos(phi)); r = (-math.cos(phi), -math.sin(phi))
    for k in range(3):
        tl = LOSS4[k] + 1.05
        cl = (hip[0] + u[0] * OFFS[k][0] + r[0] * OFFS[k][1], hip[1] + u[1] * OFFS[k][0] + r[1] * OFFS[k][1])
        if LOSS4[k] + 0.35 <= t < tl:
            e = ((t - (LOSS4[k] + 0.35)) / (tl - LOSS4[k] - 0.35)) ** 2
            pebble_at(fr, PEB[k][1], (cl[0], 720 + (cl[1] - 720) * e), 0.15 * k + (1 - e) * 1.2)
        elif tl <= t < 15.6:
            pebble_at(fr, PEB[k][1], cl, 0.15 * k)
            d = t - tl
            if d < 0.5:
                ring(fr, (cl[0], cl[1] + OFFS[k][2] * 0.9), 30 + d * 420, (120, 120, 128), 0.45 * (1 - d / 0.5), 4)
        elif t >= 15.6:
            tau = t - 15.6 - 0.25 * k
            if tau >= 0:
                dist = 90 * tau + 520 * tau * tau
                px = cl[0] - dist
                if px > -100:
                    pebble_at(fr, PEB[k][1], (px, FY - OFFS[k][2]), 0.15 * k - dist / OFFS[k][2])
    if w > 0.3:
        glow(fr, Fx - 30, FY - 230, (255, 90, 96), 0.35 * min(w / 3.5, 1) ** 1.3)
    stride = 1 - ss((t - 14.4) / 0.6) * (1 - ss((t - 21.4) / 0.6))
    stride = min(max(stride, 0), 1)
    body = mixc(INK, (190, 30, 44), min(w / 3.5, 1) * 0.9)
    figure2(fr, V4PH[f], Fx, gyf, body, w=w, stride=stride, sit=sit)
    # night/dawn overlay
    tint(fr, (30, 34, 70), 0.30 * night)
    draw_gauge(fr, t, p)
    hook(fr, t, [('Tu límite', INK), ('no se negocia.', RED)], 3.2)
    for k in range(3):
        d = t - LOSS4[k]
        if 0 <= d < 1.7:
            a = ss(d / 0.3) * (1 - ss((d - 1.3) / 0.4))
            pill(fr, 'pérdida %d' % (k + 1), FBLD, 62, W / 2, 620, a, RED, RED, 0.9 + 0.1 * min(spring(d, 0.4), 1.05))
    a = ss((t - 15.6) / 0.4) * (1 - ss((t - 18.6) / 0.4))
    pill(fr, 'Día terminado.', FBLD, 66, W / 2, 620, a, INK, RED)
    a = ss((t - 20.2) / 0.4) * (1 - ss((t - 22.4) / 0.4))
    pill(fr, 'Mañana hay otro día.', FBLD, 62, W / 2, 620, a, INK, GREEN)
    closing(fr, t, 22.8, 'Al llegar a tu límite,', ['tu día', 'terminó.'], 26.2)
    return finish(fr, t, f, T4, [x + 1.05 for x in LOSS4])


# =============================================================== V5  checklist (gates)
T5 = 25.2
STOPS = [5.8, 10.2, 14.6]
QS = ['¿Está en mi horario?', '¿Es mi setup?', '¿Cabe en mi riesgo de hoy?']
PASS = [True, True, False]


def v5_speed(t):
    mv = ss((t - 3.0) / 0.5)
    for i, s0 in enumerate(STOPS):
        if i < 2:
            mv *= 1 - ss((t - (s0 - 0.5)) / 0.5) * (1 - ss((t - (s0 + 1.9)) / 0.5))
        else:
            mv *= 1 - ss((t - (s0 - 0.5)) / 0.5)
    return mv


def v5_cad(t):
    return 1.7, 200 * v5_speed(t)


V5PH, V5POS = build_cad(T5, v5_cad)
V5G = [V5POS[int((s0 - 0.0) * FPS)] + 280 for s0 in STOPS]


def v5(t, f):
    wx = V5POS[f]
    Fx = 360
    gyf = lambda x: FY
    fr = base(t, f, gyf, wx)
    verdict = []
    for i, s0 in enumerate(STOPS):
        gx = V5G[i] - wx + Fx
        v = ss((t - (s0 + 1.1)) / 0.4)
        if gx > -200 and gx < W + 200:
            col = INK if v < 0.05 else (GREEN if PASS[i] else RED)
            line(fr, (gx, FY), (gx, FY - 230), (90, 90, 98), 14)
            piv = (gx, FY - 200)
            ang = math.radians(78) * v if PASS[i] else (math.radians(6) * math.sin(t * 40) * v * (1 - ss((t - (s0 + 2.0)) / 0.4)))
            tip = (piv[0] - 170 * math.cos(ang), piv[1] - 170 * math.sin(ang))
            line(fr, piv, tip, col, 12)
            for q in range(1, 4):
                mid = (piv[0] - 170 * q / 4 * math.cos(ang), piv[1] - 170 * q / 4 * math.sin(ang))
                cv2.circle(fr, (int(mid[0]), int(mid[1])), 5, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(fr, (int(gx), int(FY - 236)), 14, tuple(int(c) for c in col if True), -1, cv2.LINE_AA)
    figure2(fr, V5PH[f], Fx, gyf, INK, w=0.0, stride=v5_speed(t), load=False)
    # checklist card (top)
    ch = 90 + 3 * 100
    ca = min(1, max(0, (t - 3.3) / 0.3)) * (1 - ss((t - 19.4) / 0.3))
    card(fr, 60, 150, 960, ch, 56, alpha=ca, scale=0.92 + 0.08 * spring(t - 3.3, 0.5))
    for i in range(3):
        yy = 150 + 45 + i * 100
        v = ss((t - (STOPS[i] + 1.1)) / 0.4)
        cx0, cy0 = 126, yy + 35
        if ca < 0.05:
            continue
        if v < 0.05:
            pts = rr_pts(64, 64, 18) + np.array([cx0 - 32, cy0 - 32], np.float32)
            poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (52, 96, 235))
            ctext(fr, str(i + 1), FBLD, 36, (255, 255, 255), cx0, cy0 - 20, alpha=1, sp=0)
        else:
            (tick if PASS[i] else cross)(fr, cx0, cy0, GREEN if PASS[i] else RED, 1.0, 0.95)
        colr = INK if (v < 0.05 or PASS[i]) else RED
        text(fr, QS[i], FSEMI, 50, colr, x=190, y=yy + 6, alpha=1, spacing=-2)
    hook(fr, t, [('Tu checklist', INK), ('antes de entrar.', RED)], 3.0)
    for i, s0 in enumerate(STOPS):
        d = t - (s0 + 0.0)
        if 0 <= d < 2.3:
            a = ss(d / 0.3) * (1 - ss((d - 1.9) / 0.4)) if i < 2 else ss(d / 0.3)
            dotc = (140, 140, 148) if d < 1.1 else (GREEN if PASS[i] else RED)
            pill(fr, QS[i], FBLD, 54, W / 2, 620, a * (1 if i < 2 else 1 - ss((t - 17.2) / 0.4)), INK if (d < 1.1 or PASS[i]) else RED, dotc, 0.92 + 0.08 * min(spring(d, 0.4), 1.05))
    a = ss((t - 17.0) / 0.4) * (1 - ss((t - 19.2) / 0.4))
    pill(fr, 'Hoy no es tu trade.', FBLD, 62, W / 2, 620, a, INK, RED)
    closing(fr, t, 19.6, 'Si no cumple,', ['no es', 'tu trade.'], 24.0)
    return finish(fr, t, f, T5, [])


# =============================================================== V6  mismo riesgo siempre
T6 = 24.0
WL = [1, 0, 1, 0, 0, 1, 0, 1]
EMO = [1, 1.5, 1, 2, 3, 1, 2.5, 1]
PAY = 1.5
TB = [4.6 + 1.3 * k for k in range(8)]


def v6_cad(t):
    return 1.5, 120 * ss((t - 2.8) / 0.6) * (1 - ss((t - 18.0) / 0.6))


V6PH, V6POS = build_cad(T6, v6_cad)


def lane(fr, t, y, title, risks, tot_text, tot_col, show_tot):
    card(fr, 60, y, 960, 300, 56, alpha=min(1, (t - 3.6) / 0.3), scale=0.94 + 0.06 * min(spring(t - 3.6, 0.5), 1.05))
    if t < 3.6:
        return
    ctext(fr, title.upper(), FMONO, 24, MUTE, 330, y + 34, alpha=1, sp=6)
    ctext(fr, 'WIN RATE 50%', FMONO, 22, (150, 150, 158), 760, y + 34, alpha=1, sp=5)
    base_y = y + 262
    for k in range(8):
        d = t - TB[k]
        if d < 0:
            continue
        hgt = 50 * risks[k] * min(spring(d, 0.45), 1.08)
        x0 = 112 + k * 100
        win = WL[k] == 1
        col = GREEN if win else RED
        pts = rr_pts(72, max(hgt, 14), 12) + np.array([x0, base_y - max(hgt, 14)], np.float32)
        poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, col)
        val = (PAY * risks[k]) if win else -risks[k]
        ctext(fr, ('%+.1f' % val).replace('+', '+'), FMED, 24, col, x0 + 36, base_y - max(hgt, 14) - 34, alpha=min(1, d / 0.3), sp=0)
    if show_tot > 0.02:
        ctext(fr, tot_text, FBLK, 88, tot_col, 870, y + 60, alpha=show_tot)


def v6(t, f):
    wx = V6POS[f]
    gyf = lambda x: FY
    fr = base(t, f, gyf, wx)
    figure2(fr, V6PH[f], 380, gyf, INK, w=0.0, stride=ss((t - 2.8) / 0.6) * (1 - ss((t - 18.0) / 0.6)), raise_k=ss((t - 18.4) / 0.6), load=False)
    fixed = [1] * 8
    tot_f = sum((PAY * 1) if WL[k] else -1 for k in range(8))
    tot_e = sum((PAY * EMO[k]) if WL[k] else -EMO[k] for k in range(8))
    sh = ss((t - 15.2) / 0.4)
    lane(fr, t, 370, 'Riesgo fijo', fixed, '%+dR' % round(tot_f), GREEN, sh)
    lane(fr, t, 690, 'Riesgo según emoción', EMO, '-%dR' % abs(round(tot_e)), RED, sh)
    hook(fr, t, [('Mismo riesgo,', INK), ('siempre.', RED)], 3.2)
    a = ss((t - 15.8) / 0.4) * (1 - ss((t - 18.0) / 0.4))
    pill(fr, 'mismos trades, otro resultado', FBLD, 52, W / 2, 1020, a, INK, None)
    closing(fr, t, 18.6, 'Mismo riesgo,', ['estadísticas que', 'dicen la verdad.'], 23.0)
    return finish(fr, t, f, T6, [])


VIDS = {'v1': (T1, v1, 'riesgo_por_operacion'), 'v2': (T2, v2, 'piensa_en_R'), 'v4': (T4, v4, 'perdida_diaria'),
        'v5': (T5, v5, 'checklist'), 'v6': (T6, v6, 'mismo_riesgo')}


def render(key, part):
    T, fn, name = VIDS[key]
    nf = int(round(T * FPS)); mid = nf // 2
    f0, f1 = (0, mid) if part == 0 else (mid, nf)
    tmp = f'/home/claude/work/{key}_{part}.tmp.mp4'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30', '-r', str(FPS), '-f', 'mp4', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(fn(f / FPS, f).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, f'/home/claude/work/{key}_{part}.mp4')
    print(key, part, rc)


if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        key = sys.argv[2]
        T, fn, name = VIDS[key]
        for t in [float(x) for x in sys.argv[3:]]:
            Image.fromarray(fn(t, int(round(t * FPS)))).save(f'/home/claude/work/{key}_{t:05.2f}.png')
    else:
        render(sys.argv[1], int(sys.argv[2]))
