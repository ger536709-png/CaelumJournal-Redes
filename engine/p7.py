from lib4 import *
T = 24.0
FX = 400
TC = (790, 1060)
BLOBS = [(0, 0, 210), (-150, 60, 120), (150, 50, 130), (-80, -120, 120), (90, -110, 130), (0, 120, 120)]
FP = [(540, 1195), (560, 1240), (530, 1150), (565, 1195), (545, 1255)]
PICKS = [4.2 + 1.0 * i for i in range(5)]
LOSS = 9.8; R2 = 12.2; GROW0 = 12.8; GROW1 = 15.8; PICK2 = 16.2
BASK = (250, 1430)
F2 = (555, 1215)

def tree(fr):
    poly(fr, [(TC[0] - 34, FY), (TC[0] - 24, TC[1] + 120), (TC[0] + 24, TC[1] + 120), (TC[0] + 34, FY)], INK, 6, True, (150, 130, 110))
    for dx, dy, r in BLOBS:
        cv2.circle(fr, (TC[0] + dx, TC[1] + dy), r + 6, INK, -1, cv2.LINE_AA)
    for dx, dy, r in BLOBS:
        cv2.circle(fr, (TC[0] + dx, TC[1] + dy), r, (232, 236, 232), -1, cv2.LINE_AA)

