from lib4 import *
T = 25.4
TRAIN_L = 1500; TOP = FY - 600; DOOR = 980
FX0 = 300
def tx_of(t):
    if t < 3.0: return -1900
    if t < 4.8: return -1900 + (FX0 - DOOR + 1900) * (1 - (1 - (t - 3.0) / 1.8) ** 2)
    if t < 6.7: return FX0 - DOOR
    if t < 11: return FX0 - DOOR + 0.5 * 950 * (t - 6.7) ** 2
    return None
FXR = 562
def tx2_of(t):
    if t < 14.4: return None
    if t < 16.2: return -1900 + (FXR - DOOR + 1900) * (1 - (1 - (t - 14.4) / 1.8) ** 2)
    if t < 18.6: return FXR - DOOR
    return FXR - DOOR + 0.5 * 950 * (t - 18.6) ** 2
def door1(t): return ss((t - 4.9) / 0.4) * (1 - ss((t - 6.15) / 0.3))
def door2(t): return ss((t - 16.3) / 0.4) * (1 - ss((t - 18.0) / 0.3))

def train(fr, tx, dopen, t, spd):
    y0, y1 = TOP, FY - 60
    pts = rr_pts(TRAIN_L, y1 - y0, 60) + np.array([tx, y0], np.float32)
    poly(fr, [tuple(p) for p in pts], (0, 0, 0), 0, True, (52, 52, 60))
    poly(fr, [(tx + 30, y0 + 40), (tx + TRAIN_L - 30, y0 + 40)], (0, 0, 0), 0, False)
    line(fr, (tx + 40, y0 + 34), (tx + TRAIN_L - 40, y0 + 34), (120, 120, 130), 4, False)
    line(fr, (tx + 20, y1 - 46), (tx + TRAIN_L - 20, y1 - 46), BLUE, 8, False)
    for i in range(7):
        wx = tx + 70 + i * 205
        if abs(wx + 60 - (tx + DOOR)) < 160: continue
        p2 = rr_pts(150, 150, 22) + np.array([wx, y0 + 90], np.float32)
        poly(fr, [tuple(p) for p in p2], (0, 0, 0), 0, True, (196, 204, 218))
        line(fr, (wx + 20, y0 + 115), (wx + 60, y0 + 210), (226, 230, 238), 6, False)
    dx = tx + DOOR; dw = 150
    p3 = rr_pts(dw, 440, 14) + np.array([dx - dw / 2, y1 - 470], np.float32)
    poly(fr, [tuple(p) for p in p3], (0, 0, 0), 0, True, (70, 70, 80))
    if dopen > 0.01:
        g = dw * dopen
        p4 = rr_pts(max(g, 8), 430, 8) + np.array([dx - g / 2, y1 - 465], np.float32)
        poly(fr, [tuple(p) for p in p4], (0, 0, 0), 0, True, (232, 234, 240))
    else:
        line(fr, (dx, y1 - 460), (dx, y1 - 40), (40, 40, 46), 4, False)
    for i in range(8):
        cx_ = tx + 120 + i * 180
        cv2.circle(fr, (int(cx_), int(FY - 34)), 30, INK, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(cx_), int(FY - 34)), 10, (140, 140, 150), -1, cv2.LINE_AA)
    if spd > 200:
        k = min((spd - 200) / 900, 1)
        r = np.random.RandomState(int(t * 30) % 5)
        for j in range(10):
            yy = TOP + 60 + r.rand() * 340; xx = tx - 60 - r.rand() * 300
            cv2.line(fr, (int(xx), int(yy)), (int(xx + 180 * k), int(yy)), (170, 170, 178), 4, cv2.LINE_AA)

def run_x(t):
    if t < 6.8: return FX0
    if t < 8.6:
        u = t - 6.8; return FX0 + 170 * u - 40 * (1 - math.exp(-u * 3))
    return FX0 + 170 * 1.8 - 40 * (1 - math.exp(-1.8 * 3))
RPH = None
def rph(t):
    return 2 * math.pi * 2.6 * max(t - 6.8, 0)

def rb_vals(t):
    tx = tx_of(t)
    if t >= 16.2:
        return 3.0, 10, 30
    if tx is None or t < 6.7:
        d = 0 if t < 11 else 99999
    else:
        d = tx - (FX0 - DOOR)
    stop = min(10 + d / 45, 40); obj = max(30 - d / 40, 4)
    if t > 11: stop, obj = 40, 4
    return obj / stop, stop, obj

