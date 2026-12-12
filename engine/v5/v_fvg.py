import sys, json
from lib5 import *
import audio5
tl = json.load(open('tl_FVG.json')); T = tl['T']; S = {s['id']: (s['t0'], s['t1']) for s in tl['segs']}
pages = build_words(tl['segs'])
def U(t, sid, a=0., b=1.):
    t0, t1 = S[sid]; d = t1 - t0; return clamp((t - (t0 + a * d)) / max((b - a) * d, 1e-3))
def act(t, sid, pad=.25): t0, t1 = S[sid]; return t0 - .01 <= t < t1 + pad
def fade(t, a, b, k=.25): return clamp((t - a + .01) / k) * (1 - ss((t - b) / k))
# --- gráfico de contexto (hook / regresa) ---
P3 = [[100, 103, 99.5, 102], [102, 110.6, 101.6, 110], [110, 112.2, 105.5, 111.5]]
G = gen_candles(95, [(6, 99), (2, 100)], seed=9, vol=.7) ; i3 = len(G)
G += P3 + [[111.5, 114.2, 110.8, 113.6], [113.6, 114.0, 110.9, 111.2], [111.2, 111.6, 107.4, 107.9], [107.9, 108.4, 104.6, 106.0],
           [106.0, 109.8, 105.7, 109.5], [109.5, 113.9, 109.1, 113.5], [113.5, 117.8, 113.0, 117.4], [117.4, 118.6, 116.6, 118.0]]
GC = Chart(110, 330, 760, 700, 93, 120, nvis=len(G) + 1)
def ctx_chart(fr, t, a, tau, zone_a=1., label='FVG', pulse=0.):
    card(fr, 70, 250, 940, 860, 48, alpha=a)
    eyebrow(fr, 'EJEMPLO · M15 · CONCEPTOS 01', 300, a * .9)
    if tau > i3 + 2.6 and zone_a > 0:
        za = (0.16 + .1 * pulse) * zone_a
        GC.zone(fr, 103, 105.5, GC.px(i3) - 18, GC.x + GC.w, BLUE, za * a, label, a * zone_a)
    GC.draw(fr, G, tau, alpha=a)
# --- diagrama grande de 3 velas ---
DG = Chart(150, 330, 640, 700, 97.5, 114, nvis=3)
def big3(fr, t, a, show=(1, 1, 1), hi1=0., lo3=0., zone=0., speed=0., vprof=0.):
    card(fr, 70, 250, 940, 860, 48, alpha=a)
    for i, c in enumerate(P3):
        k = show[i]
        if k <= 0: continue
        o, h, l, cl = c; x = DG.px(i); bw = 120 * lerp(.4, 1, back(k))
        col = GREEN
        def f(ov):
            cv2.line(ov, (int(x), int(DG.py(h))), (int(x), int(DG.py(l))), col, 10, cv2.LINE_AA)
            cv2.rectangle(ov, (int(x - bw / 2), int(DG.py(cl))), (int(x + bw / 2), int(DG.py(o))), col, -1, cv2.LINE_AA)
        roi_draw(fr, a * clamp(k * 2), f)
        chip(fr, str(i + 1), x, 1005, INK, size=34, alpha=a * clamp(k * 2))
    if hi1 > 0:
        x0 = DG.px(0) - 40; x1 = lerp(x0, 960, eo(hi1)); dline(fr, x0, DG.py(103), x1, BLUE, 5, alpha=a)
        text(fr, 'MECHA ALTA · VELA 1', 'mono', 24, BLUE, 960, DG.py(103) + 40, 'r', a * clamp(hi1 * 2) * (1 - clamp(vprof * 3)))
    if lo3 > 0:
        x1 = DG.px(2) + 40; x0 = lerp(x1, 120, eo(lo3)); dline(fr, x0, DG.py(105.5), x1, BLUE, 5, alpha=a)
        text(fr, 'MECHA BAJA · VELA 3', 'mono', 24, BLUE, 120, DG.py(105.5) - 18, 'l', a * clamp(lo3 * 2))
    if zone > 0:
        DG.zone(fr, 103, 105.5, 120, lerp(120, 960, eo(zone)), BLUE, .22 * a, None, a)
        stamp(fr, 'FVG', (zone - .3) * 1.2, 860, DG.py(104.25) - 6, 64, BLUE, alpha=a * (1 - clamp(vprof * 3)))
    if speed > 0:
        for j in range(5):
            y = DG.py(103 + j * 1.6); ph = (t * 2.2 + j * .37) % 1
            x0 = DG.px(1) + 90 + 40 * ph; roi_draw(fr, a * speed * (1 - ph), lambda o: cv2.line(o, (int(x0), int(y)), (int(x0 + 90), int(y)), AMBER, 5, cv2.LINE_AA))
    if vprof > 0:
        for p in np.arange(98.5, 113.5, 1.0):
            inside = 103 <= p <= 105.5; L = (18 if inside else 70 + 50 * math.sin(p * 1.7) ** 2) * eo(vprof)
            y = DG.py(p); roi_draw(fr, a * .85, lambda o: cv2.rectangle(o, (int(960 - L), int(y - 12)), (960, int(y + 12)), (AMBER if inside else (200, 200, 206)), -1))
        text(fr, 'casi sin operaciones', 'xb', 30, AMBER, 945, DG.py(103) + 52, 'r', a * clamp(vprof * 2 - .6))