def basket(fr, n_small, n_big):
    x, y = BASK
    for j in range(n_small):
        cv2.circle(fr, (int(x - 30 + 20 * (j % 4)), int(y - 4 - 14 * (j // 4))), 13, GREEN, -1, cv2.LINE_AA)
    for j in range(n_big):
        cv2.circle(fr, (int(x - 28 + 56 * (j % 2)), int(y - 18 - 30 * (j // 2))), 34, GREEN, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(x - 28 + 56 * (j % 2)), int(y - 18 - 30 * (j // 2))), 34, INK, 3, cv2.LINE_AA)
    poly(fr, [(x - 70, y), (x + 70, y), (x + 50, FY), (x - 50, FY)], INK, 6, True, (214, 196, 170))
    line(fr, (x - 62, y + 26), (x + 62, y + 26), INK, 3, False)

def fruit(fr, p, r, a=1.0):
    if r < 2 or a < 0.01: return
    line(fr, (p[0], p[1] - r), (p[0] + 4, p[1] - r - 16), INK, 4)
    cv2.circle(fr, (int(p[0]), int(p[1])), int(r), GREEN, -1, cv2.LINE_AA)
    cv2.circle(fr, (int(p[0]), int(p[1])), int(r), INK, 4, cv2.LINE_AA)
    cv2.circle(fr, (int(p[0] - r * 0.35), int(p[1] - r * 0.35)), max(int(r * 0.22), 2), (190, 235, 210), -1, cv2.LINE_AA)

def arc(p, q, u, h=120):
    x = p[0] + (q[0] - p[0]) * u; y = p[1] + (q[1] - p[1]) * u - h * math.sin(math.pi * u)
    return (x, y)

def floatlab(fr, txt, p, d, col=GREEN, dur=1.0):
    if 0 <= d < dur:
        a = ss(d / 0.15) * (1 - ss((d - dur + 0.3) / 0.3))
        ctext(fr, txt, FBLK, 54, col, p[0] + 110, p[1] - 120 - 60 * d, alpha=a)

def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    tree(fr)
    part2 = t >= R2
    hip = (FX, FY - 129 * K); S, head = torso_pts(hip, 0.06)
    rest = [(S[0] + 2, S[1] + 98 * K), (S[0] + 14, S[1] + 96 * K)]
    hands = rest
    n_small = 0; n_big = 0
    if not part2:
        for i, p in enumerate(PICKS):
            fp = FP[i]
            if t >= p + 0.75: n_small += 1; continue
            if t < p - 0.6: continue
            grow = ss((t - (p - 0.6)) / 0.3)
            reach = ss((t - (p - 0.25)) / 0.25) * (1 - ss((t - p - 0.1) / 0.3))
            hands = [rest[0], lerp(rest[1], fp, reach)]
            if t < p:
                fruit(fr, fp, 14 * grow)
            else:
                fruit(fr, arc(fp, (BASK[0], BASK[1] - 10), ss((t - p) / 0.7), 160), 14)
            floatlab(fr, '+0.3R', fp, t - p)
        basket(fr, n_small, 0)
        mood = 'worried' if t < LOSS else 'wide'
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
        face(fr, head, 1, mood)
        emote(fr, head, 'sweat', ss((t - 3.8) / 0.3) * (1 - ss((t - 9.2) / 0.3)), t)
        emote(fr, head, '!', ss((t - LOSS - 0.1) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
    else:
        grow = ss((t - GROW0) / (GROW1 - GROW0))
        reach = ss((t - (PICK2 - 0.3)) / 0.3) * (1 - ss((t - PICK2 - 0.1) / 0.3))
        hands = [rest[0], lerp(rest[1], F2, reach)]
        if t < PICK2:
            fruit(fr, F2, 14 + 30 * grow)
            if t > GROW0 + 0.3:
                val = 0.3 + 1.7 * grow
                pill(fr, '+%.1fR' % val if val < 1.95 else '+2R', FBLK, 40, F2[0] + 230, F2[1] - 250, ss((t - GROW0 - 0.3) / 0.3), GREEN, None, h=84)
        elif t < PICK2 + 0.8:
            fruit(fr, arc(F2, (BASK[0], BASK[1] - 20), ss((t - PICK2) / 0.75), 160), 44)
        else:
            n_big = 1
        floatlab(fr, '+2R', F2, t - PICK2, dur=1.3)
        basket(fr, 0, n_big)
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
        face(fr, head, 1, 'calm' if t < PICK2 else 'happy')
        emote(fr, head, 'calm', ss((t - 13.0) / 0.3) * (1 - ss((t - 15.8) / 0.3)), t)
        emote(fr, head, 'spark', ss((t - PICK2 - 0.6) / 0.3) * (1 - ss((t - 18.0) / 0.3)), t)
    # stats
    if t > 3.4:
        if not part2:
            n = sum(1 for p in PICKS if t >= p + 0.2)
            if t < LOSS:
                right = ('+%.1fR' % (0.3 * n) if n else '0R', GREEN if n else INK)
            else:
                right = ('-3.5R', RED)
            left = ('+0.3R' if n else '—', GREEN if n else MUTE)
        else:
            left = ('+2R', GREEN) if t >= PICK2 + 0.2 else ('—', MUTE)
            right = ('+5R', GREEN) if t >= PICK2 + 1.0 else ('—', MUTE)
        stat2(fr, t - 3.4, ('POR ACIERTO', left[0], left[1]), ('10 TRADES', right[0], right[1]), a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.0) / 0.3) * (1 - ss((t - 6.6) / 0.3))
    pill(fr, '“Ciérralo antes de que regrese”', FBLD, 50, W / 2, 440, a, INK, RED)
    a = ss((t - 6.8) / 0.3) * (1 - ss((t - 9.4) / 0.3))
    pill(fr, '5 aciertos chiquitos', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 9.6) / 0.25) * (1 - ss((t - 10.9) / 0.25))
    pill(fr, 'y 5 pérdidas de -1R completo', FBLD, 52, W / 2, 440, a, RED, None)
    a = ss((t - 11.0) / 0.25) * (1 - ss((t - 12.0) / 0.3))
    pill(fr, 'Acertó la mitad… y perdió', FBLD, 54, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otra vez. Mismos 5 aciertos.', FBLD, 54, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.6) / 0.3) * (1 - ss((t - 16.6) / 0.3))
    pill(fr, '“Mi objetivo es +2R”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.8) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, 'Mismas pérdidas. +5R.', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'Si tu pérdida es completa,', ['deja que tu', 'ganancia también.'], 23.0)
    hook2(fr, t, 'COSECHA · 07', [('Ganó 5 de 10', INK), ('y aun así', INK), ('perdió.', RED)], 3.1)
    return finish(fr, t, f, T, [LOSS + 0.1])

if __name__ == '__main__':
    cli(v, T, 'p7', 'cosecha')
