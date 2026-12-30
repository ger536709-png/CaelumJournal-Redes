import sys
from lib6 import *
import lib6, audio5
NAME = 'ORDERBLOCK'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 9, 4203, 1), ('h', 4, 4205.6, 1), ('d', 6, 4200.6, 1), ('ob', 1, 4197.6, 1), ('imp', 4, 4212, 1.8), ('pb', 8, 4200.8, 1), ('up', 10, 4216, 1.1), ('x', 6, 4214, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4202, [(c, p, v) for _, c, p, v in K], seed=141, sig=.45, tf=5, t0='07:00')
iO = E['ob'] - 1; iH = E['h'] - 1; iI = E['imp']; iP = E['pb']
S.m[:iO * 5 + 1] = np.clip(S.m[:iO * 5 + 1], 4198.6, 4206.0); S.m[iH * 5 + 3] = 4206.0
S.m[iO * 5:iO * 5 + 6] = np.array([4200.6, 4201.0, 4199.0, 4197.0, 4198.0, 4197.6])
S.m[iO * 5 + 6:iI * 5 + 1] = np.maximum(S.m[iO * 5 + 6:iI * 5 + 1], 4198.0)
S.m[iI * 5:] = np.maximum(S.m[iI * 5:], 4200.5); S.m[(iP - 1) * 5 + 3] = 4200.5
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
OH, OL = 4201.0, 4197.0
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, iO + 1), (a_('que', .3), iO + 1), (a_('que', .95), iI), (a_('regreso', .2), iI), (a_('regreso', 1), iP), (a_('stop', 1), iP), (a_('ojo', 1), S.N), (T, S.N)]
P.nvis_k = [(0, 50)]; P.view_k = [(0, 49)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4194, 4218))
    kh = fade(t, a_('hook', .5), a_('ojo', 0) + .1)
    P.marker(fr, iO, OL, 'ÚLTIMA VELA EN CONTRA', DN, kh * (1 if t < a_('marca', 0) else 0), below=True)
    kz = fade(t, a_('marca', .1), a_('promo', 0) + .1)
    P.zone(fr, OL, OH, iO, None, BLUE, kz, None, .18)
    pill(fr, 'ORDER BLOCK 4,197 – 4,201', P.px1 - 14, P.Y(OL) + 34, BLUE, WHITE, 22, kz * (1 - fade(t, a_('stop', 0), a_('ojo', 0) + .1)), 'xb', 'r', 14)
    kb = fade(t, a_('que', .6), a_('regreso', .2))
    P.hline(fr, 4206.0, GOLD, 'MÁXIMO PREVIO', kb, x0=P.X(iH - 2))
    if P.tau_now > iI - .5: pill(fr, 'ROMPE EL MÁXIMO', P.X(iI - 1), P.Y(4212) - 40, UP, WHITE, 24, kb, 'black')
    if P.tau_now > iP - .2:
        P.marker(fr, iP - 1, S.c[iP - 1, 2], 'MITIGACIÓN', GOLD, fade(t, a_('regreso', .85), a_('stop', 0) + .1), below=True)
    ks = fade(t, a_('stop', .05), a_('ojo', 0) + .1)
    P.position(fr, 'long', iP, 4201.0, 4196.0, 4211.0, ks, i1=iP + 9, grow=clamp((t - a_('stop', .05)) / .5))
    cards = max(fade(t, a_('bajista', 0), a_('bajista', 1) + .1, .35), fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('ojo', 0), a_('ojo', 1) + .1, .35),
                fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    two_col(fr, fade(t, a_('bajista', 0), a_('bajista', 1) + .1), t, a_('bajista', 0), ('ALCISTA', ['última vela', 'BAJISTA', 'antes de subir']),
            ('BAJISTA', ['última vela', 'ALCISTA', 'antes de caer']), y=480, lc=UP, rc=DN)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .05), 'ORO · 5 MINUTOS',
              [('Última vela bajista', '4,201 – 4,197', BLUE), ('Impulso hasta', '4,212', UP), ('Rompe el máximo de', '4,206', GOLD)], y=470, rh=130, stagger=de * .28)
    eq_card(fr, [('OJO', DN, 30, 1), ('Zona, no garantía', TXT, 62, 1), ('sin ruptura de estructura', MUTE, 38, clamp((t - a_('ojo', .3)) / .2)),
                 ('o ya muy tocado → pierde fuerza', MUTE, 38, clamp((t - a_('ojo', .55)) / .2))], fade(t, a_('ojo', 0), a_('ojo', 1) + .1), y=500)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Fair Value', TXT, 70, 1), ('Gap', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .5), .7), ('boom', a_('que', .8), .7), ('pop', a_('bajista', .2), .7), ('ding', a_('marca', .2), .7), ('pop', a_('regreso', .85), .8),
           ('ding', a_('ejemplo', .7), .6), ('pop', a_('stop', .1), .7), ('boom', a_('ojo', .1), .6), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Order Block'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l19', frames=[float(x) for x in sys.argv[2:]], num=19, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', .8))
    else:
        render(NAME, T, scene, cam, pages, 'l19_v.mp4', num=19, title=TITLE)
        mux('l19_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L19_order_block.mp4')
