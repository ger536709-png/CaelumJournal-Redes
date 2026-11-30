from lib4 import *
T = 25.2
PUMPS = [3.9, 4.9, 5.8, 6.6, 7.35, 8.05, 8.7, 9.3, 9.85, 10.35]
POP = 11.0
PUMPS2 = [15.0, 15.9]
BX = 830; NOZ = FY - 170
def count(t):
    if t < 14.4:
        return sum(1 for p in PUMPS if t >= p + 0.3)
    return sum(1 for p in PUMPS2 if t >= p + 0.3)
def stroke(t, plist):
    for p in plist:
        d = t - p
        if 0 <= d < 0.55:
            return math.sin(math.pi * d / 0.55)
    return 0.0
def balloon(fr, t, n, wob):
    r = 46 + 21 * n + wob
    c = (BX + 4 * math.sin(t * 2.1), NOZ - r * 0.92)
    col = risk_col((n - 1) / 8)
    cv2.ellipse(fr, (int(c[0]), int(c[1])), (int(r * 0.92), int(r)), 0, 0, 360, tuple(int(x) for x in col), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (int(c[0]), int(c[1])), (int(r * 0.92), int(r)), 0, 0, 360, INK, 5, cv2.LINE_AA)
    ov = fr.copy()
    cv2.ellipse(ov, (int(c[0] - r * 0.35), int(c[1] - r * 0.4)), (int(r * 0.18), int(r * 0.32)), 30, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
    fr[:] = cv2.addWeighted(ov, 0.55, fr, 0.45, 0)
    poly(fr, [(BX - 14, NOZ + 2), (BX + 14, NOZ + 2), (BX, NOZ - 16)], INK, 0, True, tuple(int(x) for x in col))
    txt = 'x%d' % n
    ctext(fr, txt, FBLK, int(40 + 9 * n), (255, 255, 255), c[0], c[1] - (40 + 9 * n) * 0.55)
    return c, r
def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= 13.8
    n = count(t)
    # stand + hose
    line(fr, (BX, NOZ), (BX, FY), (90, 90, 98), 10)
    poly(fr, [(BX - 50, FY), (BX + 50, FY), (BX + 30, FY - 24), (BX - 30, FY - 24)], INK, 0, True, (90, 90, 98))
    PX = 520
    hose = [(PX + 30, FY - 20)] + [(PX + 30 + (BX - PX - 30) * u, FY - 20 + 60 * math.sin(math.pi * u) * -0.3) for u in np.linspace(0.1, 1, 12)]
    poly(fr, hose, (70, 70, 78), 7, False)
    # pump
    st = stroke(t, PUMPS if not part2 else PUMPS2)
    pts = rr_pts(70, 210, 18) + np.array([PX - 35, FY - 210], np.float32)
    poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (70, 70, 80))
    line(fr, (PX - 22, FY - 190), (PX - 22, FY - 30), (130, 130, 140), 4, False)
    rt = FY - 330 + 110 * st
    line(fr, (PX, FY - 210), (PX, rt), (90, 90, 98), 8)
    line(fr, (PX - 70, rt), (PX + 70, rt), INK, 14)
    # balloon or pop
    popped = (not part2) and t >= POP
    if not popped and n > 0:
        wob = (math.sin(t * 34) * (n - 6) * 2.2 if n > 6 else 0) + 12 * st * (1 if n else 0)
        c, r = balloon(fr, t, n, wob)
    if popped:
        d = t - POP
        if d < 0.25:
            ring(fr, (BX, NOZ - 300), 200 + 900 * d, (230, 57, 64), 1 - d / 0.25, 8)
        rr = np.random.RandomState(2)
        for j in range(16):
            a = rr.rand() * 2 * math.pi; sp = 500 + rr.rand() * 700
            px = BX + math.cos(a) * (150 + sp * d); py = NOZ - 300 + math.sin(a) * (150 + sp * d) + 0.5 * 1800 * d * d
            if py < FY and d < 1.6:
                ang = a + d * 8
                pp = [(px + math.cos(ang) * 22, py + math.sin(ang) * 22), (px - math.cos(ang) * 22, py - math.sin(ang) * 22), (px + 8, py - 10)]
                poly(fr, pp, INK, 0, True, RED)
            elif d < 4:
                poly(fr, [(px - 16, FY - 2), (px + 16, FY - 2), (px, FY - 12)], INK, 0, True, RED)
        if d < 0.5:
            for j in range(12):
                a = j * math.pi / 6
                p0 = (BX + math.cos(a) * (120 + 400 * d), NOZ - 300 + math.sin(a) * (120 + 400 * d))
                p1 = (BX + math.cos(a) * (180 + 500 * d), NOZ - 300 + math.sin(a) * (180 + 500 * d))
                line(fr, p0, p1, INK, 6)
    # figure
    fx = 330
    if popped and t < 13.8:
        d = t - POP
        sit = ss(d / 0.35)
        hip = (fx - 30 * sit, FY - 129 * K + 70 * sit)
        S, head = torso_pts(hip, 0.06 - 0.25 * sit)
        pose(fr, hip, S, head, [(fx + 40 * sit - 20, FY), (fx + 70 * sit, FY - 20 * sit)], [(S[0] - 40 * sit, S[1] + 110), (S[0] + 30, S[1] - 120 * sit)])
        face(fr, head, 1, 'wide')
        emote(fr, head, '!', ss(d / 0.15) * (1 - ss((d - 1.6) / 0.3)), t)
    else:
        bend = 40 * st
        lean = 0.32 + 0.12 * st if (st > 0 or (t > 3.6 and (not part2 and t < POP) or (part2 and t < 16.6))) else 0.06
        hip = (fx, FY - 129 * K + bend * 0.8)
        S, head = torso_pts(hip, lean)
        on = (not part2 and t >= 3.6) or (part2 and t < 16.6)
        if on:
            hands = [(PX - 40, rt), (PX - 10, rt - 4)]
        else:
            hands = [(S[0] + 4, S[1] + 96 * K), (S[0] + 16, S[1] + 94 * K)]
        if part2 and t >= 16.6:
            u = ss((t - 16.6) / 0.4)
            hands[1] = lerp(hands[1], (S[0] + 70, S[1] - 40), u)
        pose(fr, hip, S, head, [(fx - 24, FY), (fx + 30, FY)], hands)
        mood = 'n'
        if not part2:
            mood = 'happy' if n <= 3 else ('n' if n <= 5 else 'worried')
        else:
            mood = 'happy' if t > 16.6 else 'calm'
        face(fr, head, 1, mood)
        if not part2 and n >= 6:
            emote(fr, head, 'sweat', 1.0, t)
        if part2 and t > 16.6:
            emote(fr, head, 'spark', ss((t - 16.6) / 0.3) * (1 - ss((t - 19.0) / 0.4)), t)
            if t > 16.8:
                hx, hy = S[0] + 70, S[1] - 40
                cv2.circle(fr, (int(hx), int(hy - 18)), 14, INK, -1, cv2.LINE_AA)
    # card
    risk = 100 * (n if not popped else 10)
    pct = risk / 1000
    if t > 3.4:
        a = 1 - ss((t - 19.2) / 0.4)
        sub = '%d%% de tu límite diario' % round(pct * 100) if not popped else 'Día terminado'
        stat_card(fr, t - 3.4, 'RIESGO DEL TRADE · LÍMITE $1,000', '$%d' % risk if risk < 1000 else '$1,000', risk_col(pct * 1.25 - 0.1), sub,
                  RED if popped else MUTE, a=a)
    a = ss((t - 4.0) / 0.4) * (1 - ss((t - 6.4) / 0.3))
    pill(fr, 'Uno más, no pasa nada', FBLD, 58, W / 2, 440, a, INK, GREEN)
    a = ss((t - 6.7) / 0.3) * (1 - ss((t - 8.6) / 0.3))
    pill(fr, 'Bueno… otro más', FBLD, 58, W / 2, 440, a, INK, AMBER)
    a = ss((t - 8.9) / 0.3) * (1 - ss((t - 10.9) / 0.2))
    pill(fr, '“Esta sí es la buena”', FBLD, 58, W / 2, 440, a, INK, RED)
    a = ss((t - 11.1) / 0.25) * (1 - ss((t - 13.6) / 0.3))
    pill(fr, 'Un movimiento normal y… pum', FBLD, 54, W / 2, 440, a, RED, None)
    a = ss((t - 14.4) / 0.4) * (1 - ss((t - 19.2) / 0.4))
    pill(fr, 'Tamaño que aguanta un día normal', FBLD, 50, W / 2, 440, a, INK, GREEN)
    if 13.4 < t < 14.4:
        k = ss((t - 13.4) / 0.4) * (1 - ss((t - 13.9) / 0.4))
        tint(fr, (247, 247, 249), k)
    closing2(fr, t, 19.6, 'Elige el tamaño que tu cuenta aguanta,', ['no el que', 'sueñas.'], 24.2)
    hook2(fr, t, 'TAMAÑO · 02', [('Un contrato', INK), ('de más.', RED)], 3.1)
    return finish(fr, t, f, T, [POP])

if __name__ == '__main__':
    cli(v, T, 'p2', 'tamano')
