from lib4 import *
T = 24.0
FX = 490
GX = 790; GH = 300; GT = FY - GH; GWT = 230; GWB = 170
WATER = (150, 190, 240); WEDGE = (90, 140, 220)
BIG = 4.3; BIGD = 1.6
DRIPS = [6.6 + 0.85 * i for i in range(4)]
CUPD = 0.8
R2 = 12.2
POURS2 = [12.8 + 0.88 * i for i in range(6)]
LOSS = 9.9

def gx_at(u, side):
    w = GWB + (GWT - GWB) * u
    return GX + side * w / 2

def glass(fr, lev, spill):
    lev = min(max(lev, 0), 1)
    poly(fr, [(gx_at(1, -1), GT), (gx_at(0, -1), FY), (gx_at(0, 1), FY), (gx_at(1, 1), GT)], INK, 0, True, (244, 247, 252))
    if lev > 0.005:
        yl = FY - 8 - (GH - 14) * lev
        u = (FY - yl) / GH
        pts = [(gx_at(0.03, -1) + 8, FY - 8), (gx_at(0.03, 1) - 8, FY - 8), (gx_at(u, 1) - 8, yl), (gx_at(u, -1) + 8, yl)]
        poly(fr, pts, WEDGE, 0, True, WATER)
        line(fr, pts[3], pts[2], WEDGE, 4, False)
    if spill > 0.01:
        for s in (-1, 1):
            x0 = gx_at(1, s)
            yb = GT + (FY - GT) * min(spill * 2.5, 1)
            line(fr, (x0, GT), (x0 + s * 18, yb), WATER, 14)
        rw = 60 + 260 * min(spill, 1)
        cv2.ellipse(fr, (GX, FY + 6), (int(rw), int(12 + 8 * min(spill, 1))), 0, 0, 360, WATER, -1, cv2.LINE_AA)
    poly(fr, [(gx_at(1, -1), GT), (gx_at(0, -1), FY), (gx_at(0, 1), FY), (gx_at(1, 1), GT)], INK, 6, True)
    line(fr, (gx_at(0.95, -1) + 16, GT + 30), (gx_at(0.3, -1) + 12, FY - 70), (255, 255, 255), 6)

def container(fr, c, ang, big):
    w1, w2, h = (140, 104, 116) if big else (60, 48, 64)
    pts = [(-w1 / 2, -h / 2), (w1 / 2, -h / 2), (w2 / 2, h / 2), (-w2 / 2, h / 2)]
    P = [rotp((c[0] + x, c[1] + y), c, ang) for x, y in pts]
    poly(fr, P, INK, 5, True, (214, 196, 170) if big else (250, 250, 252))
    if big:
        hp = [rotp((c[0] + 70 * math.cos(a), c[1] - h / 2 - 50 * math.sin(a)), c, ang) for a in np.linspace(0.1, math.pi - 0.1, 12)]
        poly(fr, hp, INK, 4, False)
    return P[1]

def pour(t, t0, dur, rest, big):
    """returns (pos, ang, stream_on)"""
    u = (t - t0) / dur
    if u <= 0 or u >= 1: return rest, 0.0, False
    tgt = (GX - (165 if big else 120), GT - (70 if big else 40))
    up = ss(u / 0.25) * (1 - ss((u - 0.8) / 0.2))
    tilt = ss((u - 0.22) / 0.2) * (1 - ss((u - 0.72) / 0.15))
    return lerp(rest, tgt, up), tilt * (1.9 if big else 1.7), tilt > 0.6

def floatlab(fr, txt, p, d, col=GREEN, dur=1.0, size=54):
    if 0 <= d < dur:
        a = ss(d / 0.15) * (1 - ss((d - dur + 0.3) / 0.3))
        ctext(fr, txt, FBLK, size, col, p[0], p[1] - 60 * d, alpha=a)

def pct_col(p):
    return RED if p > 40 else GREEN

