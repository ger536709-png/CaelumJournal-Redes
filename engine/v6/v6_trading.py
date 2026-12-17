import sys
from lib6 import *
import lib6, audio5
NAME = 'TRADING'; L = TL(NAME); T = L.T; a_ = L.a
pages = build_words(L.segs)
# --- serie: (etiqueta, n velas, objetivo, vol) ---
K = [('pre1', 12, 4199, 1), ('pre2', 12, 4194, 1), ('pre3', 12, 4198, 1), ('hook', 6, 4201, 1), ('que', 8, 4197, 1),
     ('lg0', 3, 4195.5, .7), ('lg1', 10, 4206, 1.1), ('ct0', 2, 4207.5, .7), ('ct1', 10, 4198, 1.1),
     ('ca0', 2, 4200, .5), ('ca1', 12, 4210.4, 1), ('pe0', 1, 4210, .4), ('pe1', 8, 4199.6, 1),
     ('st0', 2, 4200, .5), ('st1', 4, 4197.4, .8), ('st2', 8, 4210.6, 1), ('da', 8, 4205, 1), ('di', 8, 4212, 1), ('pr', 8, 4207, 1), ('ct', 12, 4209, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n          # índice (exclusivo) donde termina cada tramo -> vela E[k]-1 cierra en el objetivo
S = Series(4196, [(c, p, v) for _, c, p, v in K], seed=21, sig=.62, tf=5, t0='06:00')
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
iL, iS, iC, iP, iST = E['lg0'] - 1, E['ct0'] - 1, E['ca0'] - 1, E['pe0'] - 1, E['st0'] - 1
P.tau_k = [(0, 36), (a_('hook', 1), E['hook']), (a_('que', 1), E['que']), (a_('largo', .25), E['lg0']), (a_('largo', 1), E['lg1']),
           (a_('corto', .25), E['ct0']), (a_('corto', 1), E['ct1']), (a_('calculo', .15), E['ca0']), (a_('calculo', .7), E['ca1']),
           (a_('perdida', .1), E['pe0']), (a_('perdida', .85), E['pe1']), (a_('stop', .15), E['st0']), (a_('stop', .45), E['st1']), (a_('stop', 1), E['st2']),
           (a_('dato', 1), E['da']), (a_('dif', 1), E['di']), (a_('promo', 1), E['pr']), (T, E['ct'])]
P.nvis_k = [(0, 46), (a_('calculo', 0), 46), (a_('calculo', .2), 36), (a_('stop', 1), 36), (a_('dato', .2), 46)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    dimk = max(fade(t, a_('dato', 0), a_('dif', 1), .35), fade(t, a_('promo', 0), T + 1, .35))
    P.draw(fr, t)
    # que: tipos de activo
    for j, (s, col) in enumerate((('ORO', GOLD), ('ÍNDICE', BLUE), ('DIVISA', UP))):
        k = fade(t, a_('que', .32 + j * .1), a_('que', 1) + .2, .2)
        pill(fr, s, 250 + j * 290, 430, col, INK if col == GOLD else WHITE, 40, k, 'black', 'c', 30, .8 + .2 * back(L.U(t, 'que', .32 + j * .1, .42 + j * .1)))
    # largo
    k = fade(t, a_('largo', .2), a_('largo', 1) + .1)
    P.marker(fr, iL, S.c[iL][2], 'COMPRA', UP, k, below=True)
    if t > a_('largo', .3): P.measure(fr, iL, S.c[iL][3], P.tau_now - .5, P.last[3], k * fade(t, a_('largo', .3), a_('largo', 1) + .1), unit='USD')
    k = fade(t, a_('corto', .2), a_('corto', 1) + .1)
    P.marker(fr, iS, S.c[iS][1], 'VENTA', DN, k, below=False)
    if t > a_('corto', .3): P.measure(fr, iS, S.c[iS][3], P.tau_now - .5, P.last[3], k, unit='USD')
    # cálculo
    k = fade(t, a_('calculo', .12), a_('calculo', 1))
    P.hline(fr, 4200, (200, 200, 205), 'ENTRADA', k, x0=P.X(iC) - P.sp / 2)
    if t > a_('calculo', .2): P.measure(fr, iC + 1, 4200, P.tau_now - .5, P.last[3], k)
    ke = fade(t, a_('calculo', .62), a_('calculo', 1) + .05)
    eq_card(fr, [('(4,210 − 4,200) × 10 oz', TXT, 46, 1), ('= +$100', UP, 84, clamp((t - a_('calculo', .8)) / .2))], ke, y=830)
    # pérdida
    k = fade(t, a_('perdida', .05), a_('perdida', 1))
    P.hline(fr, 4210, (200, 200, 205), 'ENTRADA', k, x0=P.X(iP) - P.sp / 2)
    if t > a_('perdida', .12): P.measure(fr, iP + 1, 4210, P.tau_now - .5, P.last[3], k)
    pill(fr, '−$100', W / 2, 470, DN, WHITE, 64, fade(t, a_('perdida', .72), a_('perdida', 1)), 'black', 'c', 34, .8 + .2 * back(L.U(t, 'perdida', .72, .8)))
    # stop / take profit
    k = fade(t, a_('stop', .08), a_('dato', .15))
    done = t > a_('stop', .97)
    P.position(fr, 'long', iST + 1, 4200, 4195, 4210, k, grow=L.U(t, 'stop', .08, .3),
               pnl=((1, 'TAKE PROFIT +$100') if done else None))
    for j, (s, col, yy) in enumerate((('STOP LOSS', DN, 4195), ('TAKE PROFIT', UP, 4210))):
        kk = fade(t, a_('stop', .35 + j * .25), a_('stop', .95), .2)
        if kk > 0: pill(fr, s, P.X(iST) - 120, P.Y(yy), col, WHITE, 26, kk, 'black', 'c', 18, .8 + .2 * back(L.U(t, 'stop', .35 + j * .25, .45 + j * .25)))
    dim(fr, dimk)
    stat_card(fr, '74–89%', 'de las cuentas minoristas pierden con CFDs', DN, fade(t, a_('dato', .3), a_('dato', 1) + .1), y=520,
              src='Fuente: advertencias de riesgo exigidas por ESMA (UE)')
    kd = fade(t, a_('dif', 0), a_('dif', 1) + .1)
    eq_card(fr, [('No es adivinar', MUTE, 40, 1), ('1 · Controlar el riesgo', BLUE, 52, clamp((t - a_('dif', .45)) / .2)),
                 ('2 · Medir cada operación', BLUE, 52, clamp((t - a_('dif', .7)) / .2))], kd, y=560)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    kc = fade(t, a_('cta', 0), T + 1)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Apalancamiento', TXT, 76, 1), ('Síguenos para no perderla', BLUE, 36, 1)], kc, y=560)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('que', .32 + j * .1), .8) for j in range(3)]
    ev += [('pop', a_('largo', .2), 1), ('pop', a_('corto', .2), 1), ('ding', a_('calculo', .8), .8), ('boom', a_('perdida', .72), .7),
           ('pop', a_('stop', .35), 1), ('pop', a_('stop', .6), 1), ('ding', a_('stop', .97), .8), ('boom', a_('dato', .3), .9),
           ('pop', a_('dif', .45), .8), ('pop', a_('dif', .7), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l1', frames=[float(x) for x in sys.argv[2:]], num=1, title='¿Qué es el trading?')
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l1_v.mp4', num=1, title='¿Qué es el trading?')
        mux('l1_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L01_que_es_trading.mp4')
