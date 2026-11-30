from lib4 import *
T = 25.6
CX = 540
WINS = [4.2, 5.2, 6.2, 7.2, 8.2]
ADD = 9.4; DROP = 11.3; R2 = 14.2
P = 1.0
def ball_pos(phi, Sy, Hh=440, sp=100):
    hy = Sy + 96
    if phi < 0.5:
        q = phi / 0.5; x = CX + sp - 2 * sp * q; y = hy - Hh * 4 * q * (1 - q)
    else:
        q = (phi - 0.5) / 0.5; x = CX - sp + 2 * sp * q; y = hy - Hh * 0.8 * 4 * q * (1 - q)
    return x, y
def balls_at(t, Sy, erratic):
    out = []
    n = 3
    for i in range(n):
        phi = (t / P + i / n) % 1
        x, y = ball_pos(phi, Sy)
        if erratic > 0:
            x += math.sin(t * 7 + i * 2) * 50 * erratic; y += math.sin(t * 5 + i) * 60 * erratic
        out.append((x, y, 26, GREEN))
    if erratic > 0:
        phi = (t / 0.8 + 0.33) % 1
        x, y = ball_pos(phi, Sy, 540, 150)
        x += math.sin(t * 9) * 40; 
        out.append((x, y, 54, RED))
    return out
