from lib4 import *
T = 24.0
CX = 470
V = 520
HITS = [6.3, 8.1, 9.9]
LOSS = HITS[-1]
R2 = 12.2
SIGN = 16.0
CONE = (235, 160, 20)
NIGHT = (28, 32, 52)

def car(fr, t, ang, dy, mood, blink=False):
    c = (CX, FY)
    def P(x, y): return rotp((CX + x, FY + y + dy), c, ang)
    body = [P(-235, -44), P(-235, -120), P(-150, -132), P(-100, -230), P(70, -230), P(140, -140), P(235, -120), P(240, -44)]
    poly(fr, body, INK, 6, True, (250, 250, 252))
    win = [P(-128, -138), P(-86, -214), P(-20, -214), P(-20, -138)]
    poly(fr, win, INK, 4, True, (226, 233, 244))
    win2 = [P(0, -138), P(0, -214), P(60, -214), P(118, -142)]
    poly(fr, win2, INK, 4, True, (226, 233, 244))
    line(fr, P(-200, -84), P(200, -84), (200, 200, 206), 4, False)
    cv2.circle(fr, tuple(int(v) for v in P(222, -100)), 12, (240, 200, 80), -1, cv2.LINE_AA)
    head = P(52, -168)
    head_draw(fr, head, INK, int(26 * K))
    face(fr, head, 1, mood, blink=blink)
    for wx in (-150, 150):
        w = P(wx, -40)
        cv2.circle(fr, (int(w[0]), int(w[1])), 46, INK, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(w[0]), int(w[1])), 20, (200, 200, 206), -1, cv2.LINE_AA)
        a0 = t * V / 46
        for k in range(3):
            a = a0 + k * 2.094
            line(fr, (w[0] + 20 * math.cos(a), w[1] + 20 * math.sin(a)), (w[0] + 36 * math.cos(a), w[1] + 36 * math.sin(a)), (90, 90, 98), 4)
    return head

def cone(fr, x, y=FY, ang=0.0):
    c = (x, y - 45)
    pts = [rotp(p, c, ang) for p in [(x - 34, y), (x + 34, y), (x + 8, y - 96), (x - 8, y - 96)]]
    poly(fr, pts, INK, 5, True, CONE)
    s = [rotp(p, c, ang) for p in [(x - 22, y - 44), (x + 22, y - 44), (x + 15, y - 66), (x - 15, y - 66)]]
    poly(fr, s, INK, 0, True, (255, 255, 255))

def zz(fr, head, t, a):
    if a < 0.01: return
    for j in range(3):
        q = (t * 0.7 + j / 3) % 1
        ctext(fr, 'z', FBLK, int(34 + 22 * q), (235, 235, 245), head[0] + 70 + 50 * q, head[1] - 90 - 110 * q, alpha=a * math.sin(math.pi * q))

def floatlab(fr, txt, p, d, col, dur=1.1, size=58):
    if 0 <= d < dur:
        a = ss(d / 0.15) * (1 - ss((d - dur + 0.3) / 0.3))
        ctext(fr, txt, FBLK, size, col, p[0], p[1] - 60 * d, alpha=a)

