import sys, json
from lib5 import *
import audio5
tl = json.load(open('tl_BE.json')); T = tl['T']; S = {s['id']: (s['t0'], s['t1']) for s in tl['segs']}
pages = build_words(tl['segs'])
def U(t, sid, a=0., b=1.):  # progreso local 0..1 dentro de un tramo [a,b] del segmento
    t0, t1 = S[sid]; d = t1 - t0; return clamp((t - (t0 + a * d)) / max((b - a) * d, 1e-3))
def act(t, sid, pad=.25): t0, t1 = S[sid]; return t0 - .01 <= t < t1 + pad
# --- gráfico principal ---
C = gen_candles(96, [(4, 97.5), (4, 100)], seed=4, vol=.8)
C += [[100, 100.9, 99.6, 100.6], [100.6, 101.9, 100.3, 101.6], [101.6, 101.8, 100.7, 100.9], [100.9, 101.1, 99.75, 100.1],
      [100.1, 103.2, 99.95, 102.9], [102.9, 105.6, 102.4, 105.2], [105.2, 107.9, 104.6, 107.6], [107.6, 109.8, 107.1, 109.5], [109.5, 110.1, 108.6, 109.0]]
CH = Chart(110, 320, 760, 720, 93.5, 111.2, nvis=18)
ENTRY, STOP0, TP = 100, 97, 109
def tau_at(t):
    if t < S['pasa'][0]: return lerp(12.2, 17.6, ss(clamp((t - .25) / 2.6)))
    if t < S['entra'][0]: return lerp(17.6, 8.0, ss(U(t, 'pasa', 0, .9)))
    if t < S['saca'][0]: return lerp(8.0, 10.6, U(t, 'entra', 0, .95))
    if t < S['suerte'][0]:
        u = U(t, 'saca', 0, .32); v = U(t, 'saca', .5, .95)
        return lerp(10.6, 12.2, u) if v <= 0 else lerp(12.2, 17.6, ss(v))
    return 17.6
def stop_level(t):
    if t < S['pasa'][0] or t >= S['saca'][0]: return ENTRY
    if t < S['entra'][0]: return ENTRY if U(t, 'pasa') < .55 else STOP0
    return lerp(STOP0, ENTRY, back(U(t, 'entra', .55, .8), 1.2))
def chart_scene(fr, t, a):
    card(fr, 70, 250, 940, 860, 48, alpha=a)
    tau = tau_at(t); rew = S['pasa'][0] <= t < S['entra'][0]
    eyebrow(fr, 'EJEMPLO · M5 · PSICOTRADING 13', 300, a * .9)
    CH.draw(fr, C, tau, alpha=a)
    if tau > 8.2: CH.hline(fr, ENTRY + .02, BLUE, None, a * .9, x0=CH.x)
    if tau > 8.2:
        sl = stop_level(t); col = AMBER if sl > 97.5 else RED
        CH.hline(fr, sl - (.15 if sl > 99.5 else 0), col, 'STOP · BE' if sl > 99.5 else 'STOP -1R', a, x0=CH.px(8) - 20)
        CH.hline(fr, TP, GREEN, 'OBJETIVO +3R', a, x0=CH.px(8) - 20)
        text(fr, 'ENTRADA', 'mono', 24, BLUE, CH.x, CH.py(ENTRY) + 34, 'l', a)
    # miedo
    if act(t, 'entra', 0) and U(t, 'entra', .5) > 0:
        k = back(U(t, 'entra', .5, .62)); chip(fr, 'MIEDO', CH.px(10.5) + 80, CH.py(102.6), AMBER, size=30, alpha=a * clamp(k), scale=max(.01, k))
    # stop out
    so = None
    if S['saca'][0] <= t < S['suerte'][0]: so = t - (S['saca'][0] + .32 * (S['saca'][1] - S['saca'][0]))
    if t < S['pasa'][0]: so = 9
    if so is not None and so > 0:
        x = CH.px(11); y = CH.py(99.75)
        chip(fr, '0R', x, y + 60, RED, size=40, alpha=a, scale=lerp(1.6, 1, back(so / .2)))
    if tau > 16.4 and not rew:
        k = back((tau - 16.4) / .8); chip(fr, '+3R… sin ti', CH.px(15.2), CH.py(110.4), GREEN, size=30, alpha=a * clamp(k), scale=max(.01, k))
    if rew:
        cv2.addWeighted(fr, .82, np.full_like(fr, 235), .18, 0, fr)
        chip(fr, '◀◀  REBOBINA', W / 2, 1060, INK, size=30, alpha=a)
