from lib3 import *
WHITE = (255, 255, 255)
AMBER = (235, 160, 20)

def risk_col(u):
    u = min(max(u, 0), 1)
    return SHADE(GREEN, AMBER, u / 0.5) if u < 0.5 else SHADE(AMBER, RED, (u - 0.5) / 0.5)

def blend_draw(fr, a, draw):
    if a <= 0.01: return
    if a >= 0.99: draw(fr); return
    ov = fr.copy(); draw(ov)
    fr[:] = cv2.addWeighted(ov, a, fr, 1 - a, 0)

def face(fr, head, d=1, mood='n', front=False, blink=False):
    hx, hy = head
    eyes = [(hx - 16, hy - 4), (hx + 16, hy - 4)] if front else [(hx + d * 20, hy - 4)]
    for i, (ex, ey) in enumerate(eyes):
        ex, ey = int(ex), int(ey)
        if blink or mood in ('calm', 'tired'):
            cv2.line(fr, (ex - 8, ey + 2), (ex + 8, ey + 2), WHITE, 4, cv2.LINE_AA)
        elif mood == 'happy':
            cv2.ellipse(fr, (ex, ey + 5), (8, 7), 0, 180, 360, WHITE, 4, cv2.LINE_AA)
        elif mood == 'wide':
            cv2.circle(fr, (ex, ey), 10, WHITE, -1, cv2.LINE_AA)
            cv2.circle(fr, (ex + (0 if front else d * 2), ey + 1), 4, INK, -1, cv2.LINE_AA)
        else:
            cv2.ellipse(fr, (ex, ey), (5, 8), 0, 0, 360, WHITE, -1, cv2.LINE_AA)
        if mood in ('angry', 'worried'):
            s = 1 if mood == 'angry' else -1
            if front:
                inner = 1 if i == 0 else -1
                p = (ex - inner * 11, ey - 20 - s * 4); q = (ex + inner * 9, ey - 15 + s * 4)
            else:
                p = (ex - d * 12, ey - 21 - s * 4); q = (ex + d * 9, ey - 15 + s * 4)
            cv2.line(fr, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), WHITE, 4, cv2.LINE_AA)

def emote(fr, head, kind, a, t=0.0, d=1):
    if a <= 0.01: return
    x, y = head[0] + d * 70, head[1] - 72
    if kind in ('!', '?'):
        card(fr, x - 36, y - 44, 72, 88, 34, alpha=a, scale=0.75 + 0.25 * min(a, 1))
        ctext(fr, kind, FBLK, 58, RED if kind == '!' else INK, x, y - 38, alpha=a)
        return
    if kind == 'calm':
        card(fr, x - 52, y - 30, 104, 60, 30, alpha=a)
        for j in range(3):
            cv2.circle(fr, (int(x - 22 + 22 * j), int(y)), 6, (150, 150, 158), -1, cv2.LINE_AA)
        return
    def dr(o):
        if kind == 'sweat':
            for j, (ox, oy) in enumerate(((-6, -10), (24, 18))):
                yy = y + oy + 18 * ((t * 1.6 + j * 0.5) % 1)
                xx = x + ox - d * 40
                cv2.circle(o, (int(xx), int(yy)), 9, (110, 160, 235), -1, cv2.LINE_AA)
                pts = np.array([[xx - 8, yy - 3], [xx + 8, yy - 3], [xx, yy - 20]], np.int32)
                cv2.fillPoly(o, [pts], (110, 160, 235), cv2.LINE_AA)
        elif kind == 'steam':
            for j in range(3):
                q = (t * 1.2 + j / 3) % 1
                cx_ = head[0] + (j - 1) * 30; cy_ = head[1] - 60 - 90 * q
                cv2.circle(o, (int(cx_ + 8 * math.sin(q * 6)), int(cy_)), int(12 + 16 * q), (185, 185, 192), -1, cv2.LINE_AA)
        elif kind == 'spark':
            for j, (ox, oy, s) in enumerate(((0, 0, 1.0), (40, 30, 0.6), (-30, 34, 0.5))):
                s *= 0.8 + 0.2 * math.sin(t * 8 + j)
                cx_, cy_ = x + ox - 20, y + oy
                for ang in (0, math.pi / 2):
                    dx, dy = math.cos(ang) * 22 * s, math.sin(ang) * 22 * s
                    cv2.line(o, (int(cx_ - dx), int(cy_ - dy)), (int(cx_ + dx), int(cy_ + dy)), GREEN, 5, cv2.LINE_AA)
    blend_draw(fr, a, dr)