def v(t, f):
    part2 = t >= R2
    fr = base(t, f, lambda x: FY, t * V * 0.9)
    if not part2:
        tint(fr, NIGHT, 0.42 * ss(t / 0.6))
        sky0 = tuple(int(c) for c in fr[620, 990])
        cv2.circle(fr, (860, 720), 56, (238, 236, 214), -1, cv2.LINE_AA)
        sky = sky0
        for sx, sy in ((180, 680), (330, 800), (640, 650), (980, 860), (90, 980)):
            cv2.circle(fr, (sx, sy), 4, (230, 230, 240), -1, cv2.LINE_AA)
        drowsy = ss((t - 3.6) / 2)
        ang = 0.035 * drowsy * math.sin(t * 2.1) + 0.02 * drowsy * math.sin(t * 5.3)
        dy = 6 * math.sin(t * 7)
        hits_d = [t - h for h in HITS]
        for h in HITS:
            d = t - h
            if d < 0:
                x = CX + 270 + V * (-d)
                if x < W + 80: cone(fr, x)
            elif d < 1.2:
                cone(fr, CX + 270 + 380 * d, FY - 420 * d + 380 * d * d, d * 7)
        blink = (t % 1.6) > 1.1
        wake = max([ss(d / 0.1) * (1 - ss((d - 0.6) / 0.3)) for d in hits_d if d >= 0] + [0])
        mood = 'wide' if wake > 0.5 else ('tired' if blink else 'n')
        head = car(fr, t, ang, dy, mood)
        zz(fr, head, t, ss((t - 3.6) / 0.4) * (1 - wake) * (1 - ss((t - LOSS) / 0.2)))
        for h in HITS:
            floatlab(fr, '-1R', (CX + 300, FY - 330), t - h, RED)
        emote(fr, head, '!', ss((t - LOSS) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
        n = sum(1 for h in HITS if t >= h)
        stats = (('TRADES', str(n), INK if n else MUTE), ('RESULTADO', '-%dR' % n if n else '0R', RED if n else MUTE))
    else:
        dy = 3 * math.sin(t * 7)
        d = t - SIGN
        sx = CX + 300 + V * (-d)
        if -2.5 < d < 2.0 and sx > -200:
            line(fr, (sx, FY), (sx, FY - 260), INK, 8)
            card(fr, sx - 135, FY - 380, 270, 120, 40)
            cv2.circle(fr, (int(sx - 92), int(FY - 320)), 12, GREEN, -1, cv2.LINE_AA)
            ctext(fr, 'SETUP', FBLK, 44, INK, sx + 20, FY - 346)
        mood = 'happy' if t > SIGN else 'n'
        head = car(fr, t, 0.0, dy, mood)
        emote(fr, head, 'calm', ss((t - 12.9) / 0.3) * (1 - ss((t - 15.6) / 0.3)), t)
        emote(fr, head, 'spark', ss((t - SIGN - 0.1) / 0.3) * (1 - ss((t - 18.2) / 0.3)), t)
        floatlab(fr, '+2R', (CX - 60, FY - 400), t - SIGN, GREEN, 1.4, 64)
        done = t >= SIGN
        stats = (('TRADES', '1' if done else '0', INK if done else MUTE), ('RESULTADO', '+2R' if done else '0R', GREEN if done else MUTE))
    if t > 3.4:
        stat2(fr, t - 3.4, stats[0], stats[1], a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.0) / 0.3) * (1 - ss((t - 5.9) / 0.3))
    pill(fr, '“Dormí 4 horas, pero hoy sí”', FBLD, 52, W / 2, 440, a, INK, RED)
    a = ss((t - 6.1) / 0.3) * (1 - ss((t - 7.9) / 0.3))
    pill(fr, 'Entra tarde. Sin checklist.', FBLD, 54, W / 2, 440, a, INK, RED)
    a = ss((t - 8.1) / 0.3) * (1 - ss((t - 9.7) / 0.3))
    pill(fr, 'Mueve el stop. Otra más.', FBLD, 54, W / 2, 440, a, INK, RED)
    a = ss((t - 9.9) / 0.25) * (1 - ss((t - 10.9) / 0.25))
    pill(fr, '3 trades fuera del plan', FBLD, 54, W / 2, 440, a, RED, None)
    a = ss((t - 11.0) / 0.25) * (1 - ss((t - 12.0) / 0.3))
    pill(fr, 'Día cerrado en -3R', FBLD, 56, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otro día. Durmió 8 horas.', FBLD, 54, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.6) / 0.3) * (1 - ss((t - 16.6) / 0.3))
    pill(fr, '“Solo mi setup”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.8) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, '1 trade. +2R.', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'Si no manejarías así,', ['no operes', 'así.'], 23.0)
    hook2(fr, t, 'SUEÑO · 11', [('Operar cansado', INK), ('es manejar', INK), ('dormido.', RED)], 3.1)
    return finish(fr, t, f, T, HITS)

if __name__ == '__main__':
    cli(v, T, 'p11', 'sueno')
