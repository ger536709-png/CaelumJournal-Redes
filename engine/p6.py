from lib4 import *
T = 24.0
DW, DH = 70, 230
DX = [150, 560, 680, 800, 920]
LABS = ['PÉRDIDA', 'VENGANZA', 'DOBLE', 'SIN STOP', 'CUENTA']
FALL1 = 4.0; PUSH = 7.0
CH = [PUSH + 0.2 + 0.42 * i for i in range(4)]
R2 = 12.2; FALL2 = 12.9
FX = 370
def ang_of(i, t, part2):
    if i == 0:
        t0 = FALL1 if not part2 else FALL2
        u = min(max((t - t0) / 0.55, 0), 1)
        return -1.5 * u * u
    if part2: return 0.0
    t0 = CH[i - 1]
    u = min(max((t - t0) / 0.45, 0), 1)
    fin = 1.5708 if i == 4 else 1.05
    return fin * u * u
def domino(fr, i, a):
    x = DX[i]
    piv = (x + DW / 2, FY) if a >= 0 else (x - DW / 2, FY)
    pts = [(x - DW / 2, FY - DH), (x + DW / 2, FY - DH), (x + DW / 2, FY), (x - DW / 2, FY)]
    pts = [rotp(p, piv, a) for p in pts]
    col = (252, 252, 254) if i else (252, 232, 234)
    poly(fr, pts, INK, 6, True, col)
    m1 = rotp((x - DW / 2 + 8, FY - DH / 2), piv, a); m2 = rotp((x + DW / 2 - 8, FY - DH / 2), piv, a)
    line(fr, m1, m2, INK, 4, False)
    for (px, py) in ((x, FY - DH * 0.75), (x, FY - DH * 0.25)):
        c = rotp((px, py), piv, a)
        cv2.circle(fr, (int(c[0]), int(c[1])), 9, RED if i == 0 else INK, -1, cv2.LINE_AA)
def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= R2
    for i in range(5):
        ctext(fr, LABS[i], FMONO, 19, RED if (i == 0 or (not part2 and t >= CH[max(i - 1, 0)] + 0.3 and i > 0)) else MUTE, DX[i], FY + 22, sp=2)
    # figure
    push = 0.0
    if not part2:
        mood = 'n' if t < FALL1 + 0.5 else ('angry' if t < CH[3] + 0.4 else 'wide')
        shake = 8 * math.sin(t * 30) if FALL1 + 0.8 < t < PUSH - 0.4 else 0
        push = ss((t - (PUSH - 0.35)) / 0.3) * (1 - ss((t - PUSH - 0.4) / 0.5))
        hip = (FX + 50 * push, FY - 129 * K); S, head = torso_pts(hip, 0.06 + 0.4 * push)
        fists = FALL1 + 0.8 < t < PUSH - 0.3
        if fists:
            hands = [(S[0] - 10 + shake, S[1] - 40), (S[0] + 40 - shake, S[1] - 50)]
        else:
            hands = [(S[0] + 4, S[1] + 96 * K), (S[0] + 14, S[1] + 94 * K)]
        if push > 0.01:
            hands = [lerp(hands[0], (DX[1] - 40, FY - 190), push), lerp(hands[1], (DX[1] - 40, FY - 170), push)]
        if t >= CH[3] + 0.4:
            hands = [(S[0] - 40, S[1] - 110), (S[0] + 40, S[1] - 120)]
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24 + 30 * push, FY)], hands)
        face(fr, head, 1, mood)
        emote(fr, head, 'steam', ss((t - FALL1 - 0.6) / 0.3) * (1 - ss((t - PUSH) / 0.3)), t)
        if t > CH[3] + 0.3:
            emote(fr, head, '!', ss((t - CH[3] - 0.3) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
    else:
        sit = ss((t - 14.6) / 0.6)
        hip = (FX - 20 * sit, FY - 129 * K + 70 * sit); S, head = torso_pts(hip, 0.06 - 0.12 * sit)
        breath = ss((t - 13.4) / 0.4) * (1 - ss((t - 14.6) / 0.3))
        hands = [(S[0] + 4, S[1] + 96 * K), (S[0] + 14, S[1] + 94 * K)]
        hands = [lerp(hands[0], (S[0] + 30, S[1] + 30), breath), lerp(hands[1], (S[0] + 44, S[1] + 40), breath)]
        if sit > 0.01:
            hands = [lerp(hands[0], (S[0] + 70, S[1] + 120), sit), lerp(hands[1], (S[0] + 90, S[1] + 116), sit)]
        feet = [(FX - 20 + 80 * sit, FY), (FX + 24 + 90 * sit, FY - 10 * sit)]
        pose(fr, hip, S, head, feet, hands)
        face(fr, head, 1, 'calm' if t < 16.5 else 'happy')
        emote(fr, head, 'calm', ss((t - 13.3) / 0.3) * (1 - ss((t - 16.2) / 0.3)), t)
    for i in range(5):
        domino(fr, i, ang_of(i, t, part2))
    # stats
    if not part2:
        n = sum(1 for c in CH if t >= c + 0.35)
        val = ['-1R', '-2R', '-4R', '-8R', 'Límite roto'][n] if t >= FALL1 + 0.5 else '0R'
        sub = 'Un trade normal' if n == 0 else 'Ya no es un trade, es una cadena'
        col = INK if t < FALL1 + 0.5 else (RED if n else AMBER)
    else:
        val = '-1R' if t >= FALL2 + 0.5 else '0R'; sub = 'Semana a salvo' if t > 15.0 else 'Un trade normal'
        col = AMBER if t >= FALL2 + 0.5 else INK
    if t > 3.4:
        stat_card(fr, t - 3.4, 'PÉRDIDA DE LA SEMANA', val, col, sub, GREEN if (part2 and t > 15.0) else MUTE, a=1 - ss((t - 18.0) / 0.4))
    a = ss((t - FALL1 - 0.5) / 0.3) * (1 - ss((t - 6.8) / 0.3))
    pill(fr, '“Me la tiene que devolver”', FBLD, 56, W / 2, 440, a, INK, RED)
    a = ss((t - 9.0) / 0.3) * (1 - ss((t - 10.3) / 0.25))
    pill(fr, 'No te tumbó la pérdida…', FBLD, 56, W / 2, 440, a, INK, None)
    a = ss((t - 10.4) / 0.25) * (1 - ss((t - 11.8) / 0.3))
    pill(fr, 'Te tumbó la venganza', FBLD, 58, W / 2, 440, a, RED, None)
    if 11.6 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.6) / 0.35) * (1 - ss((t - 12.2) / 0.4)))
    a = ss((t - 12.4) / 0.3) * (1 - ss((t - 14.2) / 0.3))
    pill(fr, 'Otra vez. Mismo -1R.', FBLD, 58, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.4) / 0.3) * (1 - ss((t - 18.0) / 0.4))
    pill(fr, 'Aceptas, respiras y cierras', FBLD, 56, W / 2, 440, a, INK, GREEN)
    if part2 and 15.0 < t < 18.0:
        tick(fr, DX[2], FY - 320, GREEN, ss((t - 15.0) / 0.2) * (1 - ss((t - 17.6) / 0.3)), 1.1)
    closing2(fr, t, 18.4, 'Una pérdida es un trade.', ['La venganza', 'es tu cuenta.'], 23.0)
    hook2(fr, t, 'VENGANZA · 06', [('Una pérdida', INK), ('no tumba', INK), ('tu cuenta.', RED)], 3.1)
    return finish(fr, t, f, T, [c + 0.4 for c in CH])

if __name__ == '__main__':
    cli(v, T, 'p6', 'venganza')
