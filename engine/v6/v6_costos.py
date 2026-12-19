import sys
from lib6 import *
import lib6, audio5
NAME = 'COSTOS'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre1', 14, 1.0862, 1), ('pre2', 14, 1.0846, 1), ('pre3', 12, 1.0856, 1), ('hook', 4, 1.0851, .8), ('h2', 8, 1.0858, .9),
     ('q', 10, 1.08505, .5), ('w', 14, 1.0866, 1), ('x', 30, 1.0858, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(1.0855, [(c, p, v) for _, c, p, v in K], seed=21, sig=.000034, tf=5, t0='07:00', dec=5)
P = Platform(S, 'EURUSD', 'Euro / Dólar', '5m')
iH = E['hook'] - 1
P.tau_k = [(0, 36), (a_('hook', .1), E['hook']), (a_('hook', 1), E['h2']), (a_('bidask', 0), E['q']), (a_('ejspread', 1), E['q']),
           (a_('comision', 1), E['q'] + 3), (a_('ojo', 0), E['q'] + 4), (a_('ojo', 1), E['w']), (T, E['x'])]
P.nvis_k = [(0, 44), (a_('bidask', 0), 44), (a_('bidask', .5), 9), (a_('ejspread', 1), 9), (a_('comision', .5), 44)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
BIDC, ASKC = DN, BLUE
def scene(fr, t):
    sp_k = fade(t, a_('bidask', .1), a_('ejspread', 1) + .1)
    bid = 1.08500; ask = 1.08510
    P.draw(fr, t, extra=(bid - .00012, ask + .00012) if sp_k > 0 else ())
    # gancho: posición larga que acierta, pero el neto queda en rojo
    kh = fade(t, a_('hook', .05), a_('hook', 1) + .1)
    if kh > 0:
        en = S.c[iH][3]
        P.position(fr, 'long', iH, en, en - .0010, en + .0010, kh, i1=E['h2'] + 2, grow=U(t, 'hook', .05, .3))
        pill(fr, 'Dirección ✓', W / 2, 420, UP, WHITE, 34, kh * clamp((t - a_('hook', .35)) / .2), 'black')
        pill(fr, '− costos', W / 2, 490, DN, WHITE, 34, kh * clamp((t - a_('hook', .75)) / .2), 'black')
    if sp_k > 0:
        P.hline(fr, ask, ASKC, 'ASK · compras', sp_k * clamp((t - a_('bidask', .45)) / .2), dash=False, th=3)
        P.hline(fr, bid, BIDC, 'BID · vendes', sp_k * clamp((t - a_('bidask', .2)) / .2), dash=False, th=3)
        ks = fade(t, a_('spread', 0), a_('ejspread', 1) + .1)
        P.zone(fr, bid, ask, int(P.tau_now) - 8, None, GOLD, ks, None, .2)
        pill(fr, 'SPREAD', P.px0 + 150, P.Y(ask) - 40, GOLD, INK, 30, ks, 'black')
        pill(fr, '1 pip = $10 por lote', W / 2, 430, GOLD, INK, 34, fade(t, a_('ejspread', .55), a_('ejspread', 1) + .1), 'black')
    cards = max(fade(t, a_('comision', 0), a_('wr', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    eq_card(fr, [('COMISIÓN · FUTUROS', MUTE, 30, 1), ('Entrar: 1 cobro', TXT, 56, clamp((t - a_('comision', .45)) / .2)),
                 ('Salir: 1 cobro', TXT, 56, clamp((t - a_('comision', .65)) / .2)), ('= ida y vuelta, por contrato', BLUE, 40, clamp((t - a_('comision', .85)) / .2))],
            fade(t, a_('comision', 0), a_('comision', 1) + .1), y=520)
    ds = L.S['swap'][1] - L.S['swap'][0]
    rows_card(fr, fade(t, a_('swap', .05), a_('swap', 1) + .1), t, a_('swap', .3), 'SWAP POR NOCHE · MUCHOS BRÓKERS',
              [('Lunes', '×1', TXT), ('Martes', '×1', TXT), ('Miércoles', '×3', DN), ('Jueves', '×1', TXT), ('Viernes', '×1', TXT)],
              y=400, rh=118, stagger=ds * .07, hl=(2,), src='Solo si dejas el CFD abierto al cierre del día')
    dc = L.S['cuenta'][1] - L.S['cuenta'][0]
    rows_card(fr, fade(t, a_('cuenta', 0), a_('cuenta', 1) + .1), t, a_('cuenta', .15), 'TU OPERACIÓN',
              [('Riesgo (stop)', '$100', DN), ('Objetivo', '$200', UP), ('Costos por operación', '$20', GOLD)], y=470, rh=130, stagger=dc * .2)
    two_col(fr, fade(t, a_('wr', 0), a_('wr', 1) + .1), t, a_('wr', .05), ('SIN COSTOS', ['gana +$200', 'pierde −$100', 'necesitas 33%']),
            ('CON COSTOS', ['gana +$180', 'pierde −$120', 'necesitas 40%']), y=470, lc=UP, rc=DN)
    text(fr, 'Win rate para quedar en 0', 'semi', 30, MUTE, W / 2, 1010, 'c', fade(t, a_('wr', .4), a_('wr', 1) + .1))
    ko = fade(t, a_('ojo', .05), a_('ojo', 1) + .1)
    if ko > 0:
        dim(fr, ko * .8)
        stat_card(fr, '$160', '8 trades × $20 de costos', GOLD, ko, y=520)
        text(fr, 'se pagan ganes o pierdas', 'semi', 32, DN, W / 2, 1000, 'c', ko * clamp((t - a_('ojo', .35)) / .2))
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Tipos de órdenes', TXT, 70, 1), ('mercado · límite · stop', TXT, 46, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('ding', a_('hook', .35), .6), ('boom', a_('hook', .75), .7), ('pop', a_('bidask', .2), .8), ('pop', a_('bidask', .45), .8),
           ('pop', a_('spread', .05), .8), ('ding', a_('ejspread', .55), .7), ('boom', a_('swap', .6), .6), ('pop', a_('wr', .3), .8),
           ('boom', a_('wr', .8), .7), ('pop', a_('ojo', .1), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Spread, comisión y swap'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l7', frames=[float(x) for x in sys.argv[2:]], num=7, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('bidask', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l7_v.mp4', num=7, title=TITLE)
        mux('l7_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L07_spread_comision_swap.mp4')
