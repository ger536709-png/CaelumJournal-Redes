from lib4 import *
T = 26.0
PIT0, PIT1 = 700, 850
DAYS = [3.6, 6.6, 9.6]
WALK = 1.9; X0 = 260
JOURNAL = (12.6, 16.2)
D4 = 16.4
def pit_bg(fr):
    p = [(PIT0, FY), (PIT1, FY), (PIT1 - 10, FY + 280), (PIT0 + 10, FY + 280)]
    poly(fr, p, INK, 5, True, (66, 66, 74))
    cv2.line(fr, (PIT0 + 4, FY), (PIT1 - 4, FY), (66, 66, 74), 10)
def walk_ph(t, t0):
    return 2 * math.pi * 1.6 * max(t - t0, 0)
def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    pit_bg(fr)
    under = fr.copy()
    head = None; mood = 'n'
    day = None
    for i, d0 in enumerate(DAYS):
        if d0 - 0.2 <= t < d0 + 3.0:
            day = i
    if t < DAYS[0]:
        head, _ = stander(fr, X0); mood = 'n'
    elif day is not None and t < 12.6:
        d0 = DAYS[day]; dt = t - d0
        if dt < WALK:
            x = X0 + (PIT0 + 40 - X0) * dt / WALK
            head, _ = walker(fr, walk_ph(t, d0), x)
            mood = 'n' if day == 0 else ('worried' if day == 1 else 'tired')
        else:
            fd = dt - WALK
            x = PIT0 + 40 + 40 * ss(fd / 0.3)
            dy = min(0.5 * 3000 * fd * fd, 300)
            hip = (x + 20, FY - 129 * K + dy); S, hd = torso_pts(hip, 0.0)
            pose(fr, hip, S, hd, [(hip[0] - 30, hip[1] + 150), (hip[0] + 30, hip[1] + 150)], [(S[0] - 70, S[1] - 110 * ss(fd / 0.3)), (S[0] + 70, S[1] - 120 * ss(fd / 0.3))])
            head = hd; mood = 'wide'
    elif t < D4:
        x = 420
        hip = (x, FY - 129 * K); S, head = torso_pts(hip, 0.14)
        nb = (S[0] + 80, S[1] + 40)
        wr = (nb[0] + 10 + 20 * math.sin(t * 9), nb[1] - 6 + 4 * math.sin(t * 13))
        pose(fr, hip, S, head, [(x - 20, FY), (x + 24, FY)], [(nb[0] - 20, nb[1] + 10), wr])
        p = rr_pts(90, 64, 10) + np.array([nb[0] - 30, nb[1] - 20], np.float32)
        poly(fr, [tuple(q) for q in p], INK, 4, True, (250, 250, 252))
        line(fr, wr, (wr[0] + 20, wr[1] - 40), BLUE, 6)
        mood = 'n'
        head = (head[0], head[1] + 4)
    else:
        dt = t - D4
        if dt < 1.5:
            x = X0 + (PIT0 - 210 - X0) * dt / 1.5
            head, _ = walker(fr, walk_ph(t, D4), x); mood = 'n'
        elif dt < 2.1:
            x = PIT0 - 210
            head, _ = stander(fr, x); mood = 'n'
        elif dt < 2.9:
            u = (dt - 2.1) / 0.8
            x = PIT0 - 210 + (PIT1 + 70 - (PIT0 - 210)) * u
            y = FY - 129 * K - 250 * 4 * u * (1 - u)
            hip = (x, y); S, head = torso_pts(hip, 0.2)
            pose(fr, hip, S, head, [(x - 40, y + 110), (x + 30, y + 100)], [(S[0] + 60, S[1] - 90), (S[0] + 80, S[1] - 70)])
            mood = 'happy'
        else:
            x = PIT1 + 70 + min((dt - 2.9) * 60, 50)
            head, _ = stander(fr, x) if dt > 4.0 else walker(fr, walk_ph(t, D4 + 2.9), x)
            mood = 'happy'
    fr[FY + 6:FY + 300, PIT0 - 30:PIT1 + 30] = under[FY + 6:FY + 300, PIT0 - 30:PIT1 + 30]
    if head is not None:
        face(fr, head, 1, mood)
        if day is not None and t < 12.6:
            dt = t - DAYS[day]
            if dt > WALK:
                emote(fr, head, '!', ss((dt - WALK) / 0.12) * (1 - ss((dt - 2.7) / 0.2)), t)
        if t >= D4 + 1.5 and t < D4 + 2.1:
            emote(fr, head, '?' if t < D4 + 1.8 else 'spark', 1.0, t)
    # warning sign day 4
    if t >= D4 - 0.3:
        a = ss((t - D4 + 0.3) / 0.4)
        sx = PIT0 - 50
        line(fr, (sx, FY), (sx, FY - 230), INK, 8)
        def dr(o):
            poly(o, [(sx, FY - 330), (sx + 70, FY - 210), (sx - 70, FY - 210)], INK, 6, True, (250, 205, 60))
            ctext(o, '!', FBLK, 70, INK, sx, FY - 312)
        blend_draw(fr, a, dr)
    # journal card
    if JOURNAL[0] <= t < JOURNAL[1] + 0.4:
        d = t - JOURNAL[0]; a = min(1, d / 0.3) * (1 - ss((t - JOURNAL[1]) / 0.4))
        card(fr, 120, 600, 840, 400, 48, alpha=a, scale=0.93 + 0.07 * min(spring(d, 0.5), 1.05))
        ctext(fr, 'JOURNAL · TRADE #3', FMONO, 24, MUTE, 540, 634, alpha=a, sp=6)
        rows = [('Setup', 'Entrada sin confirmación', INK), ('Resultado', '-1R', RED), ('Patrón', '3 veces esta semana', RED)]
        for i, (k_, v_, c_) in enumerate(rows):
            ra = a * ss((d - 0.5 - i * 0.7) / 0.3)
            text(fr, k_, FSEMI, 34, MUTE, x=190, y=700 + i * 78, alpha=ra)
            text(fr, v_, FBLD, 38, c_, x=430, y=696 + i * 78, alpha=ra, reveal=min(1, max(d - 0.5 - i * 0.7, 0) / 0.6))
        ca = a * ss((d - 2.8) / 0.3)
        if ca > 0.01:
            p = rr_pts(330, 56, 28) + np.array([540 - 165, 920], np.float32)
            poly(fr, [tuple(q) for q in p], (0, 0, 0), 0, True, (252, 226, 228))
            ctext(fr, 'ERROR REPETIDO', FMONO, 26, RED, 540, 932, alpha=ca, sp=4)
    # stat card
    if t < 12.6:
        n = sum(1 for d0 in DAYS if t >= d0 + WALK + 0.15)
        lab, val, col = 'MISMO ERROR', '%d %s' % (n, 'vez' if n == 1 else 'veces'), (INK if n == 0 else RED)
        sub = 'Día %d' % ((day or 0) + 1) if t >= DAYS[0] - 0.2 else 'Sin registro'
    else:
        ok = t >= D4 + 2.9
        lab, val, col = 'MISMO ERROR', 'Evitado' if ok else '3 veces', GREEN if ok else RED
        sub = 'Día 4 · con journal' if t >= D4 else 'Lo anotas'
    if t > 3.4:
        stat_card(fr, t - 3.4, lab, val, col, sub, MUTE, a=1 - ss((t - 20.0) / 0.4))
    a = ss((t - DAYS[0] + 0.1) / 0.3) * (1 - ss((t - DAYS[0] - 2.8) / 0.2))
    pill(fr, 'Mala suerte', FBLD, 60, W / 2, 440, a, INK, AMBER)
    a = ss((t - DAYS[1] + 0.1) / 0.3) * (1 - ss((t - DAYS[1] - 2.8) / 0.2))
    pill(fr, 'Mala suerte… otra vez', FBLD, 58, W / 2, 440, a, INK, AMBER)
    a = ss((t - DAYS[2] + 0.1) / 0.3) * (1 - ss((t - 12.4) / 0.2))
    pill(fr, 'Ya no es suerte. Es un patrón.', FBLD, 52, W / 2, 440, a, RED, None)
    a = ss((t - 12.7) / 0.3) * (1 - ss((t - 16.3) / 0.2))
    pill(fr, 'Lo anotas. Lo ves.', FBLD, 58, W / 2, 440, a, INK, BLUE)
    a = ss((t - D4 + 0.1) / 0.3) * (1 - ss((t - 20.0) / 0.4))
    pill(fr, 'Tu journal te avisa antes', FBLD, 56, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 20.4, 'Lo que no anotas,', ['lo vuelves', 'a repetir.'], 25.0)
    hook2(fr, t, 'JOURNAL · 05', [('Sin registro,', INK), ('repites el', INK), ('mismo error.', RED)], 3.1)
    return finish(fr, t, f, T, [DAYS[0] + WALK + 0.3, DAYS[1] + WALK + 0.3, DAYS[2] + WALK + 0.3])

if __name__ == '__main__':
    cli(v, T, 'p5', 'journal')
