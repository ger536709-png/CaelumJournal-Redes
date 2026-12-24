import sys
from lib6 import *
import lib6, audio5
NAME = 'LIQUIDEZ'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 6, 4199, 1), ('a', 10, 4194.3, 1), ('b', 10, 4203, 1), ('c', 10, 4194.2, 1), ('d', 10, 4201.5, 1), ('e', 8, 4195.2, 1),
     ('sw', 1, 4196, .5), ('up', 14, 4208, 1), ('x', 16, 4206, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=72, sig=.5, tf=5, t0='06:00')
nb = E['e'] * 5 + 1
S.m[:nb] = np.clip(S.m[:nb], 4194.0, 4203.5)
iS = E['sw'] - 1; o = S.m[iS * 5]
S.m[iS * 5:(iS + 1) * 5 + 1] = np.array([o, o - 1.2, 4191.0, 4193.4, 4194.8, 4196.0])
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
LOW, HIGH = 4194.0, S.c[:E['e'], 1].max()
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, E['e']), (a_('barrido', .1), E['e']), (a_('barrido', .7), E['sw']), (a_('ejemplo', 0), E['sw'] + 1), (a_('stop', 1), E['sw'] + 6), (T, E['x'])]
P.nvis_k = [(0, 62)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4187, 4206))
    kq = fade(t, a_('que', .15), a_('ojo', 1) + .1)
    P.hline(fr, HIGH, DN, 'LIQUIDEZ · stops de cortos', kq * clamp((t - a_('que', .55)) / .2))
    P.hline(fr, LOW, UP, 'MÍNIMO DEL DÍA', kq)
    kst = fade(t, a_('stops', .2), a_('barrido', .6))
    P.zone(fr, LOW - 1.6, LOW - .1, 2, None, DN, kst, None, .25)
    pill(fr, 'STOPS DE VENTA', P.px0 + 170, P.Y(LOW - .85), DN, WHITE, 26, kst, 'black')
    kb = fade(t, a_('barrido', .65), a_('ojo', 1) + .1)
    if P.tau_now > iS + .9:
        c = S.c[iS]; P.zone(fr, c[2] - .2, LOW, iS, iS, GOLD, kb, None, .35)
        pill(fr, 'BARRIDO', P.X(iS), P.Y(c[2]) + 46, GOLD, INK, 28, kb, 'black')
    ks = fade(t, a_('stop', .05), a_('promo', 0) + .1)
    P.hline(fr, LOW - .3, DN, 'tu stop en el nivel obvio ✗', ks, x0=P.X(iS - 10), dash=False, th=3)
    P.hline(fr, 4189.0, UP, 'con espacio ✓', ks * clamp((t - a_('stop', .5)) / .2), x0=P.X(iS - 10), dash=False, th=3)
    cards = max(fade(t, a_('por', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('ojo', 0), a_('ojo', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    eq_card(fr, [('UNA EXPLICACIÓN COMÚN', MUTE, 30, 1), ('Para comprar mucho,', TXT, 54, 1), ('alguien tiene que vender', TXT, 54, clamp((t - a_('por', .3)) / .2)),
                 ('los stops activados = ventas', GOLD, 40, clamp((t - a_('por', .65)) / .2))], fade(t, a_('por', 0), a_('por', 1) + .1), y=520)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .05), 'ORO · LA VELA DEL BARRIDO',
              [('Mínimo del día', '4,194', BLUE), ('Baja hasta (mecha)', '4,191', DN), ('Cierra en', '4,196', UP)], y=470, rh=140, stagger=de * .25)
    two_col(fr, fade(t, a_('ojo', 0), a_('ojo', 1) + .1), t, a_('ojo', .05), ('BARRIDO', ['rompe con mecha', 'CIERRA dentro', 'posible reversa']),
            ('RUPTURA', ['rompe el nivel', 'CIERRA fuera', 'puede seguir']), y=480, lc=GOLD, rc=DN)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Las sesiones', TXT, 70, 1), ('del mercado', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('que', .15), .8), ('pop', a_('que', .55), .8), ('pop', a_('stops', .2), .8), ('boom', a_('barrido', .65), .8),
           ('pop', a_('por', .65), .8), ('ding', a_('ejemplo', .7), .7), ('pop', a_('ojo', .1), .8), ('boom', a_('stop', .05), .6), ('ding', a_('stop', .5), .7),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Liquidez y barridos'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l12', frames=[float(x) for x in sys.argv[2:]], num=12, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l12_v.mp4', num=12, title=TITLE)
        mux('l12_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L12_liquidez_barridos.mp4')
