import numpy as np, cv2, math, sys, os, subprocess
sys.path.insert(0, '/home/claude/work')
from vids import *
BLUE = (45, 105, 235)
GY = lambda x: FY
T7 = 35.8
FAR = (150, 150, 158)

def pick(c, cx, out=True):
    return max(c, key=lambda p: abs(p[0] - cx)) if out else min(c, key=lambda p: abs(p[0] - cx))

def head_draw(fr, head, body, hr):
    cv2.circle(fr, (int(head[0]), int(head[1])), hr, tuple(int(c) for c in body), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (int(head[0]), int(head[1])), (hr - 9, hr - 9), 0, 200, 262, (235, 235, 240), 3, cv2.LINE_AA)

# ---------- front view lifter
def front_fig(fr, cx, gy, drop, lift, body=INK, hand_free=None, hs=0.0):
    hip = (cx, gy - 190 + drop)
    S = (cx, hip[1] - 175 + drop * 0.12)
    for sg in (-1, 1):
        foot = (cx + sg * 85, gy)
        kn = pick(ik(hip, foot, 100, 100, 1), cx)
        line(fr, hip, kn, body, 12); line(fr, kn, foot, body, 12)
        line(fr, foot, (foot[0] + sg * 26, foot[1]), body, 12)
    line(fr, hip, S, body, 13)
    line(fr, (cx - 58, S[1]), (cx + 58, S[1]), body, 12)
    for sg in (-1, 1):
        sh = (cx + sg * 58, S[1])
        hand = (cx + sg * 100, S[1] - 10 - 165 * lift) if hand_free is None else (cx + sg * hand_free[0], S[1] + hand_free[1])
        el = pick(ik(sh, hand, 95, 95, 1), cx)
        line(fr, sh, el, body, 11); line(fr, el, hand, body, 11)
    line(fr, S, (S[0] + hs * 0.4, S[1] - 34), body, 11)
    head_draw(fr, (cx + hs, S[1] - 78), body, 46)
    return S

def barbell(fr, cx, y, big, a=1.0, sc=1.0):
    ph = (260 if big else 150) * sc
    line(fr, (cx - 340, y), (cx + 340, y), (92, 92, 100), 9)
    for sg in (-1, 1):
        for j, off in enumerate((250, 300)):
            if not big and j == 1:
                continue
            x = cx + sg * off
            hh = ph * (1 - 0.18 * j)
            pts = rr_pts(44, hh, 14) + np.array([x - 22, y - hh / 2], np.float32)
            poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (56, 56, 64) if not big else (190, 50, 56))
            line(fr, (x - 12, y - hh / 2 + 16), (x - 12, y + hh / 2 - 16), (110, 110, 120) if not big else (230, 120, 125), 4, False)

# ---------- running figure
def run_fig(fr, ph, Fx, gy, body=INK, k=K):
    lean = 0.20
    bob = 14 * k * abs(math.sin(ph))
    hip = (Fx, gy(Fx) - 112 * k * 0.9 - bob)
    u = (math.sin(lean), -math.cos(lean))
    S = (hip[0] + u[0] * 125 * k, hip[1] + u[1] * 125 * k)
    head = (S[0] + math.sin(lean + 0.08) * 78 * k, S[1] - math.cos(lean + 0.08) * 78 * k)
    thk = int(11 * k); thk2 = int(9 * k)
    legs = []
    for s in (1, -1):
        pl = ph + (0 if s == 1 else math.pi)
        fx = Fx + 95 * k * math.sin(pl)
        fy = gy(fx) - 80 * k * max(0, math.cos(pl)) ** 0.8
        kn = ik(hip, (fx, fy), 66 * k, 66 * k, -1)[0]
        legs.append((kn, (fx, fy)))
    def arm(side):
        pa = ph + (math.pi if side == 0 else 0)
        hand = (S[0] + 20 * k + 62 * k * math.sin(pa), S[1] + 58 * k - 22 * k * math.cos(pa))
        return ik(S, hand, 54 * k, 54 * k, 1)[0], hand
    far = tuple(c + (150 - c) * 0.45 for c in body)
    kn, ft = legs[1]; line(fr, hip, kn, far, thk); line(fr, kn, ft, far, thk)
    el, hd = arm(1); line(fr, S, el, far, thk2); line(fr, el, hd, far, thk2)
    line(fr, hip, S, body, thk + 1)
    kn, ft = legs[0]; line(fr, hip, kn, body, thk); line(fr, kn, ft, body, thk)
    el, hd = arm(0); line(fr, S, el, body, thk2); line(fr, el, hd, body, thk2)
    line(fr, S, (S[0] + math.sin(lean + 0.08) * 34 * k, S[1] - math.cos(lean + 0.08) * 34 * k), body, thk2)
    head_draw(fr, head, body, int(38 * k))

