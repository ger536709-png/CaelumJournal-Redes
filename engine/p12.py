from lib4 import *
T = 24.0
FX = 470
MX0, MX1, MTOP = 640, 910, FY - 470
PULLS = [4.3, 5.3, 7.3, 8.4, 9.5]
RES = [1, 1, -1, -1, -1]
REV = 0.7
LOSS = PULLS[-1] + REV
R2 = 12.2
PULLS2 = [12.9, 14.0]
CLOSE = PULLS2[-1] + REV + 0.4
WALK = 15.4
SPIN = ['+1R', '-1R', '+2R', '-1R', '+1R', '-2R']

def lever_u(t, pulls):
    for p in pulls:
        d = (t - p) / 0.8
        if 0 <= d < 1:
            return ss(d / 0.4) * (1 - ss((d - 0.45) / 0.4))
    return 0.0

def machine(fr, t, pulls, res, closed):
    card(fr, MX0, MTOP, MX1 - MX0, FY - MTOP + 30, 40, shadow=0.12)
    poly(fr, [(MX0 + 10, MTOP), (MX1 - 10, MTOP), (MX1, MTOP + 20), (MX1, FY), (MX0, FY), (MX0, MTOP + 20)], INK, 6, True)
    ctext(fr, 'SESIÓN', FMONO, 28, MUTE, (MX0 + MX1) / 2, MTOP + 30, sp=6)
    sx, sy, sw, sh = MX0 + 30, MTOP + 90, MX1 - MX0 - 60, 160
    pts = rr_pts(sw, sh, 26) + np.array([sx, sy], np.float32)
    poly(fr, [tuple(p) for p in pts], INK, 0, True, (24, 24, 28))
    cxs = sx + sw / 2
    shown = None
    for p, r in zip(pulls, res):
        if t >= p + 0.25:
            shown = (p, r)
    if closed:
        ctext(fr, 'CERRADO', FBLK, 38, (200, 200, 206), cxs, sy + 58)
    elif shown:
        p, r = shown
        if t < p + REV:
            k = int((t - p) * 18) % len(SPIN)
            ctext(fr, SPIN[k], FBLK, 70, (235, 235, 240), cxs, sy + 36, alpha=0.6)
        else:
            ctext(fr, '%+dR' % r, FBLK, 84, GREEN if r > 0 else RED, cxs, sy + 30)
    else:
        ctext(fr, '?', FBLK, 84, (120, 120, 128), cxs, sy + 30)
    for j in range(3):
        cv2.circle(fr, (int(MX0 + 70 + 65 * j), int(FY - 150)), 18, (210, 210, 216), -1, cv2.LINE_AA)
    line(fr, (MX0 + 40, FY - 70), (MX1 - 40, FY - 70), (210, 210, 216), 8)
    u = lever_u(t, pulls)
    by = FY - 330 + 150 * u
    line(fr, (MX0 - 2, FY - 250), (MX0 - 30, FY - 250), INK, 10)
    line(fr, (MX0 - 30, FY - 250), (MX0 - 30, by), INK, 8)
    cv2.circle(fr, (int(MX0 - 30), int(by)), 24, RED, -1, cv2.LINE_AA)
    cv2.circle(fr, (int(MX0 - 30), int(by)), 24, INK, 4, cv2.LINE_AA)
    return (MX0 - 30, by), u

def floatlab(fr, txt, p, d, col, dur=1.0, size=58):
    if 0 <= d < dur:
        a = ss(d / 0.15) * (1 - ss((d - dur + 0.3) / 0.3))
        ctext(fr, txt, FBLK, size, col, p[0], p[1] - 60 * d, alpha=a)

def reach(t, pulls):
    for p in pulls:
        if p - 0.35 <= t < p + 0.95:
            return ss((t - (p - 0.35)) / 0.3) * (1 - ss((t - p - 0.65) / 0.3))
    return 0.0