def hook2(fr, t, eyebrow, lines, t_out=3.4):
    a_out = 1 - ss((t - t_out) / 0.6)
    if a_out <= 0.01: return
    n = len(lines); hh = 200 + 150 * n
    card(fr, 60, 380, 960, hh, 64, alpha=min(1, t / 0.25) * a_out, scale=0.94 + 0.06 * min(spring(t, 0.5), 1.05))
    ea = min(1, t / 0.4) * a_out
    cv2.circle(fr, (int(W / 2 - twidth(eyebrow, FMONO, 26, 8) / 2 - 24), 436), 9, BLUE, -1, cv2.LINE_AA) if ea > 0.5 else None
    ctext(fr, eyebrow, FMONO, 26, MUTE, W / 2, 420, alpha=ea, sp=8)
    for i, (tx, col) in enumerate(lines):
        d = t - (0.3 + i * 0.45)
        a = ss(d / 0.45) * a_out
        s = fit(tx, FBLK, 860, 140)
        ctext(fr, tx, FBLK, s, col, W / 2, 490 + i * 155 + 26 * (1 - ss(d / 0.45)), alpha=a, sp=-6)

def closing2(fr, t, t0, l1, l2, tfade):
    if t < t0: return
    d = t - t0
    a = min(1, d / 0.3) * (1 - ss((t - tfade) / 0.5))
    card(fr, 60, 360, 960, 560, 64, alpha=a, scale=0.94 + 0.06 * min(spring(d, 0.5), 1.05))
    if a > 0.5:
        cv2.circle(fr, (int(W / 2 - twidth('LA REGLA', FMONO, 26, 8) / 2 - 24), 414), 9, BLUE, -1, cv2.LINE_AA)
    ctext(fr, 'LA REGLA', FMONO, 26, MUTE, W / 2, 398, alpha=a, sp=8)
    s1 = fit(l1, FSEMI, 840, 58)
    ctext(fr, l1, FSEMI, s1, (80, 80, 88), W / 2, 462, alpha=a * ss(d / 0.4))
    s2 = min(fit(x, FBLK, 860, 116) for x in l2)
    for i, tx in enumerate(l2):
        dd = d - 0.6 - i * 0.35
        ctext(fr, tx, FBLK, s2, RED, W / 2, 560 + i * 130 + 22 * (1 - ss(dd / 0.4)), alpha=a * ss(dd / 0.4), sp=-5)
    ctext(fr, 'Información general, no asesoría financiera.', FMED, 26, MUTE, W / 2, 850, alpha=a * ss((d - 1.6) / 0.5), sp=0)

def stat_card(fr, t, label, value, vcol, sub=None, subcol=MUTE, a=1.0, y=150, w=780, h=None):
    h = h or (250 if sub else 200)
    x = W / 2 - w / 2
    card(fr, x, y, w, h, 56, alpha=min(1, max(t, 0) / 0.3) * a, scale=0.93 + 0.07 * min(spring(t, 0.5), 1.05))
    aa = min(1, max(t, 0) / 0.5) * a
    ctext(fr, label, FMONO, 24, MUTE, W / 2, y + 26, alpha=aa, sp=6)
    ctext(fr, value, FBLK, fit(value, FBLK, w - 80, 92), vcol, W / 2, y + 58, alpha=aa)
    if sub:
        ctext(fr, sub, FSEMI, 32, subcol, W / 2, y + 180, alpha=aa, sp=0)

def stat2(fr, t, left, right, a=1.0, y=150):
    x, w, h = 110, 860, 240
    card(fr, x, y, w, h, 56, alpha=min(1, max(t, 0) / 0.3) * a, scale=0.93 + 0.07 * min(spring(t, 0.5), 1.05))
    aa = min(1, max(t, 0) / 0.5) * a
    for i, (lab, val, col) in enumerate((left, right)):
        cx = x + w * (0.25 + 0.5 * i)
        ctext(fr, lab, FMONO, 24, MUTE, cx, y + 40, alpha=aa, sp=6)
        ctext(fr, val, FBLK, fit(val, FBLK, 380, 86), col, cx, y + 92, alpha=aa)
    cv2.line(fr, (int(x + w / 2), int(y + 50)), (int(x + w / 2), int(y + h - 50)), (225, 225, 230), 3, cv2.LINE_AA)

