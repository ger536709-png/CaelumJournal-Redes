import sys
from lib6 import *
import lib6, audio5
NAME = 'DIVISAS'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre1', 12, 1.0846, 1), ('pre2', 12, 1.0838, 1), ('pre3', 12, 1.0844, 1), ('hook', 6, 1.0841, 1), ('par', 10, 1.0846, .8),
     ('c0', 2, 1.0838, .6), ('c1', 10, 1.0856, 1.1), ('pip', 10, 1.0852, .8), ('lote', 10, 1.0847, .8), ('e0', 3, 1.0850, .5),
     ('e1', 12, 1.0870, 1.1), ('ojo', 8, 1.0866, .9), ('may', 10, 1.0874, 1), ('x', 24, 1.0868, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(1.0840, [(c, p, v) for _, c, p, v in K], seed=11, sig=.000032, tf=5, t0='06:00', dec=5)
P = Platform(S, 'EURUSD', 'Euro / Dólar', '5m')
iB, iE = E['c0'] - 1, E['e0'] - 1
P.tau_k = [(0, 36), (a_('hook', 1), E['hook']), (a_('par', 1), E['par']), (a_('compra', .2), E['c0']), (a_('compra', 1), E['c1']),
           (a_('pip', 1), E['pip']), (a_('lote', 1), E['lote']), (a_('ejemplo', .15), E['e0']), (a_('ejemplo', .8), E['e1']),
           (a_('ojo', 1), E['ojo']), (a_('mayores', 1), E['may']), (T, E['x'])]
P.nvis_k = [(0, 46)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)

def pair_card(fr, a, t, t0):
    if a <= 0: return
    glass(fr, 70, 470, 940, 640, 36, a)
    k1 = clamp((t - t0 - .2) / .3) * a; k2 = clamp((t - t0 - 1.2) / .3) * a; k3 = clamp((t - t0 - 3.2) / .3) * a
    text(fr, 'EUR', 'black', 150, BLUE, 330, 720, 'c', k1); text(fr, '/', 'black', 130, DIM, W / 2, 715, 'c', k1)
    text(fr, 'USD', 'black', 150, GOLD, 750, 720, 'c', k2 if k2 > 0 else k1 * .25)
    pill(fr, 'BASE', 330, 800, BLUE, WHITE, 30, k1, 'black'); pill(fr, 'COTIZADA', 750, 800, GOLD, INK, 30, k2, 'black')
    text(fr, '1.0850', 'black', 96, TXT, W / 2, 970, 'c', k3)
    text(fr, '1 euro = 1.085 dólares', 'bold', 36, MUTE, W / 2, 1050, 'c', k3)

def pip_card(fr, a, t, t0, d):
    if a <= 0: return
    glass(fr, 70, 470, 940, 640, 36, a)
    k1 = clamp((t - t0 - .2) / .3) * a
    x = W / 2 - twidth('1.0851', 'black', 140) / 2
    text(fr, '1.085', 'black', 140, TXT, x, 690, 'l', k1); xw = twidth('1.085', 'black', 140)
    rrect(fr, x + xw + 4, 560, twidth('1', 'black', 140) + 16, 160, 18, BLUE, k1 * .9)
    text(fr, '1', 'black', 140, WHITE, x + xw + 12, 690, 'l', k1)
    text(fr, '4º decimal = 1 pip = 0.0001', 'bold', 40, BLUE, W / 2, 790, 'c', k1)
    k2 = clamp((t - t0 - d * .6) / .3) * a
    text(fr, 'USD/JPY  154.3', 'black', 72, TXT, W / 2 - 40, 940, 'c', k2)
    xx = W / 2 - 40 + twidth('USD/JPY  154.3', 'black', 72) / 2
    rrect(fr, xx + 2, 875, twidth('2', 'black', 72) + 12, 86, 12, GOLD, k2); text(fr, '2', 'black', 72, INK, xx + 8, 940, 'l', k2)
    text(fr, 'con yen: 2º decimal = 0.01', 'bold', 36, GOLD, W / 2, 1030, 'c', k2)

def scene(fr, t):
    cards = max(fade(t, a_('hook', .25), a_('hook', 1) + .1, .35), fade(t, a_('par', 0), a_('par', 1) + .1, .35),
                fade(t, a_('pip', 0), a_('lote', 1) + .1, .35), fade(t, a_('ojo', 0), a_('mayores', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    P.draw(fr, t, extra=(1.0848, 1.0872) if t > a_('ejemplo', 0) - .5 and t < a_('ejemplo', 1) else ())
    k = fade(t, a_('compra', .15), a_('compra', 1) + .1)
    P.marker(fr, iB, S.c[iB][2], 'COMPRA EUR', UP, k, below=True)
    if t > a_('compra', .25): P.measure(fr, iB, S.c[iB][3], P.tau_now - .5, P.last[3], k, mult=10000, dec=1, unit='pips')
    for j, (s, col) in enumerate((('€ sube → ganas', UP), ('€ baja → ganas si vendiste', DN))):
        pill(fr, s, W / 2, 430 + j * 70, col, WHITE, 30, fade(t, a_('compra', .45 + j * .25), a_('compra', 1) + .1, .2), 'black')
    k = fade(t, a_('ejemplo', .1), a_('ejemplo', 1) + .1)
    P.hline(fr, 1.0850, (200, 200, 205), 'ENTRADA 1 LOTE', k, x0=P.X(iE) - P.sp / 2)
    if t > a_('ejemplo', .18): P.measure(fr, iE + 1, 1.0850, P.tau_now - .5, P.last[3], k, mult=10000, dec=1, unit='pips')
    eq_card(fr, [('20 pips × $10', TXT, 52, 1), ('= +$200', UP, 96, clamp((t - a_('ejemplo', .82)) / .15))], fade(t, a_('ejemplo', .75), a_('ejemplo', 1) + .1), y=820)
    dim(fr, cards)
    stat_card(fr, '$9.6 billones', 'se operan en divisas cada día', UP, fade(t, a_('hook', .25), a_('hook', 1) + .1), y=560, scale=.72,
              src='BIS, encuesta trienal, abril 2025')
    pair_card(fr, fade(t, a_('par', 0), a_('par', 1) + .1), t, a_('par', 0))
    pip_card(fr, fade(t, a_('pip', 0), a_('pip', 1) + .1), t, a_('pip', 0), L.S['pip'][1] - L.S['pip'][0])
    d = L.S['lote'][1] - L.S['lote'][0]
    rows_card(fr, fade(t, a_('lote', 0), a_('lote', 1) + .1), t, a_('lote', 0) + d * .25, 'VALOR DEL PIP EN EUR/USD',
              [('Estándar · 1.00 · 100,000 u.', '$10', UP), ('Mini · 0.10 · 10,000 u.', '$1', UP), ('Micro · 0.01 · 1,000 u.', '$0.10', UP)],
              y=500, rh=130, stagger=d * .22)
    two_col(fr, fade(t, a_('ojo', 0), a_('ojo', 1) + .1), t, a_('ojo', .1), ('EUR/USD', ['USD 2ª moneda', '$10 fijo', 'por pip']),
            ('USD/JPY', ['JPY 2ª moneda', 'el valor cambia', 'con el tipo de cambio']), y=500, lc=UP, rc=DN)
    dm = L.S['mayores'][1] - L.S['mayores'][0]
    rows_card(fr, fade(t, a_('mayores', 0), a_('mayores', 1) + .1), t, a_('mayores', 0), 'PARES MAYORES',
              [('EUR/USD', 'euro', BLUE), ('GBP/USD', 'libra', BLUE), ('USD/JPY', 'yen', BLUE)], y=420, rh=112, stagger=.35)
    pill(fr, 'Más movimiento: Londres + Nueva York abiertos', W / 2, 960, UP, WHITE, 30, fade(t, a_('mayores', .6), a_('mayores', 1) + .1), 'black')
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Mismo riesgo,', TXT, 66, 1), ('distinto instrumento', TXT, 66, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)

def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('boom', a_('hook', .3), .8), ('pop', a_('par', 0) + .2, .8), ('pop', a_('par', 0) + 1.2, .8), ('pop', a_('compra', .15), 1),
           ('pop', a_('pip', 0) + .2, .8), ('ding', a_('ejemplo', .82), .8), ('pop', a_('mayores', .6), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Cómo funcionan las divisas'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l4', frames=[float(x) for x in sys.argv[2:]], num=4, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('par', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l4_v.mp4', num=4, title=TITLE)
        mux('l4_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L04_divisas.mp4')
