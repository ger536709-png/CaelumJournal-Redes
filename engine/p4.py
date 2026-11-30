from lib4 import *
T = 25.8
DOCK = 600; WY = FY + 46
CASTS = [3.8 + 1.0 * i for i in range(8)]
LAND = [780, 930, 840, 990, 720, 880, 1010, 800]
RES1 = [-0.3, -1, 0.4, -1, -0.2, -1, -0.3, -1]
C2 = 12.8; L2 = 880; BITE = 17.2
FX = 380
def water(fr, t):
    fr[FY - 4:FY + 60, DOCK:] = BG2[FY - 4:FY + 60, DOCK:]
    yy = np.arange(WY, H)[:, None]
    g = ((yy - WY) / (H - WY))
    col = np.array([206, 216, 230], np.float32) * (1 - g) + np.array([170, 184, 206], np.float32) * g
    fr[WY:, DOCK:] = np.broadcast_to(col[:, None, :], (H - WY, W - DOCK, 3)).astype(np.uint8)
    for j in range(7):
        y = WY + 40 + j * 70; x0 = DOCK + ((j * 97 + t * 40) % 300)
        cv2.line(fr, (int(x0), int(y)), (int(x0 + 90), int(y)), (232, 238, 246), 4, cv2.LINE_AA)
    cv2.line(fr, (DOCK, WY), (W, WY), (120, 130, 150), 4, cv2.LINE_AA)
    poly(fr, [(-40, FY), (DOCK, FY), (DOCK, FY + 30), (-40, FY + 30)], INK, 0, True, (150, 130, 110))
    line(fr, (-40, FY), (DOCK, FY), INK, 6, False)
    for px in (70, 270):
        line(fr, (px, FY + 30), (px, H), (120, 100, 84), 16, False)
def fish(fr, x, y, d=1, under=True, ang=0.0):
    col = (120, 132, 156) if under else INK
    pts = []
    for a in np.linspace(0, 2 * math.pi, 24):
        pts.append((x + 46 * math.cos(a), y + 20 * math.sin(a)))
    tail = [(x - d * 40, y), (x - d * 80, y - 24), (x - d * 80, y + 24)]
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda p: (x + (p[0] - x) * ca - (p[1] - y) * sa, y + (p[0] - x) * sa + (p[1] - y) * ca)
    poly(fr, [R(p) for p in pts], col, 0, True, col)
    poly(fr, [R(p) for p in tail], col, 0, True, col)
    if not under:
        e = R((x + d * 24, y - 5)); cv2.circle(fr, (int(e[0]), int(e[1])), 5, WHITE, -1, cv2.LINE_AA)
def cast_state(t):
    """returns (rod angle, float pos or None, splash time)"""
    rest = -0.9
    plist = CASTS if t < 12.2 else [C2]
    lands = LAND if t < 12.2 else [L2]
    cur = None
    for i, c in enumerate(plist):
        if t >= c: cur = i
    if cur is None:
        return rest, None, None, -1
    c = plist[cur]; d = t - c; lx = lands[cur]
    if d < 0.22: ang = rest - 0.9 * ss(d / 0.22)
    elif d < 0.4: ang = rest - 0.9 + 1.5 * ss((d - 0.22) / 0.18)
    else: ang = rest + 0.6 - 0.6 * ss((d - 0.4) / 0.3)
    return ang, lx, c + 0.7, cur