def mini3(fr, x, y, bull, a, k):
    c = P3 if bull else [[2 * 106 - v for v in (o, h, l, cl)] for o, h, l, cl in P3]
    M = Chart(x, y, 300, 430, 96 if bull else 98, 114 if bull else 116, nvis=3)
    for i, (o, h, l, cl) in enumerate(c):
        kk = clamp(k * 3 - i * .5)
        if kk <= 0: continue
        xx = M.px(i); col = GREEN if cl >= o else RED
        def f(ov):
            cv2.line(ov, (int(xx), int(M.py(h))), (int(xx), int(M.py(l))), col, 6, cv2.LINE_AA)
            y0, y1 = sorted((M.py(o), M.py(cl))); cv2.rectangle(ov, (int(xx - 30), int(y0)), (int(xx + 30), int(y1)), col, -1, cv2.LINE_AA)
        roi_draw(fr, a * kk, f)
    z0, z1 = (103, 105.5) if bull else (106.5, 109)
    if k > .7: M.zone(fr, z0, z1, x, x + 300, GREEN if bull else RED, .22 * a, None, a * clamp((k - .7) / .2))
def scene(fr, t):
    # hook
    if t < S['nombre'][0] + .25:
        a = fade(t, -1, S['nombre'][0]); tau = lerp(i3 + 1.5, i3 + 4.0, eo(clamp((t - .2) / 1.4)))
        ctx_chart(fr, t, a, tau, clamp((t - 1.2) / .3), '?', .5 + .5 * math.sin(t * 9))
        if t > 1.4: chip(fr, '¿Qué es este hueco?', W / 2, 1060, INK, size=34, alpha=a, scale=lerp(1.3, 1, back((t - 1.4) / .25)))
    if act(t, 'nombre'):
        lt = t - S['nombre'][0]; a = fade(t, S['nombre'][0], S['nombre'][1])
        stamp(fr, 'FAIR VALUE', lt, W / 2, 470, 140, INK, alpha=a); stamp(fr, 'GAP', lt - .15, W / 2, 640, 170, INK, alpha=a)
        u = U(t, 'nombre', .55)
        if u > 0: stamp(fr, 'FVG', (u) * 1.5, W / 2, 900, 230, BLUE, fname='serif', alpha=a)
    if act(t, 'sesenta'):
        lt = t - S['sesenta'][0]; a = fade(t, S['sesenta'][0], S['sesenta'][1]); u = clamp(lt / 2.0)
        cx, cy, r = W / 2, 660, 230
        roi_draw(fr, a, lambda o: cv2.circle(o, (int(cx), cy), r, (228, 228, 233), 26, cv2.LINE_AA))
        roi_draw(fr, a, lambda o: cv2.ellipse(o, (int(cx), cy), (r, r), -90, 0, int(360 * (1 - u)), BLUE, 26, cv2.LINE_AA))
        stamp(fr, '60', lt, cx, cy - 20, 170, INK, alpha=a)
        text(fr, 'SEGUNDOS', 'mono', 30, MUTE, cx, cy + 90, 'c', a, sp=6)
    # diagrama
    if S['tres'][0] - .01 <= t < S['porque'][1] + .25:
        a = fade(t, S['tres'][0], S['porque'][1])
        sh = (clamp((t - S['tres'][0] - .2) / .3), clamp((t - S['tres'][0] - .45) / .3), clamp((t - S['tres'][0] - .7) / .3))
        if t >= S['velas'][0] - .1:
            sh = (1, 1, 1)
            if t < S['velas'][1]:
                sh = (1, clamp(U(t, 'velas', .2, .32)), clamp(U(t, 'velas', .78, .9)))
                sh = (1 if U(t, 'velas', 0, .08) > 0 else 0,) + sh[1:]
        big3(fr, t, a, sh, hi1=U(t, 'mechas', .05, .35), lo3=U(t, 'mechas', .55, .85), zone=U(t, 'espacio', .55, .85),
             speed=fade(t, S['porque'][0] + .8, S['porque'][1]) , vprof=U(t, 'porque', .35, .6))
        if act(t, 'velas', 0) and U(t, 'velas', .3) > 0 and U(t, 'velas', .3) < 1:
            k = back(U(t, 'velas', .3, .4)); chip(fr, 'IMPULSO', DG.px(1) + 150, DG.py(107), GREEN, size=30, alpha=a * clamp(k), scale=max(.01, k))
        if act(t, 'espacio', 0):
            u = U(t, 'espacio', 0, .4)
            if u > 0 and U(t, 'espacio', .45) <= 0: chip(fr, 'NO SE TOCAN', W / 2, 1060, INK, size=32, alpha=a, scale=lerp(1.3, 1, back(u * 2)))
        if act(t, 'porque', 0) and U(t, 'porque', .8) > 0:
            chip(fr, 'DESEQUILIBRIO', W / 2, 1060, AMBER, size=36, alpha=a, scale=lerp(1.4, 1, back(U(t, 'porque', .8, .9))))
    if act(t, 'regresa'):
        a = fade(t, S['regresa'][0], S['regresa'][1]); u = U(t, 'regresa', .05, .95)
        tau = lerp(i3 + 3, len(G), ss(u)); ctx_chart(fr, t, a, tau, 1, 'FVG')
        if tau > i3 + 6.7: chip(fr, 'VOLVIÓ A LA ZONA', GC.px(i3 + 7), GC.py(102.2), BLUE, size=28, alpha=a, scale=lerp(1.4, 1, back((tau - i3 - 6.7) / .5)))
    if act(t, 'tipos'):
        lt = t - S['tipos'][0]; a = fade(t, S['tipos'][0], S['tipos'][1])
        for j, bull in enumerate((True, False)):
            k = U(t, 'tipos', 0 if bull else .5, .25 if bull else .75)
            x = 85 + j * 470
            card(fr, x, 300, 440, 760, 40, alpha=a * clamp(k * 3), scale=lerp(.8, 1, back(k * 2)))
            if k > 0:
                mini3(fr, x + 70, 400, bull, a, k)
                chip(fr, 'ALCISTA' if bull else 'BAJISTA', x + 220, 900, GREEN if bull else RED, size=36, alpha=a * clamp(k * 2))
                text(fr, 'hueco DEBAJO del precio' if bull else 'hueco ARRIBA del precio', 'semi', 28, INK, x + 220, 990, 'c', a * clamp(k * 2))
    if act(t, 'ojo'):
        a = fade(t, S['ojo'][0], S['ojo'][1])
        u = U(t, 'ojo', .45, .95)
        card(fr, 70, 250, 940, 860, 48, alpha=a); eyebrow(fr, 'NO TODOS SE RESPETAN', 300, a * .9)
        Z = P3[:]; Z = gen_candles(95, [(5, 99), (1, 100)], seed=12, vol=.7) + P3 + [[111.5, 112.6, 109.2, 109.6], [109.6, 110.0, 105.0, 105.4], [105.4, 105.9, 101.0, 101.4], [101.4, 102.0, 97.6, 98.2], [98.2, 99.0, 95.6, 96.4]]
        ZC = Chart(110, 330, 760, 700, 93, 115, nvis=len(Z) + 1); n0 = len(Z) - 5
        tau = lerp(n0, len(Z), eo(u)); 
        ZC.zone(fr, 103, 105.5, ZC.px(n0 - 3) - 18, ZC.x + ZC.w, BLUE, .18 * a, None, a)
        ZC.draw(fr, Z, tau, alpha=a); chip(fr, 'FVG', ZC.x + 60, ZC.py(104.25), BLUE, size=26, alpha=a)
        k = U(t, 'ojo', 0, .12)
        if k > 0: chip(fr, 'NO ES SEÑAL', 330, 1060, RED, size=40, alpha=a, scale=lerp(1.5, 1, back(k)))
        k2 = U(t, 'ojo', .25, .35)
        if k2 > 0: chip(fr, 'ES UNA ZONA', 750, 1060, BLUE, size=34, alpha=a, scale=lerp(1.5, 1, back(k2)))
        if u > .75: stamp(fr, '✕', (u - .75) * 4, ZC.px(len(Z) - 2), ZC.py(103), 200, RED, alpha=a)
    if act(t, 'filtro'):
        a = fade(t, S['filtro'][0], S['filtro'][1])
        card(fr, 70, 280, 940, 800, 48, alpha=a); eyebrow(fr, 'LOS QUE MÁS SENTIDO TIENEN', 360, a)
        items = [('A favor de la tendencia', .25), ('Después de un barrido', .6), ('de liquidez', None)]
        for i, (s_, at) in enumerate(items[:2]):
            k = U(t, 'filtro', at, at + .12); y = 520 + i * 230
            card(fr, 130, y - 80, 820, 170, 34, (246, 246, 248), a * clamp(k * 3), scale=lerp(.85, 1, back(k)), shadow=0)
            if k > 0:
                cv2.circle(fr, (220, int(y + 5)), int(46 * back(k)), GREEN, -1, cv2.LINE_AA)
                text(fr, '✓', 'black', 56, WHITE, 220, y + 26, 'c', a * k)
                text(fr, s_, 'xb', 44, INK, 300, y + (0 if i else 20), 'l', a * k)
                if i: text(fr, 'de liquidez', 'xb', 44, INK, 300, y + 56, 'l', a * k)
        u = U(t, 'filtro', .85)
        if u > 0: text(fr, 'Igual: zona para observar, no orden automática.', 'semi', 30, MUTE, W / 2, 1010, 'c', a * u)
    if act(t, 'journal'):
        lt = t - S['journal'][0]; a = fade(t, S['journal'][0], S['journal'][1])
        card(fr, 70, 280, 940, 800, 48, alpha=a); eyebrow(fr, 'TU JOURNAL · FVG MARCADOS', 350, a)
        rows = [('#1', 'A favor · tras barrido', True), ('#2', 'Contra tendencia', False), ('#3', 'A favor · tras barrido', True), ('#4', 'En rango', False), ('#5', 'A favor · tras barrido', True)]
        for i, (d, s_, ok) in enumerate(rows):
            k = clamp((lt - .5 - i * .35) / .2); y = 420 + i * 110
            if k <= 0: continue
            rrect(fr, 120, y, 840, 90, 22, (232, 247, 238) if ok else (254, 238, 238), a * k)
            text(fr, d, 'mono', 28, MUTE, 160, y + 56, 'l', a * k); text(fr, s_, 'xb', 36, INK, 250, y + 58, 'l', a * k)
            chip(fr, 'SE RESPETÓ' if ok else 'NO', 860, y + 45, GREEN if ok else RED, size=24, alpha=a * k)
        u = U(t, 'journal', .7)
        if u > 0: chip(fr, 'Tus datos > opiniones', W / 2, 1010, INK, size=34, alpha=a, scale=lerp(1.3, 1, back(u * 3)))
    if act(t, 'cta', 2):
        lt = t - S['cta'][0]; a = clamp(lt / .25)
        stamp(fr, 'Mañana', lt, W / 2, 470, 110, MUTE, alpha=a)
        u = clamp((lt - .3) / .3)
        if u > 0: chip(fr, 'ORDER BLOCK', W / 2, 660, INK, size=84, fname='black', alpha=a, scale=lerp(1.6, 1, back(u)))
        u2 = U(t, 'cta', .45)
        if u2 > 0: chip(fr, 'Síguenos  @caelumjournal', W / 2, 860, BLUE, size=40, alpha=a, scale=lerp(1.3, 1, back(u2 * 3)))
        text(fr, 'Información general, no asesoría financiera.', 'med', 26, MUTE, W / 2, 1000, 'c', a * .9)