def v(t, f):
    fr = base(t, f, lambda x: FY, 0.0)
    for x in range(-20, W + 40, 64):
        poly(fr, [(x, FY + 10), (x + 34, FY + 10), (x + 26, FY + 22), (x - 8, FY + 22)], (0, 0, 0), 0, True, (235, 200, 70))
    tx = tx_of(t)
    if tx is not None and tx < W + 50:
        spd = 950 * (t - 6.7) if t > 6.7 else 0
        train(fr, tx, door1(t), t, spd)
    tx2 = tx2_of(t)
    if tx2 is not None and tx2 < W + 50:
        spd = 950 * (t - 18.6) if t > 18.6 else (0 if t > 16.2 else 600)
        train(fr, tx2, door2(t), t, spd)
    # figure
    x = run_x(t); head = None; mood = 'n'; emo = None; ea = 0.0
    if t < 6.25:
        hd, S = None, None
        hip = (x, FY - 129 * K); S, head = torso_pts(hip, 0.16)
        ph_ = (S[0] + 70, S[1] + 34)
        pose(fr, hip, S, head, [(x - 20, FY), (x + 24, FY)], [(ph_[0] - 10, ph_[1] + 6), ph_])
        p = rr_pts(30, 52, 8) + np.array([ph_[0] - 6, ph_[1] - 40], np.float32)
        poly(fr, [tuple(q) for q in p], (0, 0, 0), 0, True, (60, 60, 70))
        cv2.rectangle(fr, (int(ph_[0] - 2), int(ph_[1] - 36)), (int(ph_[0] + 20), int(ph_[1] + 6)), (140, 190, 255), -1)
        face(fr, (head[0], head[1] + 6), 1, 'n')
        if t > 5.0:
            emo = 'calm'; ea = ss((t - 5.0) / 0.3) * (1 - ss((t - 6.0) / 0.2))
    elif t < 6.8:
        head, S = stander(fr, x, lean=-0.05, hands=None)
        mood = 'wide'; emo = '!'; ea = ss((t - 6.25) / 0.15)
        face(fr, head, 1, mood)
    elif t < 8.6:
        head = runner(fr, rph(t), x, FY)
        face(fr, head, 1, 'worried'); emo = 'sweat'; ea = 1.0
    elif t < 11.6:
        if t < 10.7:
            r_ = 1.45 * ss((t - 8.6) / 0.35)
        else:
            r_ = 1.45 * (1 - ss((t - 10.7) / 0.8))
        hip0 = (x, FY - 129 * K); S0, _ = torso_pts(hip0, 0.1)
        head, S = stander(fr, x, lean=0.1, rot=r_ * 0.93, pivot=(x, FY - 26), hands=[(S0[0] + 30 - 10 * r_, S0[1] + 100 - 160 * r_), (S0[0] + 40 - 10 * r_, S0[1] + 90 - 150 * r_)])
        face(fr, head, 1, 'tired' if r_ > 1.2 else 'worried')
    else:
        wait_hands = None
        if 12.6 < t < 14.2:
            hip = (x, FY - 129 * K); S, _ = torso_pts(hip, 0.06)
            wait_hands = [(S[0] + 8, S[1] + 96 * K), (S[0] + 60, S[1] + 26)]
        if t < 17.0:
            head, S = stander(fr, x, hands=wait_hands)
            face(fr, head, 1, 'calm' if t < 16.2 else 'happy')
            if t < 16.2:
                emo = 'calm'; ea = ss((t - 12.2) / 0.3) * (1 - ss((t - 15.9) / 0.3))
        else:
            a = 1 - ss((t - 17.1) / 0.5)
            def dr(o):
                hd, _ = stander(o, x + 30 * ss((t - 17.0) / 0.6), dy=-6 * ss((t - 17.0) / 0.6))
                face(o, hd, 1, 'happy')
            blend_draw(fr, a, dr)
            head = (x + 30, FY - 129 * K - 125 * K - 78 * K)
            emo = 'spark'; ea = ss((t - 17.0) / 0.3) * (1 - ss((t - 17.8) / 0.3))
    if head is not None and emo:
        emote(fr, head, emo, ea, t)
    # R:B card
    rb, stp, obj = rb_vals(t)
    u = min(max((3.0 - rb) / 2.6, 0), 1)
    if t > 3.4:
        stat_card(fr, t - 3.4, 'SI ENTRAS AHORA', 'R:B %.1f' % rb, risk_col(u), 'Stop %d pts  ·  Objetivo %d pts' % (stp, obj), MUTE, a=1 - ss((t - 19.4) / 0.4))
    a = ss((t - 4.0) / 0.4) * (1 - ss((t - 6.3) / 0.3))
    pill(fr, 'Tu setup, a tiempo', FBLD, 58, W / 2, 440, a, INK, GREEN)
    a = ss((t - 6.9) / 0.3) * (1 - ss((t - 8.8) / 0.3))
    pill(fr, 'Se fue sin ti… y lo persigues', FBLD, 52, W / 2, 440, a, INK, RED)
    a = ss((t - 9.0) / 0.3) * (1 - ss((t - 12.0) / 0.4))
    pill(fr, 'Entrar tarde sale caro', FBLD, 58, W / 2, 440, a, RED, None)
    a = ss((t - 12.3) / 0.4) * (1 - ss((t - 16.0) / 0.4))
    pill(fr, 'Respira. Siempre llega otro.', FBLD, 54, W / 2, 440, a, INK, BLUE)
    a = ss((t - 16.4) / 0.4) * (1 - ss((t - 19.4) / 0.4))
    pill(fr, 'Subes a tu precio', FBLD, 58, W / 2, 440, a, INK, GREEN)
    closing2(fr, t, 19.8, 'Si el precio ya se fue, no lo persigas.', ['Espera el', 'siguiente.'], 24.4)
    hook2(fr, t, 'FOMO · 01', [('Ese tren', INK), ('ya se fue.', RED)], 3.1)
    return finish(fr, t, f, T, [8.95])

if __name__ == '__main__':
    cli(v, T, 'p1', 'fomo')
