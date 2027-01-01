import sys, copy
from lib6 import *
import lib6, audio5
NAME = 'CORREL'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
D = Series(97.80, [(10, 98.15, 1), (6, 97.95, .8), (10, 98.55, 1), (6, 98.30, .8), (10, 98.95, 1.1), (6, 98.80, .8)], seed=221, sig=.012, tf=60, t0='00:00', dec=2)
def derived(f, dec, seed, noise):
    X = copy.copy(D); r = np.random.default_rng(seed)
    X.m = f(D.m) + np.cumsum(r.normal(0, noise, len(D.m))) * .35; X.dec = dec
    X.c = np.array([[X.m[i * 60], X.m[i * 60:(i + 1) * 60 + 1].max(), X.m[i * 60:(i + 1) * 60 + 1].min(), X.m[(i + 1) * 60]] for i in range(X.N)])
    return X
EU = derived(lambda m: 1.1700 * (97.80 / m) ** 1.74, 4, 5, .00004)
GO = derived(lambda m: 4200 - (m - 97.80) * 55, 1, 9, .35)
PD = Platform(D, 'DXY', 'Índice dólar', '1h', y=236, h=540, compact=True)
PE = Platform(EU, 'EURUSD', 'Euro / Dólar', '1h', y=800, h=540, compact=True)
PG = Platform(GO, 'XAUUSD', 'Oro / Dólar', '1h', y=800, h=540, compact=True)
for P_ in (PD, PE, PG):
    P_.tau_k = [(0, 14), (a_('neg', .05), 14), (a_('oro', .9), 46), (T, 46)]; P_.nvis_k = [(0, 48)]; P_.view_k = [(0, 47)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def tag(fr, P_, s, col, a):
    pill(fr, s, P_.px0 + 16, P_.py0 + 26, col, WHITE, 24, a, 'black', 'l', 16)
def scene(fr, t):
    PD.draw(fr, t)
    Pb = PG if t >= a_('oro', 0) else PE
    Pb.draw(fr, t)
    kt = fade(t, a_('neg', .1), a_('riesgo', 0))
    tag(fr, PD, 'DÓLAR SUBE', UP, kt)
    tag(fr, Pb, 'ORO BAJA (casi siempre)' if Pb is PG else 'EUR/USD BAJA', DN, kt)
    cards = max(fade(t, a_('hook', 0), a_('pos', 1) + .1, .35), fade(t, a_('riesgo', 0), T + 1, .35))
    dim(fr, cards)
    two_col(fr, fade(t, a_('hook', .05), a_('hook', 1) + .1), t, a_('hook', .05), ('TRADE 1', ['Compra oro', '1% de riesgo']),
            ('TRADE 2', ['Compra EUR/USD', '1% de riesgo']), y=520, lc=GOLD, rc=BLUE)
    eq_card(fr, [('CORRELACIÓN', MUTE, 30, 1), ('−1   ·   0   ·   +1', TXT, 70, 1), ('al revés · sin relación · igual', BLUE, 36, clamp((t - a_('que', .5)) / .2))],
            fade(t, a_('que', 0), a_('que', 1) + .1), y=520)
    dp = L.S['pos'][1] - L.S['pos'][0]
    rows_card(fr, fade(t, a_('pos', 0), a_('pos', 1) + .1), t, a_('pos', 0), 'CERCA DE +1 · SE MUEVEN IGUAL',
              [('Nasdaq 100', 'sube', UP), ('S&P 500', 'sube', UP)], y=500, rh=140, stagger=dp * .25)
    dr = L.S['riesgo'][1] - L.S['riesgo'][0]
    rows_card(fr, fade(t, a_('riesgo', 0), a_('riesgo', 1) + .1), t, a_('riesgo', 0), 'SI EL DÓLAR SUBE',
              [('Compra oro', '−1%', DN), ('Compra EUR/USD', '−1%', DN), ('Misma idea', '−2%', DN)], y=470, rh=130, stagger=dr * .22, hl=(2,))
    eq_card(fr, [('LA CORRELACIÓN', MUTE, 30, 1), ('Cambia con', TXT, 66, 1), ('el tiempo', TXT, 66, 1), ('se mide, no se supone', GOLD, 38, clamp((t - a_('cambia', .4)) / .2))],
            fade(t, a_('cambia', 0), a_('cambia', 1) + .1), y=500)
    eq_card(fr, [('LA REGLA', MUTE, 30, 1), ('Riesgo por idea,', TXT, 66, 1), ('no por gráfico', TXT, 66, 1)],
            fade(t, a_('regla', 0), a_('regla', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Temporalidades', TXT, 62, 1), ('de arriba hacia abajo', TXT, 50, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .1), .7), ('pop', a_('hook', .3), .7), ('boom', a_('hook', .8), .6), ('pop', a_('que', .5), .6), ('pop', a_('pos', .3), .6), ('pop', a_('pos', .55), .6),
           ('ding', a_('neg', .2), .6), ('ding', a_('oro', .2), .6), ('pop', a_('riesgo', .3), .6), ('pop', a_('riesgo', .5), .6), ('boom', a_('riesgo', .75), .7),
           ('ding', a_('regla', .2), .7), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Correlación entre instrumentos'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l22', frames=[float(x) for x in sys.argv[2:]], num=22, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l22_v.mp4', num=22, title=TITLE)
        mux('l22_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L22_correlacion.mp4')
