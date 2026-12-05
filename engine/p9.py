from lib4 import *
T = 24.0
FX = 470; WY = FY
ATT = [4.0 + 1.6 * i for i in range(4)]
R2 = 12.2; WAVE = 14.0; STAND = 15.0; WIN = 16.0

def amp(t):
    if t < R2: return 0.0
    return 260 * ss((t - WAVE) / 1.0) * (1 - ss((t - 18.8) / 0.6))

def surf(x, t):
    y = WY + 5 * math.sin(x * 0.018 - t * 2.2)
    return y - amp(t) * math.exp(-((x - (FX - 120)) / 260) ** 2)

def water(fr, t):
    xs = np.arange(-20, W + 30, 16)
    top = [(float(x), surf(x, t)) for x in xs]
    poly(fr, top + [(W + 30, H + 10), (-20, H + 10)], (0, 0, 0), 0, True, (196, 210, 228))
    for j in range(6):
        y = WY + 60 + j * 60; x0 = ((j * 131 + t * 50) % 360) - 60
        for k in range(4):
            cv2.line(fr, (int(x0 + k * 360), int(y)), (int(x0 + k * 360 + 90), int(y)), (226, 234, 244), 4, cv2.LINE_AA)
    poly(fr, top, (110, 125, 150), 6, False)
    A = amp(t)
    if A > 60:
        cx = FX - 120
        for k in range(7):
            x = cx - 60 + 22 * k; y = surf(x, t) - 6
            cv2.circle(fr, (int(x), int(y)), int(10 + 4 * math.sin(t * 9 + k)), (250, 252, 255), -1, cv2.LINE_AA)

def board(fr, t, dy=0.0):
    y0 = surf(FX, t)
    sl = (surf(FX + 10, t) - surf(FX - 10, t)) / 20
    ang = math.atan(sl)
    pts = []
    for a in np.linspace(0, 2 * math.pi, 30):
        pts.append((FX + 150 * math.cos(a), y0 - 10 + dy + 16 * math.sin(a)))
    pts = [rotp(p, (FX, y0), ang) for p in pts]
    poly(fr, pts, INK, 5, True, (252, 252, 254))
    return y0 - 26 + dy, ang

def splash(fr, x, y, d):
    if not (0 <= d < 0.6): return
    k = d / 0.6
    for j in range(8):
        an = -math.pi * (0.1 + 0.8 * j / 7)
        r = 40 + 120 * k
        cv2.circle(fr, (int(x + r * math.cos(an)), int(y + r * math.sin(an) * 0.9)), int(12 * (1 - k)) + 2, (150, 185, 230), -1, cv2.LINE_AA)

def floatlab(fr, txt, p, d, col, dur=1.1):
    if 0 <= d < dur:
        a = ss(d / 0.15) * (1 - ss((d - dur + 0.3) / 0.3))
        ctext(fr, txt, FBLK, 58, col, p[0], p[1] - 60 * d, alpha=a)

def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= R2
    gy, ang = surf(FX, t) - 26, 0.0
    splash_at = None
    if not part2:
        cur = None
        for i, a0 in enumerate(ATT):
            if t >= a0: cur = i
        if cur is None:
            head, _ = stander(fr, FX, gy, 0.3, dy=70, hands=[(FX + 80, gy - 40), (FX + 100, gy - 30)])
            face(fr, head, 1, 'n')
        else:
            d = t - ATT[cur]
            rise = ss(d / 0.35)
            wob = 0.12 * math.sin(d * 14) * ss((d - 0.35) / 0.2)
            fall = ss((d - 0.85) / 0.35)
            rot = wob * (1 - fall) - 1.5 * fall
            sink = 160 * ss((d - 1.05) / 0.3)
            hands = [(FX - 90, gy - 230), (FX + 110, gy - 230)]
            head, _ = stander(fr, FX - 10, gy + sink, 0.06, dy=70 * (1 - rise), hands=hands, rot=rot, pivot=(FX, gy + sink))
            face(fr, head, 1, 'angry' if cur >= 2 else 'worried')
            if d > 1.0 and sink < 60:
                emote(fr, head, 'sweat', 1.0, t)
            splash_at = (FX - 150, WY, d - 1.0)
        water(fr, t)
        board(fr, t)
        if splash_at: splash(fr, *splash_at)
        for i, a0 in enumerate(ATT):
            floatlab(fr, '-0.5R', (FX - 170, 1150), t - a0 - 1.0, RED)
    else:
        water_first = True
        by, ang = surf(FX, t) - 26, math.atan((surf(FX + 10, t) - surf(FX - 10, t)) / 20)
        stand = ss((t - STAND) / 0.4)
        hands = [lerp((FX + 80, by - 40), (FX - 110, by - 250), stand), lerp((FX + 100, by - 30), (FX + 120, by - 250), stand)]
        head, _ = stander(fr, FX, by, 0.3 - 0.24 * stand, dy=70 * (1 - stand), hands=hands, rot=0.35 * ang * stand, pivot=(FX, by))
        face(fr, head, 1, 'calm' if t < WAVE + 0.4 else ('n' if t < WIN else 'happy'))
        emote(fr, head, 'calm', ss((t - 12.8) / 0.3) * (1 - ss((t - 14.2) / 0.3)), t)
        emote(fr, head, 'spark', ss((t - WIN - 0.3) / 0.3) * (1 - ss((t - 18.2) / 0.3)), t)
        water(fr, t)
        board(fr, t)
        floatlab(fr, '+2R', (FX + 340, 1080), t - WIN, GREEN, 1.6)
    # stats
    if t > 3.4:
        if not part2:
            n = sum(1 for a0 in ATT if t >= a0 + 1.0)
            left = ('Fuera de plan', AMBER)
            right = ('%.1fR' % (-0.5 * n) if n else '0R', RED if n else INK)
            if n == 4: right = ('-2R', RED)
        else:
            left = ('Tu sesión', BLUE) if t > 13.2 else ('—', MUTE)
            right = ('+2R', GREEN) if t >= WIN else ('0R', INK)
        stat2(fr, t - 3.4, ('HORARIO', left[0], left[1]), ('RESULTADO', right[0], right[1]), a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.0) / 0.3) * (1 - ss((t - 6.8) / 0.3))
    pill(fr, '“Algo se tiene que mover”', FBLD, 54, W / 2, 440, a, INK, RED)
    a = ss((t - 7.0) / 0.3) * (1 - ss((t - 9.8) / 0.3))
    pill(fr, 'Sin volumen. Sin ola.', FBLD, 56, W / 2, 440, a, INK, AMBER)
    a = ss((t - 10.0) / 0.3) * (1 - ss((t - 11.9) / 0.3))
    pill(fr, '4 trades, -2R, cero olas', FBLD, 56, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otra vez. Espera su sesión.', FBLD, 54, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.6) / 0.3) * (1 - ss((t - 16.4) / 0.3))
    pill(fr, '“Esta sí es mi ola”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.6) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, '1 trade, +2R', FBLD, 58, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'Fuera de tu horario solo hay agua plana.', ['Espera', 'tu ola.'], 23.0)
    hook2(fr, t, 'OLAS · 09', [('4 trades', INK), ('y ni una', INK), ('sola ola.', RED)], 3.1)
    return finish(fr, t, f, T, [ATT[i] + 1.0 for i in range(4)])

if __name__ == '__main__':
    cli(v, T, 'p9', 'olas')