# ---------- standing figure (side) watching right
def stand_fig(fr, Fx, gy, body=INK, nod=0.0, shake=0.0, k=K, arm_up=0.0):
    hip = (Fx, gy(Fx) - 129 * k)
    S = (hip[0] + 4, hip[1] - 125 * k)
    head = (S[0] + 78 * k * 0.06 + shake, S[1] - 78 * k + nod)
    far = tuple(c + (150 - c) * 0.45 for c in body)
    for s, col in ((-1, far), (1, body)):
        foot = (Fx + s * 22 * k, gy(Fx))
        kn = ik(hip, foot, 66 * k, 66 * k, -1)[0]
        line(fr, hip, kn, col, int(11 * k)); line(fr, kn, foot, col, int(11 * k))
        line(fr, foot, (foot[0] + 22, foot[1]), col, int(11 * k))
    line(fr, hip, S, body, int(12 * k))
    for s, col in ((-1, far), (1, body)):
        hand = (S[0] + 6 * k * s + 30 * arm_up, S[1] + (98 - 150 * arm_up) * k)
        el = ik(S, hand, 54 * k, 54 * k, 1)[0]
        line(fr, S, el, col, int(9 * k)); line(fr, el, hand, col, int(9 * k))
    line(fr, S, (head[0] - shake * 0.5, head[1] + 44 * k - nod * 0.5), body, int(9 * k))
    head_draw(fr, head, body, int(38 * k))

# =============================================================== scene A  pesa
RT = [4.0, 5.6, 7.2]; RP = 1.6
BIG0 = 8.8; TRY0 = 9.6; CRASH = 11.0; SWAP = 12.2
def rep_u(t):
    out = 0.0
    for r0 in RT:
        d = (t - r0) / RP
        if 0 <= d <= 1:
            out = 0.5 - 0.5 * math.cos(2 * math.pi * d)
    return out
