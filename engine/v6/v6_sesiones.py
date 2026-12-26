import sys
from lib6 import *
import lib6, audio5
NAME = 'SESIONES'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
# velas de 15 min desde las 18:00 (hora del centro de México)
K = [('a1', 8, 4201.8, .35), ('a2', 8, 4198.2, .35), ('a3', 8, 4201.5, .35), ('a4', 8, 4199.5, .35),
     ('l1', 6, 4203, 1), ('l2', 8, 4209, 1.1), ('l3', 6, 4206.5, 1),
     ('n1', 4, 4204.5, 1.4), ('n2', 8, 4214, 1.5), ('n3', 4, 4212.5, 1.2)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=83, sig=.55, tf=15, t0='18:00')
iA, iL, iN = 0, E['a4'], E['l3']           # 18:00, 02:00, 07:00
tf = 15
A_LO, A_HI = 4197.5, 4202.5
S.m[:iL * tf + 1] = np.clip(S.m[:iL * tf + 1], A_LO, A_HI)
S.m[int(9.4 * tf)] = A_LO; S.m[int(21.6 * tf)] = A_HI
LN_LO, LN_HI = 4197.5, 4215.5
S.m[iL * tf + 1:] = np.clip(S.m[iL * tf + 1:], LN_LO, LN_HI)
S.m[iL * tf + 8] = LN_LO + .02; S.m[int((E['n2'] - 1) * tf + 7)] = LN_HI
S.c = np.array([[S.m[i * tf], S.m[i * tf:(i + 1) * tf + 1].max(), S.m[i * tf:(i + 1) * tf + 1].min(), S.m[(i + 1) * tf]] for i in range(S.N)])
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '15m')
P.tau_k = [(0, 3), (a_('asia', .05), 3), (a_('asia', .9), iL), (a_('londres', .1), iL), (a_('londres', .95), iN), (a_('ny', .05), iN), (a_('ny', .9), S.N), (T, S.N)]
P.nvis_k = [(0, 70)]; P.view_k = [(0, 68.5)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
GREY = (120, 120, 140)
def scene(fr, t):
    P.draw(fr, t, extra=(4194, 4219))
    ks = fade(t, a_('asia', 0), a_('promo', 0) + .1)
    P.zone(fr, P.hi, P.lo, iA, iL - 1, GREY, ks, 'ASIA', .07)
    kl = fade(t, a_('londres', 0), a_('promo', 0) + .1)
    if P.tau_now > iL + .3: P.zone(fr, P.hi, P.lo, iL, S.N - 1, GOLD, kl, 'LONDRES', .07)
    kn = fade(t, a_('ny', 0), a_('promo', 0) + .1)
    if P.tau_now > iN + .3:
        P.zone(fr, P.hi, P.lo, iN, S.N - 1, BLUE, kn, None, .10)
        text(fr, 'NUEVA YORK', 'xb', 22, BLUE, P.X(iN) + 2, P.Y(P.hi) + 58, 'l', kn)
    kr = fade(t, a_('asia', .7), a_('ejemplo', 1) + .1)
    P.hline(fr, A_HI, GREY, 'RANGO DE ASIA' if t < a_('londres', 0) else None, kr, tag=False)
    P.hline(fr, A_LO, GREY, None, kr, tag=False)
    kb = fade(t, a_('londres', .5), a_('ny', 0))
    if P.tau_now > iL + 8: pill(fr, 'ROMPE EL RANGO', P.X(iL + 12), P.Y(4209) - 40, GOLD, INK, 24, kb, 'black')
    kso = fade(t, a_('ny', .55), a_('ny', 1) + .1)
    pill(fr, 'SOLAPAMIENTO 07:00–11:00', P.px1 - 12, P.Y(P.lo) - 40, BLUE, WHITE, 24, kso, 'black', 'r')
    cards = max(fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('verano', 0), a_('tu', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .05), 'ORO · CUÁNTO SE MOVIÓ',
              [('Asia (18:00–02:00)', '$5', MUTE), ('Londres + Nueva York', '$18', UP)], y=500, rh=150, stagger=de * .35)
    two_col(fr, fade(t, a_('verano', 0), a_('verano', 1) + .1), t, a_('verano', .05), ('INVIERNO', ['Tokio 18:00', 'Londres 02:00', 'NY 07:00']),
            ('VERANO', ['Tokio 18:00', 'Londres 01:00', 'NY 06:00']), y=480, lc=BLUE, rc=GOLD)
    eq_card(fr, [('TU VENTANA', MUTE, 30, 1), ('Elige 1 horario', TXT, 62, 1), ('y mide ahí', TXT, 62, clamp((t - a_('tu', .4)) / .2)),
                 ('el mercado abre casi 24 h · tú no', BLUE, 34, clamp((t - a_('tu', .6)) / .2))], fade(t, a_('tu', 0), a_('tu', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Noticias', TXT, 70, 1), ('y volatilidad', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('asia', .05), .8), ('pop', a_('asia', .7), .7), ('boom', a_('londres', .5), .8), ('pop', a_('ny', .05), .8), ('ding', a_('ny', .55), .7),
           ('ding', a_('ejemplo', .6), .7), ('pop', a_('verano', .1), .8), ('pop', a_('tu', .4), .7), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Sesiones del mercado'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l13', frames=[float(x) for x in sys.argv[2:]], num=13, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('asia', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l13_v.mp4', num=13, title=TITLE)
        mux('l13_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L13_sesiones_mercado.mp4')