cam = Cam()
z0 = (GC.px(i3 + 1), GC.py(104.5))
cam.key(0, 1.0); cam.key(1.2, 1.0, *z0); cam.key(3.6, 1.35, *z0); cam.key(S['nombre'][0], 1.0)
cam.key(S['mechas'][0], 1.0); cam.key(S['espacio'][1], 1.08, W / 2, DG.py(104.25)); cam.key(S['porque'][0] + .3, 1.0)
cam.key(S['regresa'][0], 1.0); cam.key(S['regresa'][1], 1.1, GC.px(i3 + 6), GC.py(106))
cam.key(S['tipos'][0], 1.0)
for sid in S: cam.punch(S[sid][0], .05)
v0, v1 = S['velas']; vd = v1 - v0
for f in (.0, .2, .78): cam.punch(v0 + f * vd, .05)
cam.shake(v0 + .22 * vd, 14)
cam.punch(S['nombre'][0] + .55 * 2.2, .08); cam.shake(S['nombre'][0] + .1, 12)
e0, e1 = S['espacio']; cam.punch(e0 + .85 * (e1 - e0), .08)
o0, o1 = S['ojo']; cam.shake(o0 + .87 * (o1 - o0), 18); cam.punch(o0 + .05, .06)
def sfx():
    ev = []
    for sid in S: ev.append(('whoosh', S[sid][0] - .05, .8))
    ev += [('boom', 1.25, .6), ('pop', 1.4, 1), ('boom', S['nombre'][0] + .05, .9), ('boom', S['nombre'][0] + .15 + .55 * 2.0, .7)]
    for f in (.0, .2, .78): ev.append(('pop', v0 + f * vd, 1))
    ev.append(('boom', v0 + .22 * vd, .5))
    m0, m1 = S['mechas']; ev += [('whooshd', m0 + .05 * (m1 - m0), 1), ('whooshd', m0 + .55 * (m1 - m0), 1)]
    ev += [('riser', e0 + .85 * (e1 - e0), .8), ('boom', e0 + .85 * (e1 - e0), .9), ('ding', S['regresa'][0] + .7 * (S['regresa'][1] - S['regresa'][0]), .7)]
    ev += [('pop', S['tipos'][0], 1), ('pop', S['tipos'][0] + .5 * (S['tipos'][1] - S['tipos'][0]), 1)]
    ev += [('pop', o0 + .02, 1), ('pop', o0 + .25 * (o1 - o0), 1), ('boom', o0 + .87 * (o1 - o0), .9)]
    f0, f1 = S['filtro']; ev += [('ding', f0 + .25 * (f1 - f0), .6), ('ding', f0 + .6 * (f1 - f0), .6)]
    for i in range(5): ev.append(('pop', S['journal'][0] + .5 + i * .35, .6))
    ev += [('boom', S['cta'][0] + .3, .7)]
    return ev
if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        render('FVG', T, scene, cam, pages, 'fr/fvg', frames=[float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == 'audio':
        audio5.mix2('FVG', sfx(), drop=S['nombre'][0], breaks=[(S['porque'][0], S['porque'][0] + 1.0)])
    else:
        render('FVG', T, scene, cam, pages, 'fvg_v.mp4')
