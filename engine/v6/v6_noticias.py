import sys
from lib6 import *
import lib6, audio5
NAME = 'NOTICIAS'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
# velas de 5 min desde las 06:40; la noticia sale a las 07:30 (vela 10)
K = [('pre', 10, 4200.4, 1.4), ('nf', 1, 4205.5, 1), ('up', 3, 4208, 1.6), ('dn', 3, 4201.5, 1.6), ('x', 9, 4204, 1.1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=94, sig=.3, tf=5, t0='06:40')
iN = E['pre']
S.m[:iN * 5 + 1] = np.clip(S.m[:iN * 5 + 1], 4198.6, 4201.6)
S.m[iN * 5:iN * 5 + 6] = np.array([4200.4, 4196.0, 4190.6, 4199.0, 4204.0, 4205.5])
S.m[iN * 5 + 6:] = np.clip(S.m[iN * 5 + 6:], 4198.5, 4209.5)
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
ENT, SL, FILL = 4200.0, 4195.0, 4192.0
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, 6), (a_('hook', .9), 6), (a_('hora', .3), iN), (a_('salto', .15), iN), (a_('salto', .5), iN + 1), (a_('salto', 1), iN + 5), (a_('spread', 1), iN + 5), (a_('plan', 1), S.N), (T, S.N)]
P.nvis_k = [(0, 28)]; P.view_k = [(0, 27)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4188, 4210))
    kv = fade(t, a_('hora', .2), a_('fondeo', 0) + .1)
    P.zone(fr, P.hi, P.lo, iN, iN, BLUE, kv, None, .12)
    pill(fr, 'NFP · 07:30', P.X(iN), P.py1 - 30, BLUE, WHITE, 24, kv, 'black')
    kp = fade(t, a_('hook', .6), a_('ejemplo', 1) + .1)
    P.position(fr, 'long', 4, ENT, SL, 4210, kp * (1 if t < a_('salto', .5) else .45), i1=iN - 1, qty_label='20 oz', grow=clamp((t - a_('hook', .6)) / .5))
    ks = fade(t, a_('spread', .35), a_('ejemplo', 1) + .1)
    P.hline(fr, SL, DN, 'tu stop', ks, x0=P.X(iN - 1), dash=True, th=2)
    P.hline(fr, FILL, DN, 'se llenó aquí', ks * clamp((t - a_('spread', .6)) / .2), x0=P.X(iN - 1), dash=False, th=3)
    if ks > 0 and P.tau_now > iN + 1:
        P.measure(fr, iN + 2, SL, iN + 2, FILL, ks * clamp((t - a_('spread', .7)) / .2), grow=clamp((t - a_('spread', .7)) / .4), unit='desliz.')
    cards = max(fade(t, a_('cuales', 0), a_('cuales', 1) + .1, .35), fade(t, a_('ejemplo', .1), a_('ejemplo', 1) + .1, .35),
                fade(t, a_('fondeo', 0), a_('plan', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    dc = L.S['cuales'][1] - L.S['cuales'][0]
    rows_card(fr, fade(t, a_('cuales', 0), a_('cuales', 1) + .1), t, a_('cuales', .05), 'NOTICIAS DE ALTO IMPACTO',
              [('Empleo EE. UU. (NFP)', '07:30', GOLD), ('Inflación (CPI)', '07:30', GOLD), ('Tasas de la Fed', '13:00', GOLD)], y=470, rh=130, stagger=dc * .22)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', .1), a_('ejemplo', 1) + .1), t, a_('ejemplo', .1), 'ORO · 20 ONZAS',
              [('Stop planeado: $5', '−$100', MUTE), ('Deslizamiento: +$3', '−$60', DN), ('Pérdida real', '−$160', DN)], y=470, rh=130, stagger=de * .28)
    eq_card(fr, [('CUENTAS FONDEADAS', MUTE, 30, 1), ('Algunas firmas limitan', TXT, 54, 1), ('operar cerca de noticias', TXT, 54, 1),
                 ('revisa las reglas de la tuya', GOLD, 38, clamp((t - a_('fondeo', .6)) / .2))], fade(t, a_('fondeo', 0), a_('fondeo', 1) + .1), y=520)
    eq_card(fr, [('CADA SEMANA', MUTE, 30, 1), ('Revisa el calendario', TXT, 58, 1), ('y decide antes:', TXT, 58, 1),
                 ('fuera · o menos tamaño', BLUE, 44, clamp((t - a_('plan', .55)) / .2))], fade(t, a_('plan', 0), a_('plan', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Qué es la R', TXT, 70, 1), ('y el R:B', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .6), .7), ('pop', a_('cuales', .3), .7), ('pop', a_('hora', .2), .8), ('boom', a_('salto', .3), .9), ('boom', a_('spread', .6), .7),
           ('ding', a_('ejemplo', .8), .7), ('pop', a_('fondeo', .6), .7), ('pop', a_('plan', .55), .7), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Noticias y volatilidad'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l14', frames=[float(x) for x in sys.argv[2:]], num=14, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('salto', .3))
    else:
        render(NAME, T, scene, cam, pages, 'l14_v.mp4', num=14, title=TITLE)
        mux('l14_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L14_noticias_volatilidad.mp4')
