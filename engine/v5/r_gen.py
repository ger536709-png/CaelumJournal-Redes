# Remaster genérico de videos existentes (pN.py) con el motor v5
import sys, json, functools, importlib
sys.path.insert(0, '/home/claude/work')
import vids
import lib5 as L
from lib5 import clamp, ss, back, lerp, W, H
import audio5
CFG = {
 'GOTAS': dict(mod='p10', out='gotas', chip='GOTAS · PSICOTRADING 10', rule=('MUCHOS DÍAS', 'NORMALES', L.GREEN), kw='GOTA', shakes=[9.7, 11.0]),
 'SUENO': dict(mod='p11', out='sueno', chip='SUEÑO · PSICOTRADING 11', rule=('NO OPERES', 'CANSADO', L.RED), kw='DORMIR', shakes=[9.9, 11.0]),
 'TRAGA': dict(mod='p12', out='tragamonedas', chip='TRAGAMONEDAS · PSICOTRADING 12', rule=('CIERRA Y', 'LEVÁNTATE', L.BLUE), kw='CIERRO', shakes=[10.3]),
 'TAMANO': dict(mod='p2', out='tamano', chip='TAMAÑO · PSICOTRADING 02', rule=('TAMAÑO QUE', 'AGUANTA', L.GREEN), kw='TAMAÑO', shakes=[11.0]),
 'RACHA': dict(mod='p3', out='racha', chip='RACHAS · PSICOTRADING 03', rule=('MISMO', 'RIESGO', L.BLUE), kw='EGO', shakes=[11.7]),
 'SOBREOP': dict(mod='p4', out='sobreoperar', chip='SOBREOPERAR · PSICOTRADING 04', rule=('ESPERA', 'EL BUENO', L.GREEN), kw='PEZ', shakes=[]),
 'JOURNAL': dict(mod='p5', out='journal', chip='JOURNAL · PSICOTRADING 05', rule=('ANÓTALO', 'TODO', L.BLUE), kw='JOURNAL', shakes=[5.8, 8.8, 11.8]),
 'VENGANZA': dict(mod='p6', out='venganza', chip='VENGANZA · PSICOTRADING 06', rule=('ACEPTA', 'Y CIERRA', L.GREEN), kw='CALMA', shakes=[7.6, 8.02, 8.44, 8.86]),
 'COSECHA': dict(mod='p7', out='cosecha', chip='COSECHA · PSICOTRADING 07', rule=('DEJA CRECER', 'TU GANANCIA', L.GREEN), kw='COSECHA', shakes=[9.9]),
 'CARRIL': dict(mod='p8', out='carril', chip='CARRIL · PSICOTRADING 08', rule=('CORRE EN', 'TU CARRIL', L.BLUE), kw='CARRIL', shakes=[9.15]),
 'OLAS': dict(mod='p9', out='olas', chip='OLAS · PSICOTRADING 09', rule=('ESPERA', 'TU OLA', L.BLUE), kw='OLA', shakes=[5.0, 6.6, 8.2, 9.8]),
 'FOMO':  dict(mod='p1', out='fomo', chip='FOMO · PSICOTRADING 01', rule=('NO LO', 'PERSIGAS', L.RED), kw='TREN', shakes=[8.95]),
}
NAME = sys.argv[1]; C = CFG[NAME]
P = importlib.import_module(C['mod'])
tl = json.load(open(f'tl_{NAME}.json')); T = tl['T']; SEG = tl['segs']; S = {s['id']: (s['t0'], s['t1']) for s in SEG}
pages = L.build_words(SEG)
P.base = functools.partial(vids.base, blobs=False)
noop = lambda *a, **k: None
P.pill = noop; P.hook2 = noop; P.closing2 = noop; P.finish = lambda fr, *a, **k: fr
KN = [(0.0, 0.0)]
for s in SEG: a, b = s['orig']; KN += [(s['t0'], a), (s['t1'], b)]
KN += [(T, SEG[-1]['orig'][1] + .3)]
def warp(t):
    for (t0, o0), (t1, o1) in zip(KN, KN[1:]):
        if t0 <= t <= t1: return lerp(o0, o1, (t - t0) / max(t1 - t0, 1e-6))
    return KN[-1][1]
def inv(o):
    for (t0, o0), (t1, o1) in zip(KN, KN[1:]):
        if o0 <= o <= o1 and o1 > o0: return t0 + (o - o0) / (o1 - o0) * (t1 - t0)
    return 0
def U(t, sid, a=0., b=1.):
    t0, t1 = S[sid]; d = t1 - t0; return clamp((t - (t0 + a * d)) / max((b - a) * d, 1e-3))
def scene(fr, t):
    to = warp(t); fr[:] = P.v(to, int(to * 30))
    if t < S['s1'][0] + .3:
        a = clamp(t / .2) * (1 - ss((t - S['s1'][0]) / .3))
        L.chip(fr, C['chip'], W / 2, 300, L.INK, size=30, fname='mono', alpha=a, scale=lerp(1.4, 1, back(t / .3)))
    if t >= S['regla'][0] - .1:
        lt = t - S['regla'][0]; a = clamp(lt / .25); Y = 600; l1, l2, col = C['rule']
        L.card(fr, 70, 160 + Y, 940, 700, 48, alpha=a)
        L.eyebrow(fr, 'LA REGLA', 240 + Y, a)
        L.stamp(fr, l1, lt, W / 2, 380 + Y, 130, L.INK, alpha=a)
        L.stamp(fr, l2, lt - .12, W / 2, 540 + Y, 130, col, alpha=a)
        u = U(t, 'cta', 0, .25)
        if u > 0: L.chip(fr, f'Comenta "{C["kw"]}"', W / 2, 700 + Y, L.BLUE, size=46, fname='black', alpha=a, scale=lerp(1.5, 1, back(u)))
        u2 = U(t, 'cta', .55, .7)
        if u2 > 0: L.chip(fr, 'Síguenos  @caelumjournal', W / 2, 790 + Y, L.INK, size=32, alpha=a, scale=lerp(1.3, 1, back(u2)))
cam = L.Cam()
cam.key(0, 1.0, W / 2, 1150); cam.key(S['regla'][0], 1.06, W / 2, 1150); cam.key(S['regla'][0] + .4, 1.0, W / 2, 1150)
for sid in S: cam.punch(S[sid][0], .045)
for o in C['shakes']: cam.shake(inv(o), 16); cam.punch(inv(o), .06)
_cap = L.captions
L.captions = lambda fr, pg, t, **k: _cap(fr, pg, t, y=640)
def sfx():
    ev = [('whoosh', S[sid][0] - .05, .8) for sid in S]
    ev += [('boom', inv(o), .7) for o in C['shakes']]
    ev += [('ding', SEG[-3]['t0'] + .2, .7), ('boom', S['regla'][0] + .1, .6), ('pop', S['cta'][0] + .1, 1)]
    return ev
if __name__ == '__main__':
    if sys.argv[2] == 'frames':
        L.render(NAME, T, scene, cam, pages, f'fr/{C["out"]}', frames=[float(x) for x in sys.argv[3:]])
    elif sys.argv[2] == 'audio':
        audio5.mix2(NAME, sfx(), drop=S['s1'][0])
    else:
        L.render(NAME, T, scene, cam, pages, f'{C["out"]}_v.mp4')
