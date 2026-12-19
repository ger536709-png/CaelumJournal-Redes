import sys
from lib6 import *
import lib6, audio5
NAME = 'ORDENES'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
# precio: rango en 4,200 → baja a 4,190 (llena la compra límite) → sube y rompe 4,210 (activa la compra stop)
K = [('pre1', 14, 4206, 1), ('pre2', 14, 4196, 1), ('pre3', 12, 4202, 1), ('hook', 4, 4200, .6), ('m', 3, 4201.5, 1.2),
     ('l0', 8, 4194, .9), ('l1', 3, 4189.6, .8), ('l2', 5, 4196, .9), ('s0', 6, 4207, 1), ('s1', 4, 4213.5, 1.3), ('x', 30, 4210, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=31, sig=.6, tf=5, t0='06:00')
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
iM = E['hook']; iL = int(np.argmin(S.c[E['m']:E['l2'], 2])) + E['m']
iS = next(i for i in range(E['l2'], S.N) if S.c[i][1] >= 4210)
P.tau_k = [(0, 36), (a_('hook', 1), E['hook']), (a_('mercado', .2), E['hook']), (a_('mercado', .6), E['m']), (a_('limite', .3), E['m']),
           (a_('limite2', .9), E['l2']), (a_('stop', .3), E['l2']), (a_('stop2', .7), E['s1']), (a_('bracket', 0), E['s1']), (T, E['x'])]
P.nvis_k = [(0, 46)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4188, 4212) + ((4203, 4223) if t > a_('bracket', 0) - .3 else ()))
    tn = P.tau_now
    # mercado
    km = fade(t, a_('mercado', .2), a_('mercado', 1) + .1)
    if tn > iM: P.marker(fr, iM, S.c[iM][2], 'MERCADO', BLUE, km, below=True)
    pill(fr, 'deslizamiento', P.X(iM) - 40, P.Y(S.c[iM][1]) - 50, DN, WHITE, 24, fade(t, a_('mercado', .7), a_('mercado', 1) + .1), 'black')
    # límite
    kl = fade(t, a_('limite', .2), a_('limite2', 1) + .1)
    P.hline(fr, 4190, UP, None if tn > iL + .8 else 'COMPRA LÍMITE', kl)
    P.hline(fr, 4210, DN, 'VENTA LÍMITE', fade(t, a_('limite', .75), a_('limite2', 1) + .1))
    if tn > iL + .8: P.marker(fr, iL, S.c[iL][2], 'LLENADA 4,190', UP, kl, below=True)
    # stop
    ks = fade(t, a_('stop', .1), a_('stop2', 1) + .1)
    P.hline(fr, 4210, GOLD, None if tn > iS + .5 else 'COMPRA STOP', ks)
    P.hline(fr, 4190, (200, 120, 40), 'VENTA STOP', fade(t, a_('stop', .75), a_('stop2', 1) + .1))
    if tn > iS + .5: P.marker(fr, iS, S.c[iS][1], 'ACTIVADA → MERCADO', GOLD, ks, below=False)
    # bracket
    kb = fade(t, a_('bracket', .1), a_('promo', 0) + .1)
    P.position(fr, 'long', iS, 4210, 4204, 4222, kb, grow=U(t, 'bracket', .1, .5))
    cards = max(fade(t, a_('ejemplo', 0), a_('error', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .12), 'ORO EN 4,200',
              [('Compra límite · debajo', '4,190', UP), ('Compra stop · arriba', '4,210', UP), ('Venta límite · arriba', '4,210', DN), ('Venta stop · debajo', '4,190', DN)],
              y=420, rh=130, stagger=de * .19)
    eq_card(fr, [('ERROR TÍPICO', DN, 32, 1), ('Precio: 4,200', TXT, 52, 1), ('Compra límite en 4,210 ✗', DN, 52, clamp((t - a_('error', .2)) / .2)),
                 ('se ejecuta al instante o se rechaza', MUTE, 36, clamp((t - a_('error', .45)) / .2))],
            fade(t, a_('error', 0), a_('error', 1) + .1), y=500)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Dónde poner el', TXT, 64, 1), ('stop y el objetivo', TXT, 64, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('mercado', .2), .8), ('boom', a_('mercado', .7), .6), ('pop', a_('limite', .2), .8), ('ding', a_('limite2', .6), .7),
           ('pop', a_('stop', .1), .8), ('ding', a_('stop2', .4), .7), ('boom', a_('error', .2), .7), ('pop', a_('bracket', .1), .8),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Tipos de órdenes'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l8', frames=[float(x) for x in sys.argv[2:]], num=8, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('mercado', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l8_v.mp4', num=8, title=TITLE)
        mux('l8_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L08_tipos_de_ordenes.mp4')
