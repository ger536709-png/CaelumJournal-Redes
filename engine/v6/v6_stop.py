import sys
from lib6 import *
import lib6, audio5
NAME = 'STOPS'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
# máximo previo 4,214 (resistencia) → baja al mínimo 4,194 → rebota a 4,200 (entrada) → sube al objetivo 4,214
K = [('pre0', 10, 4207, 1), ('pre1', 12, 4214, 1), ('pre2', 10, 4206, 1), ('pre3', 10, 4194.2, 1), ('b', 6, 4200, .8),
     ('c', 12, 4204, .9), ('d', 12, 4214.3, 1), ('x', 24, 4211, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4204, [(c, p, v) for _, c, p, v in K], seed=44, sig=.55, tf=5, t0='06:00')
nb = E['b'] * 5 + 1
S.m[:nb] = np.clip(S.m[:nb], 4194.0, 4214.0)
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
iLo = int(np.argmin(S.c[E['pre2']:E['b'], 2])) + E['pre2']; LOW = S.c[iLo][2]
iHi = int(np.argmax(S.c[E['pre0']:E['pre2'], 1])) + E['pre0']; HIGH = S.c[iHi][1]
iE = E['b'] - 1
P.tau_k = [(0, E['b']), (a_('error', 1), E['b']), (a_('promo', .9), E['d']), (T, E['x'])]
P.view_k = [(0, E['b'] + 3.5), (a_('invalida', 0), E['b'] + 3.5), (a_('tamano', .5), E['b'] + 13), (a_('error', 1), E['b'] + 13), (a_('promo', .9), E['d'] + 3.5), (T, E['x'] + 3.5)]
P.nvis_k = [(0, 46)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
EN, SL, TP = 4200, 4193, 4214
def scene(fr, t):
    P.draw(fr, t, extra=(4186, 4216))
    kz = fade(t, a_('invalida', .2), a_('margen', 1) + .1)
    P.zone(fr, LOW - .3, LOW + .9, iLo - 2, iLo + 2, BLUE, kz, None, .2)
    pill(fr, f'MÍNIMO {fmt(LOW, 0)}', P.X(iLo), P.Y(LOW) + 50, BLUE, WHITE, 26, kz, 'black')
    P.hline(fr, SL, DN, 'STOP · más allá', fade(t, a_('invalida', .6), a_('margen', 1) + .1))
    km = fade(t, a_('margen', .4), a_('margen', 1) + .1)
    j = iLo - 6; c = S.c[j]
    P.zone(fr, c[2], c[1], j, j, GOLD, km, None, .3)
    pill(fr, 'vela normal = ruido', P.X(j), P.Y(c[1]) - 40, GOLD, INK, 24, km, 'black')
    # posición
    kp = fade(t, a_('ejemplo', .05), a_('error', 0) + .1)
    P.position(fr, 'long', iE, EN, SL, TP, kp * (0 if a_('tamano', 0) - .3 < t < a_('ejemplo', 1) + .1 else 1), grow=U(t, 'tp', 0, .4), qty_label='20 oz', i1=iE + 10)
    kr = fade(t, a_('tp', .2), a_('filtro', 1) + .1)
    P.hline(fr, HIGH, (200, 200, 205), None, kr, x0=P.X(iHi))
    pill(fr, 'RESISTENCIA 4,214', P.X(iHi) + 60, P.Y(HIGH) - 36, (70, 70, 78), WHITE, 24, kr, 'black')
    kme = fade(t, a_('rb', .15), a_('rb', 1) + .1)
    P.measure(fr, iE + 12, EN, iE + 12, TP, kme, U(t, 'rb', .15, .4), dec=0)
    P.measure(fr, iE + 12, EN, iE + 12, SL, kme, U(t, 'rb', .15, .4), dec=0)
    # error: el stop se aleja
    ke = fade(t, a_('error', .05), a_('promo', 0) + .1)
    if ke > 0:
        sl2 = lerp(SL, 4186, ss(U(t, 'error', .3, .6)))
        P.hline(fr, sl2, DN, 'STOP movido', ke, dash=False, th=3)
        pill(fr, 'va en contra… y alejas el stop', W / 2, 430, (60, 60, 68), WHITE, 30, ke * clamp((t - a_('error', .1)) / .2), 'black')
        pill(fr, '−1R → −2R', W / 2, 500, DN, WHITE, 40, ke * clamp((t - a_('error', .6)) / .2), 'black')
    cards = max(fade(t, a_('tamano', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('filtro', 0), a_('filtro', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    eq_card(fr, [('PRIMERO EL STOP, LUEGO EL TAMAÑO', MUTE, 30, 1), ('Tamaño =', TXT, 56, 1), ('riesgo ÷ distancia al stop', BLUE, 52, clamp((t - a_('tamano', .5)) / .2))],
            fade(t, a_('tamano', 0), a_('tamano', 1) + .1), y=540)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .05), 'ORO · COMPRA',
              [('Entrada', '4,200', TXT), ('Mínimo → stop', '4,194 → 4,193', DN), ('Distancia al stop', '$7', DN), ('$140 ÷ $7', '20 oz', UP)],
              y=420, rh=130, stagger=de * .2)
    two_col(fr, fade(t, a_('filtro', 0), a_('filtro', 1) + .1), t, a_('filtro', .05), ('NIVEL CERCA', ['objetivo $5', 'stop $7', 'R:B 1:0.7 ✗']),
            ('NIVEL LEJOS', ['objetivo $14', 'stop $7', 'R:B 1:2 ✓']), y=480, lc=DN, rc=UP)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Soporte y', TXT, 70, 1), ('resistencia', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('invalida', .2), .8), ('pop', a_('invalida', .6), .8), ('pop', a_('margen', .4), .8), ('boom', a_('tamano', .5), .6),
           ('ding', a_('ejemplo', .85), .7), ('pop', a_('tp', .2), .8), ('ding', a_('rb', .4), .7), ('boom', a_('filtro', .5), .6),
           ('boom', a_('error', .6), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Dónde poner stop y take profit'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l9', frames=[float(x) for x in sys.argv[2:]], num=9, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('invalida', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l9_v.mp4', num=9, title=TITLE)
        mux('l9_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L09_stop_y_take_profit.mp4')
