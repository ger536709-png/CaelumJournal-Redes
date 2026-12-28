import sys
from lib6 import *
import lib6, audio5
NAME = 'FONDEO'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('a', 6, 25400, 1), ('b', 6, 24300, 1), ('c', 8, 25900, 1), ('d', 5, 25500, 1), ('e', 9, 27050, 1.1), ('x', 4, 27200, .8)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(25000, [(c, p, v) for _, c, p, v in K], seed=129, sig=55, tf=5, t0='00:00', dec=0)
S.m[:E['d'] * 5 + 1] = np.clip(S.m[:E['d'] * 5 + 1], 24050, 26400)
S.m[E['d'] * 5:E['e'] * 5] = np.clip(S.m[E['d'] * 5:E['e'] * 5], 25000, 26990)
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
S.time = lambda i: f"día {i + 1}"
iT = E['e']
P = Platform(S, 'CUENTA', '$25,000 · reglas de ejemplo', '1 vela = 1 día')
P.tau_k = [(0, 2), (a_('reto', 0), 2), (a_('reglas', .9), E['c']), (a_('trailing', .9), E['d']), (a_('pasa', .6), S.N), (T, S.N)]
P.nvis_k = [(0, 40)]; P.view_k = [(0, 39)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def trail(fr, a):
    if a <= 0: return
    n = int(P.tau_now); hi = 25000; pts = []
    for i in range(min(n, S.N)):
        hi = max(hi, S.c[i, 1]); lv = min(hi - 2500, 25000)
        pts += [(P.X(i) - P.sp / 2, P.Y(lv)), (P.X(i) + P.sp / 2, P.Y(lv))]
    if len(pts) < 2: return
    arr = np.array(pts, np.int32)
    ov(fr, a, lambda o: cv2.polylines(o, [arr], False, GOLD, 3, cv2.LINE_AA))
    pill(fr, 'LÍMITE TRAILING', pts[-1][0], pts[-1][1] + 34, GOLD, INK, 22, a, 'xb', 'r', 14)
def scene(fr, t):
    P.draw(fr, t, extra=(22300, 27400))
    kr = fade(t, a_('reglas', .1), a_('cada', 0) + .1)
    P.hline(fr, 27000, UP, 'OBJETIVO +8%' if t < a_('pasa', .4) else None, kr)
    P.hline(fr, 22500, DN, 'PÉRDIDA MÁX. −10%', kr * clamp((t - a_('reglas', .7)) / .2))
    P.hline(fr, 25000, MUTE, None, kr * .6, tag=False)
    kt = fade(t, a_('trailing', .1), a_('pasa', 0) + .1)
    trail(fr, kt)
    if P.tau_now > iT:
        P.marker(fr, iT - 1, S.c[iT - 1, 1], 'PASASTE', UP, fade(t, a_('pasa', .5), a_('cada', 0) + .1), below=False)
    cards = max(fade(t, a_('reglas', .15), a_('reglas', .85), .35), fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1, .35), fade(t, a_('cada', 0), a_('cada', 1) + .1, .35),
                fade(t, a_('promo', 0), T + 1, .35), fade(t, a_('pasa', .75), a_('pasa', 1) + .1, .35))
    dim(fr, cards)
    dr = L.S['reglas'][1] - L.S['reglas'][0]
    rows_card(fr, fade(t, a_('reglas', .15), a_('reglas', .85)), t, a_('reglas', .1), 'REGLAS TÍPICAS · EJEMPLO',
              [('Objetivo', '+8%', UP), ('Pérdida diaria máx.', '5%', DN), ('Pérdida total máx.', '10%', DN)], y=470, rh=130, stagger=dr * .22)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .1), t, a_('ejemplo', .1), 'CUENTA DE $25,000',
              [('Ganar', '$2,000', UP), ('Máx. en un día', '−$1,250', DN), ('Nunca bajar de', '$22,500', DN)], y=470, rh=130, stagger=de * .25)
    eq_card(fr, [('SI PASAS', MUTE, 30, 1), ('Cuenta fondeada', TXT, 62, 1), ('te quedas con un %', TXT, 50, 1), ('común: 80–90%', UP, 44, 1)],
            fade(t, a_('pasa', .75), a_('pasa', 1) + .1), y=500)
    eq_card(fr, [('CADA FIRMA ES DISTINTA', GOLD, 30, 1), ('días mínimos · noticias', TXT, 46, 1), ('consistencia · retiros', TXT, 46, 1),
                 ('léelas antes de pagar', GOLD, 40, clamp((t - a_('cada', .6)) / .2))], fade(t, a_('cada', 0), a_('cada', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Order Block', TXT, 76, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=540)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('reglas', .3), .7), ('pop', a_('reglas', .5), .7), ('pop', a_('reglas', .7), .7), ('ding', a_('ejemplo', .5), .6),
           ('pop', a_('trailing', .15), .7), ('boom', a_('pasa', .5), .7), ('ding', a_('pasa', .8), .7), ('pop', a_('cada', .3), .7),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Cuentas fondeadas'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l18', frames=[float(x) for x in sys.argv[2:]], num=18, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('reto', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l18_v.mp4', num=18, title=TITLE)
        mux('l18_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L18_cuentas_fondeadas.mp4')