def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= R2
    pulls, res = (PULLS, RES) if not part2 else (PULLS2, [1, 1])
    closed = part2 and t >= CLOSE
    box = {}
    def dm(o): box['r'] = machine(o, t, pulls, res, closed)
    blend_draw(fr, 1 - ss((t - 15.3) / 0.6) if part2 else 1.0, dm)
    ball, u = box.get('r', ((MX0 - 30, FY - 330), 0.0))
    n = sum(1 for p in pulls if t >= p + REV)
    cum = sum(res[:n])
    for p, r in zip(pulls, res):
        floatlab(fr, '%+dR' % r, ((MX0 + MX1) / 2, MTOP - 60), t - p - REV, GREEN if r > 0 else RED)
    if part2 and t >= WALK:
        x = FX + 250 * (t - WALK) ** 1.0
        head, S = walker(fr, (t - WALK) * 7.5, x)
        face(fr, head, 1, 'happy')
        emote(fr, head, 'spark', ss((t - WALK) / 0.3) * (1 - ss((t - 18.0) / 0.3)), t)
    else:
        hip = (FX, FY - 129 * K); S, head = torso_pts(hip, 0.06)
        rest = [(S[0] + 2, S[1] + 98 * K), (S[0] + 14, S[1] + 96 * K)]
        rk = reach(t, pulls)
        hands = [rest[0], lerp(rest[1], (ball[0] - 8, ball[1]), rk)]
        pose(fr, hip, S, head, [(FX - 20, FY), (FX + 24, FY)], hands)
        if not part2:
            if t >= LOSS - 0.05: mood = 'wide'
            elif n >= 3: mood = 'worried'
            elif n >= 1: mood = 'happy'
            else: mood = 'n'
            face(fr, head, 1, mood)
            emote(fr, head, 'spark', ss((t - PULLS[1] - REV) / 0.3) * (1 - ss((t - 7.0) / 0.3)), t)
            emote(fr, head, 'sweat', ss((t - PULLS[2] - REV) / 0.3) * (1 - ss((t - LOSS) / 0.2)), t)
            emote(fr, head, '!', ss((t - LOSS) / 0.15) * (1 - ss((t - 11.6) / 0.3)), t)
        else:
            face(fr, head, 1, 'calm' if n < 2 else 'happy')
            emote(fr, head, 'calm', ss((t - 12.9) / 0.3) * (1 - ss((t - 14.5) / 0.3)), t)
    if t > 3.4:
        L = ('TRADES', str(n), INK if n else MUTE)
        Rr = ('DÍA', ('%+dR' % cum) if cum else '0R', GREEN if cum > 0 else (RED if cum < 0 else MUTE))
        stat2(fr, t - 3.4, L, Rr, a=1 - ss((t - 18.2) / 0.4))
    a = ss((t - 4.0) / 0.3) * (1 - ss((t - 5.7) / 0.3))
    pill(fr, '“Hoy saco +2R y me voy”', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 6.0) / 0.3) * (1 - ss((t - 7.0) / 0.3))
    pill(fr, '+2R: objetivo cumplido', FBLD, 56, W / 2, 440, a, INK, GREEN)
    a = ss((t - 7.2) / 0.3) * (1 - ss((t - 8.6) / 0.3))
    pill(fr, '“Una más, voy en racha”', FBLD, 56, W / 2, 440, a, INK, RED)
    a = ss((t - 8.8) / 0.3) * (1 - ss((t - 10.1) / 0.3))
    pill(fr, 'Una más… y otra… y otra', FBLD, 56, W / 2, 440, a, INK, RED)
    a = ss((t - 10.3) / 0.25) * (1 - ss((t - 12.0) / 0.3))
    pill(fr, 'De +2R a -1R en el día', FBLD, 56, W / 2, 440, a, RED, None)
    if 11.8 < t < 12.8:
        tint(fr, (247, 247, 249), ss((t - 11.8) / 0.35) * (1 - ss((t - 12.4) / 0.4)))
    a = ss((t - 12.6) / 0.3) * (1 - ss((t - 14.4) / 0.3))
    pill(fr, 'Otra vez. Mismo plan.', FBLD, 56, W / 2, 440, a, INK, BLUE)
    a = ss((t - 14.8) / 0.3) * (1 - ss((t - 16.4) / 0.3))
    pill(fr, '+2R: cierra la plataforma', FBLD, 54, W / 2, 440, a, INK, GREEN)
    a = ss((t - 16.6) / 0.3) * (1 - ss((t - 18.3) / 0.4))
    pill(fr, 'Se levanta con +2R.', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 18.6, 'Llegaste a tu objetivo:', ['cierra y', 'levántate.'], 23.0)
    hook2(fr, t, 'TRAGAMONEDAS · 12', [('Iba +2R.', INK), ('Terminó', INK), ('en -1R.', RED)], 3.1)
    return finish(fr, t, f, T, [LOSS])

if __name__ == '__main__':
    cli(v, T, 'p12', 'tragamonedas')
