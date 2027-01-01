import sys
from lib6 import *
import lib6, audio5
NAME = 'SESGOS'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 12, 4199, 1), ('in', 3, 4200, .8), ('dn', 4, 4194, 1.1), ('dn2', 5, 4185.5, 1.1), ('x', 5, 4189, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4196, [(c, p, v) for _, c, p, v in K], seed=411, sig=.35, tf=5, t0='08:00', dec=0)
iE = E['in']
S.m[iE * 5:(iE + 3) * 5 + 1] = np.clip(S.m[iE * 5:(iE + 3) * 5 + 1], 4195.4, 4202.5); S.m[iE * 5] = 4200.0
S.m[iE * 5:] = np.maximum(S.m[iE * 5:], 4185.0); iX = E['dn2'] - 1; S.m[iX * 5 + 3] = 4185.0
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, 10), (a_('ejemplo', 0), 10), (a_('ejemplo', .15), iE), (a_('ejemplo', .5), iE + 3), (a_('ejemplo', .8), iX + 1), (T, iX + 1)]
P.nvis_k = [(0, 34)]; P.view_k = [(0, 33)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4183, 4204))
    ke = fade(t, a_('ejemplo', .05), a_('solucion', 0))
    moved = t >= a_('ejemplo', .55)
    P.hline(fr, 4200.0, (200, 200, 205), 'ENTRADA 4,200', ke * .9, x0=P.X(iE - 1), tag=False)
    P.hline(fr, 4195.0, DN, 'STOP DEL PLAN 4,195' if not moved else 'PLAN: SALIR AQUÍ (−1R)', ke * (1 if not moved else .55), x0=P.X(iE - 1), tag=False)
    P.hline(fr, 4185.0, GOLD, 'STOP MOVIDO 4,185', ke * clamp((t - a_('ejemplo', .55)) / .2), x0=P.X(iE - 1), tag=False)
    if P.tau_now > iX + .6: P.marker(fr, iX, 4185.0, 'SALES EN −3R', DN, ke, below=True)
    cards = max(fade(t, a_('hook', 0), a_('reciente', 1) + .1, .35), fade(t, a_('solucion', 0), T + 1, .35))
    dim(fr, cards)
    dh = L.S['hook'][1] - L.S['hook'][0]
    rows_card(fr, fade(t, a_('hook', .1), a_('hook', 1) + .1), t, a_('hook', .1), '4 SESGOS QUE TE HACEN PERDER',
              [('Aversión a la pérdida', '1', DN), ('Efecto disposición', '2', GOLD), ('Confirmación', '3', GOLD), ('Lo reciente', '4', GOLD)], y=430, rh=118, stagger=dh * .12)
    eq_card(fr, [('1 · AVERSIÓN A LA PÉRDIDA', DN, 30, 1), ('Perder duele', TXT, 64, 1), ('~2 veces más', DN, 70, 1), ('por eso mueves el stop', GOLD, 38, clamp((t - a_('aversion', .7)) / .2))],
            fade(t, a_('aversion', 0), a_('aversion', 1) + .1), y=470)
    two_col(fr, fade(t, a_('disp', 0), a_('disp', 1) + .1), t, a_('disp', .1), ('GANANCIAS', ['las cierras', 'rápido']), ('PÉRDIDAS', ['las dejas', 'correr']), y=520, lc=UP, rc=DN)
    eq_card(fr, [('3 · CONFIRMACIÓN', GOLD, 30, 1), ('Solo ves lo que', TXT, 60, 1), ('te da la razón', TXT, 60, 1)], fade(t, a_('confirm', 0), a_('confirm', 1) + .1), y=500)
    two_col(fr, fade(t, a_('reciente', 0), a_('reciente', 1) + .1), t, a_('reciente', .15), ('3 PÉRDIDAS', ['"mi estrategia', 'ya no sirve"']),
            ('3 GANANCIAS', ['"subo', 'el riesgo"']), y=520, lc=DN, rc=UP)
    ds = L.S['solucion'][1] - L.S['solucion'][0]
    rows_card(fr, fade(t, a_('solucion', 0), a_('solucion', 1) + .1), t, a_('solucion', .2), 'LA SOLUCIÓN',
              [('Reglas escritas', 'antes', BLUE), ('Revisa tus datos', 'no recuerdos', BLUE)], y=500, rh=140, stagger=ds * .35)
    eq_card(fr, [('LA REGLA', MUTE, 30, 1), ('Si no está en tu plan,', TXT, 54, 1), ('es tu sesgo', DN, 66, clamp((t - a_('regla', .45)) / .2))],
            fade(t, a_('regla', 0), a_('regla', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Qué anotar', TXT, 62, 1), ('en tu diario', TXT, 62, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .3), .6), ('pop', a_('hook', .45), .6), ('pop', a_('hook', .6), .6), ('pop', a_('hook', .75), .6), ('boom', a_('aversion', .4), .6),
           ('pop', a_('disp', .2), .6), ('pop', a_('disp', .45), .6), ('pop', a_('reciente', .3), .6), ('pop', a_('reciente', .65), .6),
           ('pop', a_('ejemplo', .2), .6), ('ding', a_('ejemplo', .55), .6), ('boom', a_('ejemplo', .82), .8), ('ding', a_('solucion', .3), .6),
           ('ding', a_('regla', .5), .7), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Sesgos que te hacen perder'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l24', frames=[float(x) for x in sys.argv[2:]], num=24, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('aversion', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l24_v.mp4', num=24, title=TITLE)
        mux('l24_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L24_sesgos.mp4')