def sceneA(t, f):
    fr = base(t, f, GY, 0.0)
    cx = W // 2
    big = BIG0 <= t < SWAP
    if t < TRY0 or t >= SWAP:
        lift = rep_u(t) if t < BIG0 else (rep_u(t - 9.0 + 0.0) if False else 0.0)
        if t >= SWAP + 0.4:
            lift = 0.5 - 0.5 * math.cos(2 * math.pi * min((t - SWAP - 0.4) / RP, 1))
        trem = 0
    drop = 0.0; hs = 0.0; hand_free = None
    if t < TRY0 or t >= SWAP:
        lift = rep_u(t) if t < BIG0 else 0.0
        if t >= SWAP + 0.4:
            lift = 0.5 - 0.5 * math.cos(2 * math.pi * min((t - SWAP - 0.4) / RP, 1))
        if BIG0 <= t < TRY0:
            lift = 0.0
    elif t < CRASH:
        u = (t - TRY0) / (CRASH - TRY0)
        lift = 0.34 * ss(u * 1.5) + 0.02 * math.sin(t * 55) * u
        drop = 40 * ss(u)
        hs = 5 * math.sin(t * 50) * u
    else:
        lift = 0.0; drop = 58 * ss((t - CRASH) / 0.25) * (1 - ss((t - SWAP + 0.4) / 0.4)); hand_free = (150, 110)
    gy = FY
    Sy = gy - 190 + drop - 175 + drop * 0.12
    if t < CRASH or t >= SWAP:
        hy = Sy - 10 - 165 * lift
        by = hy
        by = by if not big else by
        if t >= SWAP:
            pass
    else:
        d = t - CRASH
        bar_floor = gy - 130
        by = (Sy - 10 - 165 * 0.34) + min(0.5 * 2600 * d * d, 1e4)
        by = min(by, bar_floor)
        if by >= bar_floor - 1 and d > 0.05:
            by = bar_floor - 22 * max(0, math.exp(-(d - 0.35) / 0.12) * math.sin((d - 0.35) * 28)) if d > 0.35 else bar_floor
        hand_free = (150, 110) if d > 0.12 else None
    sc_pop = spring(t - BIG0, 0.45) if big else 1.0
    if t >= SWAP:
        by_draw = hy if False else (Sy - 10 - 165 * lift)
        if t < SWAP + 0.4:
            by_draw = gy - 75
    elif t < CRASH:
        by_draw = Sy - 10 - 165 * lift
        if BIG0 <= t < TRY0:
            by_draw = Sy - 10 + 0
    else:
        by_draw = by
    # bar start resting on floor at the very beginning
    if t < 3.6:
        by_draw = gy - 75 * (1 if True else 0)
        lift = 0.0
    elif t < RT[0]:
        by_draw = (gy - 75) + ((Sy - 10) - (gy - 75)) * ss((t - 3.6) / 0.4)
    free = hand_free
    if t < RT[0] and t < 3.6:
        free = (130, 100)
    S = front_fig(fr, cx + 4 * math.sin(t * 55) * (1 if TRY0 < t < CRASH else 0), gy, drop, lift, INK, free if (t >= CRASH and t < SWAP) or t < 3.6 else None, hs)
    barbell(fr, cx, by_draw, big, 1.0, 0.92 + 0.08 * min(sc_pop, 1.08))
    # counter
    reps = sum(1 for r0 in RT if t >= r0 + RP / 2)
    if t < BIG0 + 0.2 or t >= SWAP:
        a = min(1, (t - 3.2) / 0.3) * (1 - ss((t - (BIG0)) / 0.3)) if t < SWAP else 0
        if a > 0.01:
            counter(fr, t - 3.2, 'REPS CON BUENA FORMA', str(reps), GREEN if reps else INK, a=a)
    for i, r0 in enumerate(RT):
        d = t - (r0 + RP / 2)
        if 0 <= d < 1.0:
            tick(fr, 540 + (i - 1) * 90, 700, GREEN, ss(d / 0.2) * (1 - ss((d - 0.7) / 0.3)), 0.8 + 0.2 * min(spring(d, 0.4), 1.1))
    a = ss((t - 3.6) / 0.4) * (1 - ss((t - 6.9) / 0.4))
    pill(fr, 'Peso que controlas', FBLD, 60, W / 2, 520, a, INK, GREEN)
    a = ss((t - BIG0) / 0.3) * (1 - ss((t - CRASH) / 0.3))
    pill(fr, 'Peso que te rompe', FBLD, 60, W / 2, 520, a, INK, RED, 0.92 + 0.08 * min(sc_pop, 1.08))
    a = ss((t - CRASH - 0.3) / 0.3) * (1 - ss((t - SWAP - 0.6) / 0.4))
    pill(fr, 'Se pierde la forma', FBLD, 60, W / 2, 520, a, RED, None)
    a = ss((t - SWAP - 0.6) / 0.4)
    pill(fr, 'Mismo peso. Cada rep.', FBLD, 60, W / 2, 520, a, INK, GREEN)
    return fr

# =============================================================== scene B  correr
def b_cad(t):
    run = ss((t - 13.0) / 0.8) * (1 - 0.0 * ss((t - 21.5) / 1.0))
    return 2.6, 330 * run * (1 - 0.35 * ss((t - 17.2) / 0.6) * (1 - ss((t - 19.8) / 0.8)))
BPH, BPOS = build_cad(T7, b_cad)
DAY0 = 13.9; DAYD = 0.78; ND = 10
RAIN = (16.9, 20.6)
def calendar(fr, t, a):
    d0 = t - 13.0
    card(fr, 90, 150, 900, 300, 56, alpha=min(1, d0 / 0.3) * a, scale=0.94 + 0.06 * min(spring(d0, 0.5), 1.05))
    ndone = int(max(0, min(ND, (t - DAY0) / DAYD + 1)))
    ctext(fr, 'CONSTANCIA', FMONO, 24, MUTE, W / 2, 176, alpha=min(1, d0 / 0.5) * a, sp=6)
    ctext(fr, 'DÍA %d' % max(ndone, 1), FBLK, 92, INK, W / 2, 205, alpha=min(1, d0 / 0.5) * a)
    x0 = 149
    for i in range(ND):
        x = x0 + i * 80; y = 362
        pts = rr_pts(62, 62, 18) + np.array([x, y], np.float32)
        done = t >= DAY0 + i * DAYD
        poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (228, 244, 236) if done else (226, 226, 230))
        if done:
            dd = t - (DAY0 + i * DAYD)
            tick(fr, x + 31, y + 31, GREEN, ss(dd / 0.2) * a, 0.62 * (0.8 + 0.2 * min(spring(dd, 0.35), 1.1)))
        elif i == ndone:
            cv2.polylines(fr, [np.array(pts, np.int32)], True, INK, 3, cv2.LINE_AA)
