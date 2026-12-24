import sys
from lib6 import *
import lib6, audio5
NAME = 'TENDENCIA'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 6, 4180, 1), ('l1', 6, 4176, 1), ('h1', 8, 4188, 1), ('l2', 6, 4182, 1), ('h2', 8, 4195, 1), ('l3', 6, 4188.5, 1),
     ('h3', 8, 4203, 1), ('l4', 6, 4196, 1), ('h4', 7, 4207, 1), ('dn', 10, 4190, 1.1), ('x', 14, 4193, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4182, [(c, p, v) for _, c, p, v in K], seed=61, sig=.5, tf=5, t0='06:00')
def piv(k, hi):
    a, b = max(0, E[k] - 3), min(S.N, E[k] + 2)
    j = (np.argmax(S.c[a:b, 1]) if hi else np.argmin(S.c[a:b, 2])) + a
    return j, (S.c[j][1] if hi else S.c[j][2])
PIV = [(k, piv(k, k[0] == 'h'), lab) for k, lab in (('l1', 'L'), ('h1', 'H'), ('l2', 'HL'), ('h2', 'HH'), ('l3', 'HL'), ('h3', 'HH'), ('l4', 'HL'), ('h4', 'HH'))]
P2 = dict((k, v) for k, v, _ in PIV)
jh2, ph2 = P2['h2']; jl4, pl4 = P2['l4']
iB = next(i for i in range(P2['l3'][0], S.N) if S.c[i][1] > ph2)
iC = next(i for i in range(P2['h4'][0], S.N) if S.c[i][2] < pl4)
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, E['h1']), (a_('alcista', .95), E['l3']), (a_('bos', .1), E['l3']), (a_('bos', .6), iB + 2), (a_('bos', 1), E['h4']),
           (a_('choch', .1), E['h4']), (a_('choch', .55), iC + 2), (a_('choch', 1), iC + 4), (T, E['x'])]
P.nvis_k = [(0, 64)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def zig(fr, a, x, y, w, h, pts, col, title):
    if a <= 0: return
    glass(fr, x, y, w, h, 30, a)
    text(fr, title, 'black', 40, col, x + w / 2, y + 70, 'c', a)
    xs = np.linspace(x + 50, x + w - 50, len(pts)); ys = [y + h - 50 - p * (h - 150) for p in pts]
    q = np.array([[int(a1), int(b1)] for a1, b1 in zip(xs, ys)], np.int32)
    ov(fr, a, lambda o: cv2.polylines(o, [q], False, col, 6, cv2.LINE_AA))
    for i, (a1, b1) in enumerate(zip(xs, ys)):
        ov(fr, a, lambda o: cv2.circle(o, (int(a1), int(b1)), 9, WHITE, -1, cv2.LINE_AA))
def scene(fr, t):
    P.draw(fr, t, extra=(4174, 4209))
    kl = fade(t, a_('alcista', .1), a_('tf', 0) + .1)
    for k, (j, p), lab in PIV:
        if P.tau_now > j + 1.5:
            hi = k[0] == 'h'; col = UP if lab in ('HH', 'HL') else (150, 150, 158)
            pill(fr, lab, P.X(j), P.Y(p) + (-34 if hi else 34), col, WHITE, 22, kl, 'black', 'c', 12)
    kb = fade(t, a_('bos', .1), a_('tf', 0) + .1)
    P.hline(fr, ph2, UP, None, kb, x0=P.X(jh2), tag=False)
    if P.tau_now > iB + .8: pill(fr, 'BOS', P.X(iB) + 50, P.Y(ph2) + 34, UP, WHITE, 26, kb, 'black')
    kc = fade(t, a_('choch', .1), a_('tf', 0) + .1)
    P.hline(fr, pl4, DN, None, kc, x0=P.X(jl4), tag=False)
    if P.tau_now > iC + .8: pill(fr, 'CHoCH', P.X(iC) + 20, P.Y(pl4) + 70, DN, WHITE, 26, kc, 'black')
    cards = max(fade(t, a_('bajista', 0), a_('lateral', 1) + .1, .35), fade(t, a_('tf', 0), a_('error', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    zig(fr, fade(t, a_('bajista', 0), a_('lateral', 1) + .1), 70, 460, 460, 560, [.95, .55, .8, .35, .6, .1], DN, 'BAJISTA')
    zig(fr, fade(t, a_('lateral', 0), a_('lateral', 1) + .1), 550, 460, 460, 560, [.2, .8, .22, .78, .18, .82], BLUE, 'RANGO')
    ktf = fade(t, a_('tf', 0), a_('tf', 1) + .1)
    zig(fr, ktf, 70, 460, 460, 560, [.8, .5, .65, .3, .45, .15], DN, '5 MIN')
    zig(fr, ktf * clamp((t - a_('tf', .3)) / .2), 550, 460, 460, 560, [.1, .45, .3, .7, .55, .9], UP, '1 HORA')
    eq_card(fr, [('ERROR TÍPICO', DN, 32, 1), ('"Ya bajó mucho,', TXT, 54, 1), ('ahora sí compro"', TXT, 54, 1),
                 ('bajar mucho no es razón para subir', MUTE, 34, clamp((t - a_('error', .55)) / .2))],
            fade(t, a_('error', 0), a_('error', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Liquidez y', TXT, 70, 1), ('barridos', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('alcista', .3), .8), ('pop', a_('bajista', .1), .8), ('pop', a_('lateral', .1), .8), ('ding', a_('bos', .6), .7),
           ('boom', a_('choch', .55), .7), ('pop', a_('tf', .3), .8), ('boom', a_('error', .55), .6), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Tendencia y estructura'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l11', frames=[float(x) for x in sys.argv[2:]], num=11, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('alcista', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l11_v.mp4', num=11, title=TITLE)
        mux('l11_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L11_tendencia_estructura.mp4')
