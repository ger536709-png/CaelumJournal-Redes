import sys
from lib6 import *
import lib6, audio5
NAME = 'GESTION'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 8, 4197.8, 1), ('in', 4, 4200, .8), ('a', 5, 4205.6, 1), ('h1', 3, 4204.7, .7), ('b', 5, 4210, 1), ('h2', 3, 4208.8, .7), ('c', 5, 4212.5, 1), ('dn', 4, 4206, 1.2), ('x', 6, 4205, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4199, [(c, p, v) for _, c, p, v in K], seed=167, sig=.4, tf=5, t0='08:00')
iE, iA, iH1, iH2, iC = E['in'], E['a'], E['h1'], E['h2'], E['c']
S.m[iE * 5:iA * 5] = np.clip(S.m[iE * 5:iA * 5], 4198.2, 4205.4); S.m[iA * 5] = 4205.6
S.m[iA * 5:iH1 * 5 + 1] = np.maximum(S.m[iA * 5:iH1 * 5 + 1], 4204.5); S.m[(iH1 - 1) * 5 + 2] = 4204.5
S.m[iH1 * 5:iH2 * 5 + 1] = np.maximum(S.m[iH1 * 5:iH2 * 5 + 1], 4208.6); S.m[(iH2 - 1) * 5 + 2] = 4208.6
S.m[iH1 * 5:iH1 * 5 + 10] = np.maximum(S.m[iH1 * 5:iH1 * 5 + 10], np.linspace(4204.7, 4206.5, 10))
S.m[iH2 * 5:iC * 5] = np.maximum(S.m[iH2 * 5:iC * 5], 4208.8)
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
iX = next(i for i in range(iC, S.N) if S.c[i, 2] <= 4208.0)
STEPS = [(iE, 4195.0), (iA, 4200.0), (iH1 + 1, 4204.0), (iH2 + 1, 4208.0)]
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, iE), (a_('tres', 1), iE), (a_('be', .5), iA + 1), (a_('trail', .1), iA + 1), (a_('trail', .9), iH2 + 2), (a_('ejemplo', .3), iH2 + 2), (a_('ejemplo', .8), iX + 1), (T, S.N)]
P.nvis_k = [(0, 44)]; P.view_k = [(0, 43)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def stopline(fr, a):
    if a <= 0: return
    n = int(P.tau_now); pts = []
    for k, (i0, lv) in enumerate(STEPS):
        i1 = STEPS[k + 1][0] if k + 1 < len(STEPS) else iX + 1
        i1 = min(i1, n)
        if i1 <= i0: break
        pts += [(P.X(i0) - P.sp / 2, P.Y(lv)), (P.X(i1) - P.sp / 2, P.Y(lv))]
    if len(pts) < 2: return
    arr = np.array(pts, np.int32)
    ov(fr, a, lambda o: cv2.polylines(o, [arr], False, DN, 3, cv2.LINE_AA))
    pill(fr, f"stop {fmt(P.P(pts[-1][1]), 0)}", pts[-1][0] + 8, pts[-1][1] + 30, DN, WHITE, 22, a, 'xb', 'l', 14)
def scene(fr, t):
    P.draw(fr, t, extra=(4192, 4215))
    kp = fade(t, a_('hook', .3), a_('regla', 0) + .1)
    P.hline(fr, 4200.0, (200, 200, 205), 'ENTRADA 4,200', kp * .9, x0=P.X(iE - 1), dash=True, tag=False)
    P.hline(fr, 4210.0, UP, 'OBJETIVO 4,210', kp * .8 * (1 if t < a_('trail', 0) else 0), x0=P.X(iE - 1), tag=False)
    stopline(fr, kp)
    if P.tau_now > iA:
        P.marker(fr, iA - 1, S.c[iA - 1, 1], '+1R · MITAD FUERA', GOLD, fade(t, a_('parcial', .1), a_('regla', 0) + .1), below=False)
    if P.tau_now > iX + .5:
        P.marker(fr, iX, 4208.0, 'SALE EN 4,208', UP, fade(t, a_('ejemplo', .8), a_('regla', 0) + .1), below=True)
    cards = max(fade(t, a_('tres', 0), a_('tres', 1) + .1, .35), fade(t, a_('cuenta', 0), a_('regla', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    dt = L.S['tres'][1] - L.S['tres'][0]
    rows_card(fr, fade(t, a_('tres', 0), a_('tres', 1) + .1), t, a_('tres', 0), '3 HERRAMIENTAS',
              [('Stop a la entrada', 'breakeven', BLUE), ('Cerrar una parte', 'parciales', GOLD), ('Stop que sigue', 'trailing', UP)], y=470, rh=130, stagger=dt * .25)
    dc = L.S['cuenta'][1] - L.S['cuenta'][0]
    rows_card(fr, fade(t, a_('cuenta', 0), a_('cuenta', 1) + .1), t, a_('cuenta', 0), 'ORO · 20 OZ · 1R = $100',
              [('10 oz en +$5 (4,205)', '+$50', UP), ('10 oz en +$8 (4,208)', '+$80', UP), ('Total', '+$130 = +1.3R', UP)], y=470, rh=130, stagger=dc * .25)
    eq_card(fr, [('LA REGLA', MUTE, 30, 1), ('Decide antes', TXT, 66, 1), ('de entrar', TXT, 66, 1), ('y no la cambies por miedo', BLUE, 38, clamp((t - a_('regla', .5)) / .2))],
            fade(t, a_('regla', 0), a_('regla', 1) + .1), y=500)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Correlación entre', TXT, 62, 1), ('instrumentos', TXT, 62, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .3), .7), ('pop', a_('tres', .3), .6), ('pop', a_('tres', .55), .6), ('pop', a_('tres', .8), .6), ('ding', a_('be', .55), .7),
           ('ding', a_('parcial', .2), .7), ('pop', a_('trail', .4), .7), ('pop', a_('trail', .8), .7), ('boom', a_('ejemplo', .85), .7), ('ding', a_('cuenta', .8), .7),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Gestión de la posición'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l21', frames=[float(x) for x in sys.argv[2:]], num=21, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('tres', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l21_v.mp4', num=21, title=TITLE)
        mux('l21_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L21_gestion_posicion.mp4')