def rain(fr, t, f):
    k = ss((t - RAIN[0]) / 0.7) * (1 - ss((t - RAIN[1]) / 0.7))
    if k <= 0.01:
        return
    tint(fr, (118, 132, 160), 0.2 * k)
    r = np.random.RandomState(3)
    xs = r.rand(120) * (W + 400); ys = r.rand(120) * H; sp = 1400 + r.rand(120) * 900
    for x, y0, v in zip(xs, ys, sp):
        y = (y0 + v * t) % (H + 100) - 50
        xx = x - 0.35 * (y + 50) - 100 + 0.0
        cv2.line(fr, (int(xx), int(y)), (int(xx - 14), int(y + 44)), (235, 238, 245), 2, cv2.LINE_AA)
def sceneB(t, f):
    wx = BPOS[f]
    fr = base(t, f, GY, wx)
    run_fig(fr, BPH[f], 420, GY, INK)
    rain(fr, t, f)
    calendar(fr, t, 1.0)
    a = ss((t - 13.6) / 0.4) * (1 - ss((t - 16.2) / 0.4))
    pill(fr, 'Cada día cuenta', FBLD, 60, W / 2, 520, a, INK, GREEN)
    a = ss((t - 17.0) / 0.4) * (1 - ss((t - 18.6) / 0.4))
    pill(fr, 'Hoy no hay ganas', FBLD, 60, W / 2, 520, a, INK, RED)
    a = ss((t - 18.8) / 0.4) * (1 - ss((t - 21.2) / 0.4))
    pill(fr, 'Sales igual. Es el plan.', FBLD, 60, W / 2, 520, a, INK, GREEN)
    a = ss((t - 21.4) / 0.4) * (1 - ss((t - 23.0) / 0.4))
    pill(fr, 'Tu plan no depende del ánimo', FBLD, 54, W / 2, 520, a, INK, None)
    return fr

# =============================================================== scene C  stop
C0 = 22.8
ENT, STP, TGT = 450, 560, 230
CAND = [(450, 470, 444, 476), (470, 455, 450, 478), (455, 492, 450, 498), (492, 478, 470, 500), (478, 515, 474, 522),
        (515, 500, 492, 524), (500, 536, 496, 544), (536, 524, 518, 546), (524, 552, 520, 558), (552, 566, 548, 574)]
CT0 = 24.4; CTD = 0.42
TEMPT = 25.4; NO = 27.0; TOUCH = CT0 + CTD * 10 + 0.1
def dline(fr, y, x0, x1, col, th=3, a=1.0):
    ov = fr.copy()
    for x in range(int(x0), int(x1), 30):
        cv2.line(ov, (x, int(y)), (min(x + 16, int(x1)), int(y)), col, th, cv2.LINE_AA)
    return cv2.addWeighted(ov, a, fr, 1 - a, 0)