def scene(fr, t):
    if t < S['suerte'][0] + .25:
        a = 1 - ss((t - S['suerte'][0]) / .25); chart_scene(fr, t, a)
        if t < S['pasa'][0] and t > 2.2: stamp(fr, 'SIN TI', t - 2.2, W / 2, 640, 200, RED)
    if act(t, 'suerte'):
        lt = t - S['suerte'][0]; a = clamp(lt / .2) * (1 - ss((t - S['suerte'][1]) / .25))
        stamp(fr, 'MALA', lt, W / 2, 470, 190, (150, 150, 158), alpha=a); stamp(fr, 'SUERTE', lt - .12, W / 2, 660, 190, (150, 150, 158), alpha=a)
        k = eo((lt - .7) / .3)
        if k > 0: roi_draw(fr, a, lambda o: cv2.line(o, (110, 640), (int(110 + 860 * k), 460), RED, 22, cv2.LINE_AA))
        u = U(t, 'suerte', .5)
        if u > 0: chip(fr, 'SALIDA GRATIS', W / 2, 900, RED, size=56, alpha=a, scale=lerp(1.5, 1, back(u * 4)))
    # cuenta + cuatro + mesa
    if S['cuenta'][0] - .1 <= t < S['mesa'][1] + .25:
        a = clamp((t - S['cuenta'][0] + .1) / .25) * (1 - ss((t - S['mesa'][1]) / .25))
        card(fr, 70, 300, 940, 760, 48, alpha=a)
        eyebrow(fr, 'HAZ LA CUENTA · 10 TRADES', 370, a)
        chip(fr, 'R:B 1:3', W / 2, 440, BLUE, size=30, alpha=a)
        lost = [1, 4, 6, 8]
        for i in range(10):
            r, c = divmod(i, 5); x = 125 + c * 172; y = 530 + r * 200
            k = clamp((t - S['cuenta'][0] - .5 - i * .11) / .2)
            if k <= 0: continue
            fl = U(t, 'cuatro', .35 + .1 * lost.index(i), .45 + .1 * lost.index(i)) if i in lost else 0
            col = mixc((246, 246, 248), (254, 226, 226), fl)
            card(fr, x, y, 150, 170, 26, col, a * k, scale=lerp(.6, 1, back(k)), shadow=.06, border=(230, 230, 234))
            text(fr, f'T{i + 1}', 'mono', 24, MUTE, x + 75, y + 42, 'c', a * k)
            if fl > 0:
                text(fr, '0R', 'black', 52 * lerp(1.5, 1, back(fl)), RED, x + 75, y + 118, 'c', a * k)
                text(fr, '+3R', 'bold', 28, (170, 170, 176), x + 75, y + 154, 'c', a * k * fl)
                roi_draw(fr, a * fl, lambda o: cv2.line(o, (x + 48, y + 144), (x + 102, y + 144), RED, 4, cv2.LINE_AA))
            else:
                text(fr, '·', 'black', 52, (200, 200, 206), x + 75, y + 112, 'c', a * k)
        if act(t, 'mesa', .25):
            lt = t - S['mesa'][0]; n = int(round(12 * eo(lt / 1.1)))
            roi_draw(fr, a * .88, lambda o: cv2.rectangle(o, (70, 300), (1010, 1060), (255, 255, 255), -1))
            stamp(fr, f'-{n}R', lt, W / 2, 620, 260, RED, alpha=a)
            text(fr, 'que dejaste en la mesa', 'semi', 46, INK, W / 2, 860, 'c', a * clamp((lt - .6) / .3))
    if act(t, 'regla'):
        lt = t - S['regla'][0]; a = clamp(lt / .25) * (1 - ss((t - S['regla'][1]) / .25))
        card(fr, 70, 280, 940, 800, 48, alpha=a)
        eyebrow(fr, 'LA REGLA · EN TU PLAN', 350, a)
        rows = [(3, 'OBJETIVO', GREEN), (1, 'MOVER A BE AQUÍ', BLUE), (0, 'ENTRADA', INK), (-1, 'STOP', RED)]
        def yy(r): return 860 - (r + 1) * 105
        for r, lab, col in rows:
            k = clamp((lt - .3 - (2 - r) * .12) / .25)
            dline(fr, 170, yy(r), 900, col, 4, alpha=a * k)
            chip(fr, f'{r:+d}R' if r else '0R', 170, yy(r), col, size=26, alpha=a * k, anchor='l')
            text(fr, lab, 'xb', 34, col, 900, yy(r) - 16, 'r', a * k)
        u = U(t, 'regla', .45, .9); pr = lerp(0, 1.6, eo(u)); px_, py_ = 560, yy(pr)
        if u > 0:
            cv2.circle(fr, (px_, int(py_)), 22, INK, -1, cv2.LINE_AA); cv2.circle(fr, (px_, int(py_)), 9, WHITE, -1, cv2.LINE_AA)
        stop_r = -1 if pr < 1 else 0
        k2 = clamp((pr - 1) / .25)
        if k2 > 0:
            chip(fr, 'STOP → BE  ✓', W / 2, 960, GREEN, size=34, alpha=a * k2, scale=lerp(1.4, 1, back(k2)))
    if act(t, 'journal'):
        lt = t - S['journal'][0]; a = clamp(lt / .25) * (1 - ss((t - S['journal'][1]) / .25))
        card(fr, 70, 280, 940, 800, 48, alpha=a)
        eyebrow(fr, 'MI JOURNAL · ESTA SEMANA', 350, a)
        rows = [('LUN', 'BE me sacó', True), ('MAR', 'Llegó a +2R', False), ('MIÉ', 'BE me sacó', True), ('JUE', 'Stop -1R', False), ('VIE', 'BE me sacó', True)]
        for i, (d, s, be) in enumerate(rows):
            k = clamp((lt - .4 - i * .3) / .2); y = 430 + i * 110
            if k <= 0: continue
            rrect(fr, 120, y, 840, 90, 22, (254, 238, 238) if be else (246, 246, 248), a * k)
            text(fr, d, 'mono', 28, MUTE, 160, y + 56, 'l', a * k)
            text(fr, s, 'xb', 38, RED if be else INK, 280, y + 58, 'l', a * k)
            if be: chip(fr, 'BE', 890, y + 45, RED, size=28, alpha=a * k)
        u = U(t, 'journal', .65)
        if u > 0: chip(fr, '3 de 5 trades. Esa lista no miente.', W / 2, 1010, INK, size=32, alpha=a, scale=lerp(1.3, 1, back(u * 3)))
    if act(t, 'cta', 2):
        lt = t - S['cta'][0]; a = clamp(lt / .25)
        stamp(fr, 'Comenta', lt, W / 2, 520, 120, INK, alpha=a)
        u = clamp((lt - .35) / .3)
        if u > 0: chip(fr, 'STOP', W / 2, 720, BLUE, size=110, fname='black', alpha=a, scale=lerp(1.6, 1, back(u)))
        u2 = U(t, 'cta', .5)
        if u2 > 0: chip(fr, 'Síguenos  @caelumjournal', W / 2, 930, INK, size=40, alpha=a, scale=lerp(1.3, 1, back(u2 * 3)))
        text(fr, 'Información general, no asesoría financiera.', 'med', 26, MUTE, W / 2, 1050, 'c', a * .9)