def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= R2
    hip = (FX, FY - 129 * K); S, head = torso_pts(hip, 0.06)
    rest = (S[0] + 40, S[1] + 92 * K)
    held = rest; ang = 0.0; stream = False; big = True
    if not part2:
        bigp = ss((t - BIG - 0.45) / (BIGD * 0.4))
        lev = bigp
        n = sum(1 for d in DRIPS if t >= d + 0.5)
        spill = 0.45 * ss((t - BIG - 0.8) / 0.8) + 0.12 * sum(ss((t - d - 0.4) / 0.3) for d in DRIPS)
        glass(fr, lev, spill)
        if t < BIG + BIGD:
            held, ang, stream = pour(t, BIG, BIGD, rest, True)
            big = True
        else:
            big = False
            # bucket left on the ground
            container(fr, (FX - 120, FY - 58), 0.0, True)
            for d in DRIPS:
                if d <= t < d + CUPD:
                    held, ang, stream = pour(t, d, CUPD, rest, False)
        lip = container(fr, held, ang, big) if (t >= 0) else None
        if stream:
            line(fr, lip, (GX - 40, GT + 30), WATER, 26 if big else 9)
        floatlab(fr, '+$2,400', (GX + 90, GT - 150), t - BIG - 1.0, GREEN, 1.4, 60)
        for d in DRIPS:
            floatlab(fr, '+$150', (GX + 60, GT - 60), t - d - 0.5, GREEN, 0.8, 46)
        hands = [(S[0] + 2, S[1] + 98 * K), (held[0] - 30, held[1] - 10)] if big else [(S[0] + 2, S[1] + 98 * K), (held[0] - 10, held[1])]
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
        mood = 'happy' if t < LOSS - 0.2 else 'wide'
        face(fr, head, 1, mood)
        emote(fr, head, 'spark', ss((t - BIG - 1.0) / 0.3) * (1 - ss((t - BIG - 2.4) / 0.3)), t)
        emote(fr, head, '!', ss((t - LOSS) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
        tot = 0; best = 0
        if t >= BIG + 1.0: tot = 2400 + 150 * n; best = 2400
    else:
        n = sum(1 for p in POURS2 if t >= p + 0.5)
        lev = sum(ss((t - p - 0.3) / 0.35) for p in POURS2) / 6
        glass(fr, lev, 0)
        for p in POURS2:
            if p <= t < p + CUPD:
                held, ang, stream = pour(t, p, CUPD, rest, False)
        lip = container(fr, held, ang, False)
        if stream:
            line(fr, lip, (GX - 40, GT + 30), WATER, 9)
        for p in POURS2:
            floatlab(fr, '+$500', (GX + 60, GT - 60), t - p - 0.5, GREEN, 0.8, 46)
        hands = [(S[0] + 2, S[1] + 98 * K), (held[0] - 10, held[1])]
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
        done = t >= POURS2[-1] + 0.9
        face(fr, head, 1, 'happy' if done else 'calm')
        emote(fr, head, 'calm', ss((t - 12.9) / 0.3) * (1 - ss((t - 15.6) / 0.3)), t)
        emote(fr, head, 'spark', ss((t - POURS2[-1] - 0.9) / 0.3) * (1 - ss((t - 18.2) / 0.3)), t)
        tot = 500 * n; best = 500 if n else 0
    if t > 3.4:
        if tot:
            pc = round(100 * best / tot)
            L = ('TOTAL', '$%s' % format(tot, ','), INK)
            Rr = ('MEJOR DÍA', '%d%%' % pc, pct_col(pc))
        else:
            L = ('TOTAL', '$0', MUTE); Rr = ('MEJOR DÍA', '—', MUTE)
        stat2(fr, t - 3.4, L, Rr, a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.0) / 0.3) * (1 - ss((t - 5.6) / 0.3))
    pill(fr, '“Hoy me la juego toda”', FBLD, 56, W / 2, 440, a, INK, RED)
    a = ss((t - 5.8) / 0.3) * (1 - ss((t - 6.8) / 0.3))
    pill(fr, 'Un día de +$2,400', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 7.0) / 0.3) * (1 - ss((t - 9.5) / 0.3))
    pill(fr, 'Luego 4 días de +$150', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 9.7) / 0.25) * (1 - ss((t - 10.9) / 0.25))
    pill(fr, 'Regla de consistencia: 40%', FBLD, 52, W / 2, 440, a, RED, None)
    a = ss((t - 11.0) / 0.25) * (1 - ss((t - 12.0) / 0.3))
    pill(fr, 'Su mejor día: 80%. No cobra.', FBLD, 52, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otra vez. Mismos $3,000.', FBLD, 54, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.6) / 0.3) * (1 - ss((t - 16.6) / 0.3))
    pill(fr, '“Un vaso a la vez”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.8) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, '6 días de $500. Cumple.', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'La cuenta no premia un gran día,', ['premia muchos', 'días normales.'], 23.0)
    hook2(fr, t, 'GOTAS · 10', [('Ganó $3,000', INK), ('y aun así', INK), ('no cobró.', RED)], 3.1)
    return finish(fr, t, f, T, [LOSS + 0.1])

if __name__ == '__main__':
    cli(v, T, 'p10', 'gotas')