def sceneC(t, f):
    fr = base(t, f, GY, 0.0)
    d = t - C0
    ex = 1 - ss((t - 30.8) / 0.4)
    card(fr, 100, 170, 880, 540, 52, alpha=min(1, d / 0.3) * ex, scale=0.94 + 0.06 * min(spring(d, 0.5), 1.05))
    if d > 0.4 and ex > 0.01:
        x0, x1 = 150, 930
        la = ss((t - (C0 + 0.8)) / 0.5) * ex
        for y, col, name in ((TGT, GREEN, 'OBJETIVO'), (ENT, BLUE, 'ENTRADA'), (STP, RED, 'STOP')):
            fr[:] = dline(fr, y, x0, x1, col, 3, la)
            ctext(fr, name, FMONO, 22, col, 215, y - 34, alpha=la, sp=4)
        for i, (o, c, h, l) in enumerate(CAND):
            dd = t - (CT0 + i * CTD)
            if dd < 0 or ex < 0.5:
                continue
            cx = 330 + i * 56
            col = GREEN if c < o else RED
            pp = min(1, dd / 0.3)
            cc = o + (c - o) * pp
            line(fr, (cx, h), (cx, l), col, 5, False)
            y0, y1 = min(o, cc), max(o, cc)
            pts = rr_pts(38, max(y1 - y0, 8), 6) + np.array([cx - 19, y0], np.float32)
            poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, col)
    # ghost stop
    gd = t - TEMPT
    shake = 0.0; nod = 0.0
    if 0 <= gd < NO - TEMPT:
        gy_ = STP + 90 * ss(gd / 0.9)
        fr[:] = dline(fr, gy_, 150, 930, (235, 130, 135), 3, 0.8)
        ctext(fr, '¿más abajo?', FMONO, 22, (235, 130, 135), 800, gy_ + 12, alpha=0.9, sp=3)
    if t >= NO:
        shake = 14 * math.sin((t - NO) * 28) * math.exp(-(t - NO) / 0.5)
    if t >= TOUCH + 0.1:
        nod = 10 * math.sin(min((t - TOUCH - 0.1) / 0.8, 1) * math.pi)
    stand_fig(fr, 420, GY, INK, nod, shake)
    # thought bubble
    a = ss((t - TEMPT) / 0.35) * (1 - ss((t - NO - 0.9) / 0.4))
    if a > 0.01:
        for j, (rx, ry, rr_) in enumerate(((480, 1000, 9), (515, 965, 14))):
            cv2.circle(fr, (rx, ry), rr_, (255, 255, 255), -1, cv2.LINE_AA)
        card(fr, 540, 890, 500, 130, 56, alpha=a, scale=0.92 + 0.08 * min(spring(t - TEMPT, 0.4), 1.05))
        ctext(fr, '¿Y si muevo el stop?', FBLD, 40, INK, 790, 934, alpha=a)
        if t >= NO:
            cross(fr, 1010, 905, RED, a, 1.0 * min(spring(t - NO, 0.4), 1.1))
    a = ss((t - 23.6) / 0.4) * (1 - ss((t - 26.0) / 0.4))
    pill(fr, 'Tu plan ya está escrito', FBLD, 56, W / 2, 760, a, INK, BLUE)
    a = ss((t - NO) / 0.35) * (1 - ss((t - TOUCH + 0.3) / 0.3))
    pill(fr, 'No se mueve', FBLD, 56, W / 2, 760, a, INK, RED)
    a = ss((t - TOUCH - 0.2) / 0.4) * (1 - ss((t - 30.8) / 0.4))
    pill(fr, '-1R. Plan cumplido.', FBLD, 56, W / 2, 760, a, RED, None)
    return fr

# =============================================================== main
def v7(t, f):
    if t < 13.4:
        fr = sceneA(t, f)
        if t > 12.9:
            k = ss((t - 12.9) / 0.5)
            fr = (fr.astype(np.float32) * (1 - k) + sceneB(t, f).astype(np.float32) * k).astype(np.uint8)
    elif t < 22.7:
        fr = sceneB(t, f)
    elif t < 23.3:
        k = ss((t - 22.7) / 0.6)
        fr = (sceneB(t, f).astype(np.float32) * (1 - k) + sceneC(t, f).astype(np.float32) * k).astype(np.uint8)
    else:
        fr = sceneC(t, f)
    hook(fr, t, [('La disciplina', INK), ('se entrena', INK), ('como músculo.', RED)], 3.2)
    closing(fr, t, 31.4, 'La disciplina no es ganas.', ['Es repetir', 'tu proceso.'], 35.0)
    return finish(fr, t, f, T7, [CRASH, TOUCH])

VIDS['v7'] = (T7, v7, 'disciplina')

if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        for t in [float(x) for x in sys.argv[2:]]:
            Image.fromarray(v7(t, int(round(t * FPS)))).save(f'/home/claude/work/v7_{t:05.2f}.png')
    else:
        key, part, n = 'v7', int(sys.argv[2]), int(sys.argv[3])
        nf = int(round(T7 * FPS)); a, b = nf * part // n, nf * (part + 1) // n
        tmp = f'/home/claude/work/v7_{part}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30', '-r', str(FPS), '-f', 'mp4', tmp], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(v7(f / FPS, f).tobytes())
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, f'/home/claude/work/v7_{part}.mp4')
        print('part', part)