cam = Cam()
cam.key(0, 1.08); cam.key(2.6, 1.0)
cam.key(S['pasa'][0], 1.0); cam.key(S['pasa'][1], 1.05, W / 2, 700); cam.key(S['entra'][1], 1.12, 600, 640)
cam.key(S['saca'][0] + 1.2, 1.12, 560, 700); cam.key(S['saca'][1], 1.0)
for sid in S: cam.punch(S[sid][0], .05)
s0 = S['saca']; t_so = s0[0] + .32 * (s0[1] - s0[0]); cam.shake(t_so, 16); cam.punch(t_so, .08)
cam.shake(2.2, 18); cam.punch(2.2, .1)
cam.punch(S['suerte'][0] + .7, .06); cam.shake(S['mesa'][0] + 1.1, 20); cam.punch(S['mesa'][0] + 1.1, .1)
for i in range(4): cam.punch(S['cuatro'][0] + (S['cuatro'][1] - S['cuatro'][0]) * (.35 + .1 * i), .03)

def sfx():
    ev = [('boom', 2.2, 1.0), ('ding', 2.1, .6), ('riser', S['mesa'][0] + 1.1, .9)]
    for sid in S: ev.append(('whoosh', S[sid][0] - .05, .8))
    ev += [('boom', t_so, .8), ('ding', s0[0] + .9 * (s0[1] - s0[0]), .7), ('pop', S['entra'][0] + .55 * (S['entra'][1] - S['entra'][0]), 1)]
    ev += [('boom', S['suerte'][0] + .7, .6), ('pop', S['suerte'][0] + .5 * (S['suerte'][1] - S['suerte'][0]), 1)]
    for i in range(10): ev.append(('pop', S['cuenta'][0] + .5 + i * .11, .5))
    for i in range(4): ev.append(('pop', S['cuatro'][0] + (S['cuatro'][1] - S['cuatro'][0]) * (.35 + .1 * i), 1.0))
    ev += [('boom', S['mesa'][0] + 1.1, 1.0), ('ding', S['regla'][0] + (S['regla'][1] - S['regla'][0]) * .8, .7), ('boom', S['cta'][0] + .35, .6)]
    return ev
if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        render('BE', T, scene, cam, pages, 'fr/be', frames=[float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == 'audio':
        audio5.mix2('BE', sfx(), drop=S['pasa'][0], breaks=[(S['suerte'][0], S['suerte'][0] + .7)])
    else:
        render('BE', T, scene, cam, pages, 'be_v.mp4')
