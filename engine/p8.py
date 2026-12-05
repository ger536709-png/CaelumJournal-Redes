from lib4 import *
T = 24.0
FX = 380
TRIP = 8.6; R2 = 12.2
JUMPS = [13.6, 15.0, 16.4]
SOC = 4.2; UP = 6.4

def vel(t):
    if t < R2:
        if t >= TRIP: return 0.0
        return 520 + 300 * ss((t - UP) / 0.4)
    return 520.0

NF = int(T * FPS) + 2
SPOS = np.zeros(NF); PH = np.zeros(NF)
for i in range(1, NF):
    tt = i / FPS; vv = vel(tt)
    SPOS[i] = SPOS[i - 1] + vv / FPS
    PH[i] = PH[i - 1] + 2 * math.pi * (1.55 * vv / 520) / FPS
def S_(t): return SPOS[min(int(round(t * FPS)), NF - 1)]
def P_(t): return PH[min(int(round(t * FPS)), NF - 1)]

def hurdle(fr, x, tilt=0.0):
    piv = (x + 15, FY)
    pts = [(x, FY), (x, FY - 150), (x + 30, FY - 165), (x + 30, FY)]
    for (a, b) in ((pts[0], pts[1]), (pts[3], pts[2])):
        line(fr, rotp(a, piv, tilt), rotp(b, piv, tilt), INK, 7)
    bar = [(x - 6, FY - 178), (x + 36, FY - 192), (x + 36, FY - 160), (x - 6, FY - 146)]
    poly(fr, [rotp(p, piv, tilt) for p in bar], INK, 5, True, (252, 252, 254))
    for k in (0.33, 0.66):
        a = lerp(bar[0], bar[1], k); b = lerp(bar[3], bar[2], k)
        line(fr, rotp(a, piv, tilt), rotp(b, piv, tilt), INK, 5, False)

def lanes(fr, s):
    for y in (FY + 70, FY + 170):
        for k in range(-1, 8):
            x0 = k * 180 - (s % 180)
            line(fr, (x0, y), (x0 + 100, y), (245, 245, 248), 6, False)

def social(fr, t, a):
    if a <= 0.01: return
    x, y, w, h = 230, 640, 620, 250
    card(fr, x, y, w, h, 48, alpha=a, scale=0.92 + 0.08 * min(spring(max(t, 0), 0.5), 1.05))
    ctext(fr, 'OTRO TRADER · REDES', FMONO, 24, MUTE, x + w / 2, y + 34, alpha=a, sp=6)
    ctext(fr, '+$3,000 hoy', FBLK, 92, GREEN, x + w / 2, y + 80, alpha=a)

def v(t, f):
    s = S_(t)
    fr = base(t, f, lambda x: FY, s)
    lanes(fr, s)
    part2 = t >= R2
    if not part2:
        hx = FX + 40 + (S_(TRIP) - s)
        fall = ss((t - TRIP) / 0.55)
        hurdle(fr, hx, 0.5 * fall)
        if t < TRIP:
            head = runner(fr, P_(t), FX, FY, speed=1.0 + 0.25 * ss((t - UP) / 0.4))
            look = SOC + 0.4 < t
            face(fr, head, 1, 'wide' if look else 'n', front=look)
            if UP < t:
                emote(fr, head, 'sweat', ss((t - UP) / 0.3), t)
        else:
            hands = [(FX + 120, FY - 300), (FX + 160, FY - 290)]
            head, _ = stander(fr, FX, FY, 0.2, hands=hands, rot=1.40 * fall, pivot=(FX + 24, FY))
            face(fr, head, 1, 'wide')
            emote(fr, head, '!', ss((t - TRIP - 0.6) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
    else:
        gy = FY; jumping = False
        for j in JUMPS:
            hx = FX + (S_(j) - s)
            if -100 < hx < W + 100: hurdle(fr, hx - 15)
            u = (t - (j - 0.32)) / 0.64
            if 0 <= u <= 1: gy = FY - 190 * math.sin(math.pi * u); jumping = True
        head = runner(fr, P_(t), FX, gy, speed=1.0)
        face(fr, head, 1, 'happy' if t > JUMPS[-1] + 0.4 else 'n')
        emote(fr, head, 'spark', ss((t - JUMPS[-1] - 0.5) / 0.3) * (1 - ss((t - 18.2) / 0.3)), t)
    social(fr, t - SOC, ss((t - SOC) / 0.3) * (1 - ss((t - 8.4) / 0.3)))
    # stat
    if t > 3.4:
        if not part2:
            if t < UP: val, col, sub, sc = '$250', INK, 'Lo que dice su plan', MUTE
            elif t < TRIP + 0.5: val, col, sub, sc = '$750', RED, '“Para alcanzarlo”', RED
            else: val, col, sub, sc = 'Límite roto', RED, '2 × -$750 = -$1,500 (límite $1,000)', RED
        else:
            n = sum(1 for j in JUMPS if t >= j + 0.3)
            val, col = '$250', INK
            sub, sc = ('Su carril, su plan', MUTE) if n == 0 else ('%d de %d trades con el mismo riesgo' % (n, 3), GREEN)
        stat_card(fr, t - 3.4, 'RIESGO POR TRADE', val, col, sub, sc, a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.8) / 0.3) * (1 - ss((t - 6.3) / 0.3))
    pill(fr, '“Yo también debería…”', FBLD, 54, W / 2, 440, a, INK, RED)
    a = ss((t - 6.5) / 0.3) * (1 - ss((t - 8.4) / 0.3))
    pill(fr, 'Triplicó su riesgo', FBLD, 56, W / 2, 440, a, RED, None)
    a = ss((t - 9.4) / 0.3) * (1 - ss((t - 11.8) / 0.3))
    pill(fr, 'Corrió la carrera de otro', FBLD, 56, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otra vez. Ojos al frente.', FBLD, 56, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.6) / 0.3) * (1 - ss((t - 16.6) / 0.3))
    pill(fr, '“Mi carrera, mi riesgo”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.8) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, 'Tu rival: tu yo de ayer', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'Tu cuenta no compite con nadie.', ['Corre en', 'tu carril.'], 23.0)
    hook2(fr, t, 'CARRIL · 08', [('Vio a otro', INK), ('ganar $3,000…', INK), ('y cayó él.', RED)], 3.1)
    return finish(fr, t, f, T, [TRIP + 0.55])

if __name__ == '__main__':
    cli(v, T, 'p8', 'carril')