def runner(fr, ph, Fx, gy, body=INK, k=K, speed=1.0):
    lean = 0.20 * speed
    bob = 14 * k * abs(math.sin(ph)) * speed
    hip = (Fx, gy - 112 * k * 0.9 - bob)
    u = (math.sin(lean), -math.cos(lean))
    S = (hip[0] + u[0] * 125 * k, hip[1] + u[1] * 125 * k)
    head = (S[0] + math.sin(lean + 0.08) * 78 * k, S[1] - math.cos(lean + 0.08) * 78 * k)
    feet, hands = [], []
    for s in (-1, 1):
        pl = ph + (0 if s == 1 else math.pi)
        fx = Fx + 95 * k * math.sin(pl) * speed
        feet.append((fx, gy - 80 * k * max(0, math.cos(pl)) ** 0.8 * speed))
        pa = ph + (math.pi if s == 1 else 0)
        hands.append((S[0] + 20 * k + 62 * k * math.sin(pa) * speed, S[1] + 58 * k - 22 * k * math.cos(pa)))
    pose(fr, hip, S, head, feet, hands)
    return head

def stander(fr, x, gy=FY, lean=0.06, hands=None, dy=0.0, feet=None, rot=0.0, pivot=None):
    hip = (x, gy - 129 * K + dy)
    S, head = torso_pts(hip, lean)
    feet = feet or [(x - 20, gy), (x + 24, gy)]
    hands = hands or [(S[0] + 2, S[1] + 98 * K), (S[0] + 14, S[1] + 96 * K)]
    pose(fr, hip, S, head, feet, hands, rot=rot, pivot=pivot)
    if rot:
        head = rotp(head, pivot or hip, rot)
    return head, S

def walker(fr, ph, x, gy=FY, stride=1.0, lean=0.06):
    bob = 6 * abs(math.sin(ph)) * stride
    hip = (x, gy - 112 * K + bob)
    S, head = torso_pts(hip, lean)
    feet, hands = [], []
    for s in (1, -1):
        pl = ph + (0 if s == 1 else math.pi)
        fx = x + (-12 if s == 1 else 12) * K + 62 * K * math.sin(pl) * stride
        feet.append((fx, gy - 34 * K * max(0, math.cos(pl)) * stride))
        hands.append((S[0] - math.sin(pl) * 40 * K * stride, S[1] + 98 * K))
    pose(fr, hip, S, head, [feet[1], feet[0]], [hands[1], hands[0]])
    return head, S

def make_audio2(T, ev, tens, warm_t, out, seed=4):
    extra = [e for e in ev if e[0] in ('rumble', 'pop', 'splash', 'scribble')]
    base_ev = [e for e in ev if e[0] not in ('rumble', 'pop', 'splash', 'scribble')]
    make_audio(T, base_ev, tens, warm_t, out + '.base.wav', seed)
    with wave.open(out + '.base.wav') as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32767
    rng = np.random.RandomState(seed + 1)
    N = len(raw); L = raw[:, 0].copy(); R = raw[:, 1].copy()
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); n = min(len(sig), N - i)
        if n <= 0 or i < 0: return
        L[i:i + n] += sig[:n] * g; R[i:i + n] += sig[:n] * g
    for kind, t0, p in extra:
        if kind == 'rumble':
            d = np.arange(int(p * SR)) / SR
            add(lpf(rng.randn(len(d)), 160) * np.sin(np.pi * d / p) ** 1.2 * 0.9 + np.sin(2 * np.pi * 46 * d) * np.sin(np.pi * d / p) * 0.12, t0)
        elif kind == 'pop':
            d = np.arange(int(0.5 * SR)) / SR
            add((rng.randn(len(d)) * np.exp(-d / 0.03) * 0.9 + np.sin(2 * np.pi * 80 * d) * np.exp(-d / 0.1) * 0.6), t0, 0.7)
        elif kind == 'splash':
            d = np.arange(int(0.6 * SR)) / SR
            add(lpf(rng.randn(len(d)), 3500) * np.exp(-d / 0.15) * 0.35, t0)
        elif kind == 'scribble':
            d = np.arange(int(p * SR)) / SR
            add(lpf(rng.randn(len(d)), 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * d))) * 0.05, t0)
    t = np.arange(N) / SR
    pk = max(np.abs(L).max(), np.abs(R).max()); g = 0.85 / pk
    pcm = np.stack([L * g, R * g], 1) * np.clip((T - t) / 0.6, 0, 1)[:, None]
    with wave.open(out, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((pcm * 32767).astype(np.int16).tobytes())
    os.remove(out + '.base.wav')