def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    part2 = t >= R2 - 0.4
    err = 0.0 if part2 else ss((t - ADD) / 0.6)
    hs = 6 * math.sin(t * 40) * err
    bob = 10 * math.sin(2 * math.pi * t / (P / 3))
    dropk = ss((t - DROP) / 0.3) if (not part2 and t >= DROP) else 0
    hand_free = (100 + 25 * err * math.sin(t * 13), 100 + bob * (1 - dropk))
    if dropk > 0:
        hand_free = lerp(hand_free, (40, -130), dropk)
    S = front_fig(fr, CX + hs, FY, 30 * dropk, 0.0, INK, hand_free, hs)
    head = (CX + hs * 2, S[1] - 78)
    if not part2:
        mood = 'happy' if t < ADD - 0.4 else ('worried' if t < DROP else 'wide')
        if t > 8.2 and t < ADD - 0.4: mood = 'happy'
    else:
        mood = 'calm' if t < 18.5 else 'happy'
    face(fr, head, 1, mood, front=True)
    if not part2 and 8.4 < t < ADD + 0.4:
        emote(fr, head, 'spark', ss((t - 8.4) / 0.3) * (1 - ss((t - ADD) / 0.3)), t)
    if not part2 and ADD + 0.4 < t < DROP:
        emote(fr, head, 'sweat', 1.0, t)
    if not part2 and DROP <= t < 13.8:
        emote(fr, head, '!', ss((t - DROP) / 0.15) * (1 - ss((t - 13.0) / 0.3)), t)
    # balls
    if t >= 3.4:
        if part2 or t < DROP:
            bl = balls_at(t, S[1], err if not part2 else 0)
            if not part2 and ADD <= t < ADD + 0.6:
                bl = bl[:3]
                u = (t - ADD) / 0.6
                bl.append((CX + 400 - 400 * u, FY - 600 * 4 * u * (1 - u) - 300, 54 * min(u * 2, 1), RED))
        else:
            d = t - DROP
            bl = []
            r_ = np.random.RandomState(4)
            for (x0, y0, rad, col) in balls_at(DROP, FY - 470, 1.0):
                vx = (r_.rand() - 0.5) * 520
                floor = FY - rad
                tf = math.sqrt(max(2 * (floor - y0) / 2600, 0.01))
                if d < tf:
                    y = y0 + 0.5 * 2600 * d * d
                else:
                    y = floor - 90 * abs(math.sin(math.pi * (d - tf) / 0.4)) * math.exp(-(d - tf) / 0.35)
                x = x0 + vx * min(d, 1.2) * (1 - min(d, 1.2) / 2.4)
                bl.append((x, y, rad, col))
        for (x, y, rad, col) in bl:
            cv2.circle(fr, (int(x), int(y)), int(rad), tuple(int(c) for c in col), -1, cv2.LINE_AA)
            cv2.circle(fr, (int(x), int(y)), int(rad), INK, 4, cv2.LINE_AA)
            cv2.circle(fr, (int(x - rad * 0.35), int(y - rad * 0.35)), max(int(rad * 0.22), 2), (255, 255, 255), -1, cv2.LINE_AA)
            if rad > 40:
                ctext(fr, '4R', FBLK, 34, (255, 255, 255), x, y - 20)
    # card
    if not part2:
        wins = sum(1 for w in WINS if t >= w)
        val = wins - (4 if t >= DROP + 0.5 else 0)
        col = GREEN if t < DROP + 0.5 else RED
        sub = 'Riesgo por trade: 1R' if t < ADD else 'Riesgo por trade: 4R'
        subc = MUTE if t < ADD else RED
    else:
        wins = sum(1 for w in WINS if t >= w - WINS[0] + R2 + 0.6)
        val = wins; col = GREEN; sub = 'Riesgo por trade: 1R'; subc = MUTE
    if t > 3.4:
        stat_card(fr, t - 3.4, 'RESULTADO DE LA SEMANA', '%+dR' % val if val else '0R', col, sub, subc, a=1 - ss((t - 19.4) / 0.4))
    for w in WINS:
        for off in ((0,) if True else ()):
            tw = w if not part2 else w - WINS[0] + R2 + 0.6
            d = t - tw
            if 0 <= d < 0.8 and (part2 == (tw >= R2)):
                tick(fr, CX + 230, 760, GREEN, ss(d / 0.15) * (1 - ss((d - 0.5) / 0.3)), 0.8)
    if not part2 and DROP + 0.5 <= t < DROP + 1.6:
        d = t - DROP - 0.5
        pill(fr, '-4R', FBLK, 70, CX + 250, 720, ss(d / 0.2) * (1 - ss((d - 0.8) / 0.3)), RED, None)
    a = ss((t - 4.0) / 0.4) * (1 - ss((t - 7.4) / 0.3))
    pill(fr, 'Mismo tamaño, una tras otra', FBLD, 54, W / 2, 440, a, INK, GREEN)
    a = ss((t - 7.7) / 0.3) * (1 - ss((t - 9.3) / 0.3))
    pill(fr, '5 seguidas. Soy imparable.', FBLD, 56, W / 2, 440, a, INK, AMBER)
    a = ss((t - 9.5) / 0.3) * (1 - ss((t - 11.2) / 0.2))
    pill(fr, '“Ahora voy con todo”', FBLD, 58, W / 2, 440, a, INK, RED)
    a = ss((t - 11.4) / 0.25) * (1 - ss((t - 13.6) / 0.3))
    pill(fr, 'Una pérdida borra 4 ganancias', FBLD, 52, W / 2, 440, a, RED, None)
    a = ss((t - 14.4) / 0.4) * (1 - ss((t - 19.3) / 0.4))
    pill(fr, 'En racha o en caída: mismo riesgo', FBLD, 50, W / 2, 440, a, INK, GREEN)
    if 13.4 < t < 14.4:
        tint(fr, (247, 247, 249), ss((t - 13.4) / 0.4) * (1 - ss((t - 13.9) / 0.4)))
    closing2(fr, t, 19.8, 'La racha no sube tu riesgo.', ['Tu ego', 'sí lo hace.'], 24.6)
    hook2(fr, t, 'RACHAS · 03', [('Cinco ganadas', INK), ('no te hacen', INK), ('invencible.', RED)], 3.1)
    return finish(fr, t, f, T, [DROP + 0.4])

if __name__ == '__main__':
    cli(v, T, 'p3', 'racha')