def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    water(fr, t)
    part2 = t >= 12.2
    ang, lx, splash_t, cur = cast_state(t)
    hip = (FX, FY - 129 * K); S, head = torso_pts(hip, 0.08)
    hand = (S[0] + 60, S[1] + 60)
    pull = 0.0
    if part2 and t >= BITE:
        pull = ss((t - BITE) / 0.3)
        ang = -0.9 - 0.7 * pull
    tip = (hand[0] + 330 * math.cos(ang + 0.0), hand[1] + 330 * math.sin(ang))
    # fish underwater
    if not part2:
        fxp = 1000 - 140 * ss((t - 5.0) / 2.0)
        if t > 8.9:
            fxp += 700 * ss((t - 8.9) / 0.8)
        fish(fr, fxp, WY + 150, -1)
    else:
        if t < BITE:
            fxp = 1150 - 270 * ss((t - 14.2) / 2.8)
            fish(fr, fxp, WY + 150 - 110 * ss((t - 16.4) / 0.8), -1)
    # float + line
    fl = None
    if lx is not None:
        d = t - (splash_t - 0.3)
        if d < 0:
            u = (t - (splash_t - 0.6)) / 0.3
            u = min(max(u, 0), 1)
            fl = lerp(tip, (lx, WY), u); fl = (fl[0], fl[1] - 160 * 4 * u * (1 - u))
        else:
            if not part2:
                rel = ss((t - splash_t - 0.15) / 0.25)
                fl = lerp((lx, WY + 3 * math.sin(t * 6)), (DOCK + 20, WY), rel)
            else:
                dip = 34 * ss((t - (BITE - 0.25)) / 0.12) if t < BITE else 0
                fl = (lx, WY + 4 * math.sin(t * 3) + dip)
                if t >= BITE:
                    u = ss((t - BITE) / 1.0)
                    fpos = lerp((lx, WY + 30), (DOCK - 120, FY - 300), u)
                    fpos = (fpos[0], fpos[1] - 260 * 4 * u * (1 - u))
                    if t >= BITE + 1.0:
                        fpos = (DOCK - 130 + 6 * math.sin(t * 9), FY - 300 + 10 * math.sin(t * 7))
                    fl = fpos
        if fl is not None:
            line(fr, tip, fl, (90, 90, 98), 2, False)
            if part2 and t >= BITE:
                fish(fr, fl[0], fl[1] + 40, -1, False, 1.2 + 0.3 * math.sin(t * 12))
            else:
                cv2.circle(fr, (int(fl[0]), int(fl[1])), 13, RED, -1, cv2.LINE_AA)
                cv2.circle(fr, (int(fl[0]), int(fl[1]) - 6), 8, WHITE, -1, cv2.LINE_AA)
        dsp = t - splash_t
        if 0 <= dsp < 0.6:
            ring(fr, (lx, WY), 30 + 160 * dsp, (255, 255, 255), 1 - dsp / 0.6, 5)
    # figure + rod
    line(fr, hand, tip, (70, 60, 52), 7)
    hands = [(hand[0] - 30, hand[1] + 14), hand]
    pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
    if not part2:
        mood = 'n' if t < 7 else ('angry' if t < 12 else 'n')
        if cur >= 0 and splash_t + 0.3 < t < splash_t + 0.6 and t > 6: mood = 'worried'
    else:
        mood = 'calm' if t < BITE else 'happy'
    face(fr, head, 1, mood)
    if not part2 and t > 8.0:
        emote(fr, head, 'steam', ss((t - 8.0) / 0.4) * (1 - ss((t - 11.8) / 0.3)), t)
    if part2 and 13.4 < t < BITE - 0.2:
        emote(fr, head, 'calm', ss((t - 13.4) / 0.3) * (1 - ss((t - BITE + 0.5) / 0.2)), t)
    if part2 and BITE - 0.2 <= t < BITE + 0.8:
        emote(fr, head, '!', ss((t - BITE + 0.2) / 0.12) * (1 - ss((t - BITE - 0.5) / 0.2)), t)
    if part2 and t > BITE + 1.0:
        emote(fr, head, 'spark', ss((t - BITE - 1.0) / 0.3) * (1 - ss((t - 19.6) / 0.3)), t)
    # stats
    if not part2:
        n = sum(1 for c in CASTS if t >= c + 0.7)
        res = sum(RES1[:n])
    else:
        n = 1 if t >= BITE + 0.6 else 0
        res = 3.0 if t >= BITE + 0.6 else 0
    rc = GREEN if res > 0 else (RED if res < 0 else INK)
    if t > 3.4:
        a = 1 - ss((t - 19.4) / 0.4)
        stat2(fr, t - 3.4, ('TRADES HOY', str(n), INK if n < 4 or part2 else RED), ('RESULTADO', ('%+.1fR' % res) if res else '0R', rc), a=a)
    a = ss((t - 4.0) / 0.4) * (1 - ss((t - 6.6) / 0.3))
    pill(fr, '¿No pica? Lanzo otra.', FBLD, 58, W / 2, 440, a, INK, AMBER)
    a = ss((t - 6.9) / 0.3) * (1 - ss((t - 9.4) / 0.3))
    pill(fr, 'Cada lance espanta al pez', FBLD, 56, W / 2, 440, a, INK, RED)
    a = ss((t - 9.6) / 0.3) * (1 - ss((t - 11.9) / 0.3))
    pill(fr, '8 trades. Cansado y en negativo.', FBLD, 50, W / 2, 440, a, RED, None)
    a = ss((t - 13.0) / 0.4) * (1 - ss((t - BITE - 0.2) / 0.3))
    pill(fr, 'Un lance. Y esperas.', FBLD, 58, W / 2, 440, a, INK, BLUE)
    a = ss((t - BITE + 0.1) / 0.3) * (1 - ss((t - 19.4) / 0.4))
    pill(fr, 'Un buen trade vale por ocho', FBLD, 54, W / 2, 440, a, INK, GREEN)
    if 11.8 < t < 12.6:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.2) / 0.35)))
    closing2(fr, t, 19.8, 'No ganas por operar más.', ['Ganas por esperar', 'el bueno.'], 24.8)
    hook2(fr, t, 'SOBREOPERAR · 04', [('Más lances,', INK), ('menos peces.', RED)], 3.1)
    return finish(fr, t, f, T, [])

if __name__ == '__main__':
    cli(v, T, 'p4', 'sobreoperar')
