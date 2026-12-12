# Remaster de FOMO (p1) con el motor v5: misma historia, + voz, subtítulos, cámara, música, sin logo de fondo
import sys, json, functools
sys.path.insert(0, '/home/claude/work')
import vids, p1
import lib5 as L
from lib5 import clamp, ss, back, lerp, W, H
import audio5
tl = json.load(open('tl_FOMO.json')); T = tl['T']; SEG = tl['segs']; S = {s['id']: (s['t0'], s['t1']) for s in SEG}
pages = L.build_words(SEG)
# --- parches: sin blobs, sin tarjetas de texto viejas, sin cámara/marca vieja ---
p1.base = functools.partial(vids.base, blobs=False)
noop = lambda *a, **k: None
p1.pill = noop; p1.hook2 = noop; p1.closing2 = noop
p1.finish = lambda fr, *a, **k: fr
# --- mapa de tiempo voz -> animación original ---
KN = [(0.0, 0.0)]
for s in SEG:
    a, b = s['orig']; KN += [(s['t0'], a), (s['t1'], b)]
KN += [(T, SEG[-1]['orig'][1] + .3)]
def warp(t):
    for (t0, o0), (t1, o1) in zip(KN, KN[1:]):
        if t0 <= t <= t1: return lerp(o0, o1, (t - t0) / max(t1 - t0, 1e-6))
    return KN[-1][1]
def U(t, sid, a=0., b=1.):
    t0, t1 = S[sid]; d = t1 - t0; return clamp((t - (t0 + a * d)) / max((b - a) * d, 1e-3))
def scene(fr, t):
    to = warp(t)
    fr[:] = p1.v(to, int(to * 30))
    if t < S['llega'][0] + .3:
        a = clamp(t / .2) * (1 - ss((t - S['llega'][0]) / .3))
        L.chip(fr, 'FOMO · PSICOTRADING 01', W / 2, 300, L.INK, size=30, fname='mono', alpha=a, scale=lerp(1.4, 1, back(t / .3)))
    # cierre: regla + CTA sobre la escena
    if t >= S['regla'][0] - .1:
        lt = t - S['regla'][0]; a = clamp(lt / .25)
        Y = 600
        L.card(fr, 70, 160 + Y, 940, 700, 48, alpha=a)
        L.eyebrow(fr, 'LA REGLA · FOMO', 240 + Y, a)
        L.stamp(fr, 'NO LO', lt, W / 2, 380 + Y, 150, L.INK, alpha=a)
        L.stamp(fr, 'PERSIGAS', lt - .12, W / 2, 540 + Y, 150, L.RED, alpha=a)
        u = U(t, 'cta', 0, .25)
        if u > 0: L.chip(fr, 'Comenta "TREN"', W / 2, 700 + Y, L.BLUE, size=46, fname='black', alpha=a, scale=lerp(1.5, 1, back(u)))
        u2 = U(t, 'cta', .55, .7)
        if u2 > 0: L.chip(fr, 'Síguenos  @caelumjournal', W / 2, 790 + Y, L.INK, size=32, alpha=a, scale=lerp(1.3, 1, back(u2)))
def inv(o):  # tiempo de voz para un tiempo original
    for (t0, o0), (t1, o1) in zip(KN, KN[1:]):
        if o0 <= o <= o1 and o1 > o0: return t0 + (o - o0) / (o1 - o0) * (t1 - t0)
    return 0
cam = L.Cam()
cam.key(0, 1.0, W / 2, 1150); cam.key(S['regla'][0], 1.06, W / 2, 1150); cam.key(S['regla'][0] + .4, 1.0, W / 2, 1150)
for sid in S: cam.punch(S[sid][0], .045)
t_fall = inv(8.95); cam.shake(t_fall, 18); cam.punch(t_fall, .07)
t_go = inv(6.25); cam.punch(t_go, .06)
t_in = inv(17.0)
CAP_Y = 640
def captions(fr, pages_, t, **k): L.__dict__['_cap'](fr, pages_, t, y=CAP_Y)
L._cap = L.captions; L.captions = captions
def sfx():
    ev = [('whoosh', S[sid][0] - .05, .8) for sid in S]
    ev += [('pop', t_go, 1), ('boom', t_fall, .8), ('ding', t_in, .8), ('boom', S['regla'][0] + .1, .6), ('pop', S['cta'][0] + .1, 1)]
    ev += [('whooshd', inv(7.0), 1), ('whooshd', inv(18.8), 1)]
    return ev
if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        L.render('FOMO', T, scene, cam, pages, 'fr/fomo', frames=[float(x) for x in sys.argv[2:]])
    elif sys.argv[1] == 'audio':
        audio5.mix2('FOMO', sfx(), drop=S['llega'][0])
    else:
        L.render('FOMO', T, scene, cam, pages, 'fomo_v.mp4')
