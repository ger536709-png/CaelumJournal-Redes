import sys
from lib6 import *
import lib6, audio5
NAME = 'SOPRES'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 6, 4199, 1), ('a', 10, 4191.0, 1), ('b', 9, 4208.0, 1), ('c', 9, 4190.4, 1), ('d', 8, 4209.4, 1), ('fb', 2, 4207, 1),
     ('e', 9, 4191.4, 1), ('f', 10, 4205, 1), ('br', 6, 4214, 1.1), ('rt', 6, 4210.8, .8), ('x', 16, 4219, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=52, sig=.55, tf=5, t0='06:00')
nb = E['f'] * 5 + 1
S.m[:nb] = np.clip(S.m[:nb], 4190.0, 4210.0)
iF = E['fb'] - 1; o = S.m[iF * 5]
S.m[iF * 5:(iF + 1) * 5 + 1] = np.interp(np.linspace(0, 1, 6), [0, .3, .5, .8, 1], [o, 4210.8, 4212.6, 4208.5, 4207.0])
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
iRT = int(np.argmin(S.c[E['br']:E['rt'] + 2, 2])) + E['br']
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, E['f']), (a_('rompe', 0), E['f']), (a_('rompe', .9), E['rt']), (a_('falsa', 0), E['rt']), (a_('uso', 1), E['rt'] + 3), (T, E['x'])]
P.nvis_k = [(0, 62)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
lows = [E['a'] - 1, E['c'] - 1, E['e'] - 1]
def lowi(k): j = int(np.argmin(S.c[max(0, k - 4):k + 3, 2])) + max(0, k - 4); return j
LI = [lowi(k) for k in lows]
def scene(fr, t):
    P.draw(fr, t, extra=(4186, 4216))
    ks = fade(t, a_('sop', .1), a_('uso', 1) + .1)
    P.zone(fr, 4190, 4192, 0, None, UP, ks, 'SOPORTE' if t < a_('rompe', 0) else None, .18)
    kr = fade(t, a_('res', .1), a_('rompe', .5))
    P.zone(fr, 4208.5, 4210, 0, None, DN, kr, 'RESISTENCIA', .18)
    kz = fade(t, a_('zona', .2), a_('zona', 1) + .1)
    for j in LI: P.marker(fr, j, S.c[j][2], fmt(S.c[j][2], 1), GOLD, kz, below=True, scale=.85)
    kroll = fade(t, a_('rompe', .5), a_('falsa', 0) + .1)
    P.zone(fr, 4208.5, 4210, E['f'], None, UP, kroll, None, .22)
    if P.tau_now > iRT + 1: pill(fr, 'CAMBIO DE ROL', P.X(iRT), P.Y(4208.5) + 60, UP, WHITE, 26, kroll, 'black')
    kf = fade(t, a_('falsa', .1), a_('falsa', 1) + .1)
    if kf > 0:
        c = S.c[iF]; P.zone(fr, max(c[0], c[3]), c[1] + .2, iF, iF, GOLD, kf, None, .3)
        pill(fr, 'RUPTURA FALSA', P.X(iF), P.Y(c[1]) - 44, GOLD, INK, 26, kf, 'black')
        pill(fr, 'solo mecha · cierra dentro', P.X(iF), P.Y(c[1]) - 96, (50, 50, 58), WHITE, 22, kf * clamp((t - a_('falsa', .4)) / .2), 'xb')
    ku = fade(t, a_('uso', .05), a_('promo', 0) + .1)
    j = LI[2]
    P.position(fr, 'long', j + 1, 4193, 4188.5, 4207.5, ku, i1=j + 12, grow=U(t, 'uso', .05, .45))
    cards = max(fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .1), 'ORO · 5 MINUTOS',
              [('Toques en la zona baja', '3', BLUE), ('Soporte', '4,190 – 4,192', UP), ('Resistencia', '4,210', DN)], y=470, rh=140, stagger=de * .25)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Tendencia y', TXT, 70, 1), ('estructura', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('sop', .1), .8), ('pop', a_('res', .1), .8), ('ding', a_('zona', .2), .6), ('boom', a_('rompe', .5), .7),
           ('pop', a_('falsa', .1), .8), ('ding', a_('ejemplo', .6), .7), ('pop', a_('uso', .05), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Soporte y resistencia'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l10', frames=[float(x) for x in sys.argv[2:]], num=10, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('sop', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l10_v.mp4', num=10, title=TITLE)
        mux('l10_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L10_soporte_resistencia.mp4')
