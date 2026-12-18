import sys
from lib6 import *
import lib6, audio5
NAME = 'INSTRUM'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
def mk(start, keys, seed, sig, dec, sym, desc, x=36, y=250, w=1008, h=990, compact=False):
    E = {}; n = 0
    for k, c, *_ in keys: n += c; E[k] = n
    S = Series(start, [(c, p, v) for _, c, p, v in keys], seed=seed, sig=sig, tf=5, t0='07:00', dec=dec)
    return Platform(S, sym, desc, '5m', x=x, y=y, w=w, h=h, compact=compact), S, E
# gráficos pequeños del gancho
PX, SX, _ = mk(4200, [('a', 30, 4204, 1), ('b', 10, 4199, 1.2)], 3, .6, 2, 'XAUUSD', 'Oro', y=250, h=330, compact=True)
PN, SN, _ = mk(21500, [('a', 30, 21515, 1), ('b', 10, 21495, 1.2)], 4, 2.6, 2, 'NQ', 'Nasdaq-100 fut.', y=600, h=330, compact=True)
PE, SE, _ = mk(1.0850, [('a', 30, 1.0858, 1), ('b', 10, 1.0838, 1.2)], 5, .000032, 5, 'EURUSD', 'Euro / Dólar', y=950, h=330, compact=True)
for P_ in (PX, PN, PE): P_.tau_k = [(0, 26), (a_('hook', .6), 40)]; P_.nvis_k = [(0, 40)]
# gráficos grandes por instrumento (posición corta para variar: entrada, stop arriba)
GE, GSE, EE = mk(1.0860, [('p', 30, 1.0856, 1), ('e', 3, 1.0850, .5), ('m', 14, 1.0838, 1), ('x', 20, 1.0842, 1)], 15, .000032, 5, 'EURUSD', 'Euro / Dólar', h=640)
GX, GSX, EX = mk(4196, [('p', 30, 4203, 1), ('e', 3, 4200, .5), ('m', 14, 4196, 1), ('x', 20, 4198, 1)], 16, .6, 2, 'XAUUSD', 'Oro / Dólar', h=640)
GN, GSN, EN = mk(21480, [('p', 30, 21510, 1), ('e', 3, 21500, .5), ('m', 14, 21488, 1), ('x', 20, 21490, 1)], 17, 2.4, 2, 'MNQ', 'Micro Nasdaq-100 fut.', h=640)
for G_, E_, sid in ((GE, EE, 'eur'), (GX, EX, 'oro'), (GN, EN, 'nq')):
    G_.tau_k = [(0, 30), (a_(sid, 0), 30), (a_(sid, .2), E_['e']), (a_(sid, 1), E_['m']), (T, E_['x'])]; G_.nvis_k = [(0, 40)]
POS = {'eur': (GE, EE, 1.0850, 1.0870, 1.0810, '0.50 lotes'), 'oro': (GX, EX, 4200, 4205, 4190, '0.20 lotes'),
       'nq': (GN, EN, 21500, 21525, 21450, '2 MNQ')}
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.05); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    kh = fade(t, -1, a_('hook', 1) + .1)
    if kh > 0:
        for P_, txt in ((PX, '−$5'), (PN, '−20 pts'), (PE, '−20 pips')):
            P_.draw(fr, t, alpha=kh)
            pill(fr, txt, P_.x + 600, P_.y + 44, DN, WHITE, 30, kh * fade(t, a_('hook', .1), 99), 'black')
        pill(fr, '¿Cuál te costó más?', W / 2, 1240, (40, 40, 48), WHITE, 34, kh * fade(t, a_('hook', .6), 99), 'black')
        return
    cur = None
    for sid in ('eur', 'oro', 'nq'):
        if a_(sid, 0) - .3 <= t < a_(sid, 1) + .1: cur = sid
    if cur is None and t < a_('eur', 0): G = GX
    elif cur is None: G = GN if t >= a_('nq', 1) else GX
    else: G = POS[cur][0]
    if cur:
        G_, E_, en, sl, tp, q = POS[cur]
        G_.draw(fr, t, extra=(sl, tp))
        k = fade(t, a_(cur, .15), a_(cur, 1) + .1)
        G_.position(fr, 'short', E_['e'], en, sl, tp, k, grow=U(t, cur, .15, .35), qty_label=q if t > a_(cur, .75) else None)
    else:
        G.draw(fr, t)
    cards = max(fade(t, a_('regla', 0), a_('meta', 1) + .1, .35), fade(t, a_('mismo', 0), T + 1, .35))
    dim(fr, cards)
    eq_card(fr, [('RIESGO $ =', MUTE, 40, 1), ('distancia al stop', TXT, 56, clamp((t - a_('regla', .35)) / .2)),
                 ('× valor del punto', TXT, 56, clamp((t - a_('regla', .55)) / .2)), ('× tamaño', BLUE, 56, clamp((t - a_('regla', .75)) / .2))],
            fade(t, a_('regla', 0), a_('regla', 1) + .1), y=500)
    stat_card(fr, '$100', 'de riesgo fijo por operación', BLUE, fade(t, a_('meta', 0), a_('meta', 1) + .1), y=560)
    calc = {'eur': [('EUR/USD · stop 20 pips', MUTE, 36, 1), ('1 lote: 20 × $10 = $200', DN, 44, .35), ('0.50 lotes = $100', UP, 64, .7)],
            'oro': [('ORO · stop $5', MUTE, 36, 1), ('1 lote (100 oz): $500', DN, 44, .3), ('0.20 lotes = $100', UP, 64, .65)],
            'nq': [('NASDAQ · stop 25 pts', MUTE, 36, 1), ('1 NQ: 25 × $20 = $500', DN, 44, .25), ('1 MNQ: 25 × $2 = $50', TXT, 44, .45), ('2 MNQ = $100', UP, 64, .7)]}
    for sid, lines in calc.items():
        ka = fade(t, a_(sid, .2), a_(sid, 1) + .1)
        eq_card(fr, [(s, c, z, clamp((t - a_(sid, st)) / .15) if st < 1 else 1) for s, c, z, st in lines], ka, y=905 if sid != 'nq' else 900)
    dm = L.S['mismo'][1] - L.S['mismo'][0]
    rows_card(fr, fade(t, a_('mismo', 0), a_('mismo', 1) + .1), t, a_('mismo', 0), 'MISMO RIESGO · DISTINTO TAMAÑO',
              [('EUR/USD · 0.50 lotes', '$100', UP), ('Oro · 0.20 lotes', '$100', UP), ('Nasdaq · 2 MNQ', '$100', UP)], y=470, rh=130, stagger=dm * .18)
    two_col(fr, fade(t, a_('error', 0), a_('error', 1) + .1), t, a_('error', .2), ('1 LOTE EUR/USD', ['$10 por pip', 'stop 20 pips', '= $200']),
            ('1 LOTE ORO', ['$100 por $1', 'stop $5', '= $500']), y=500, lc=BLUE, rc=GOLD)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Cómo leer', TXT, 70, 1), ('una vela japonesa', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .1), .8), ('boom', a_('meta', .1), .8), ('ding', a_('eur', .7), .7), ('ding', a_('oro', .65), .7), ('ding', a_('nq', .7), .7),
           ('pop', a_('error', .2), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Mismo riesgo, distinto instrumento'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l5', frames=[float(x) for x in sys.argv[2:]], num=5, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('regla', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l5_v.mp4', num=5, title=TITLE)
        mux('l5_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L05_mismo_riesgo.mp4')
