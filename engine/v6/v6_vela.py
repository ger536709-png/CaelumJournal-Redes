import sys
from lib6 import *
import lib6, audio5
NAME = 'VELA'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre1', 12, 4206, 1), ('pre2', 12, 4198, 1), ('pre3', 12, 4203, 1), ('hook', 6, 4200, 1), ('mid', 40, 4202, .9),
     ('r0', 6, 4194, 1.1), ('r1', 1, 4196.5, .5), ('r2', 8, 4204, 1), ('x', 30, 4206, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4202, [(c, p, v) for _, c, p, v in K], seed=19, sig=.6, tf=5, t0='06:00')
# vela martillo inyectada en el barrido
iH = E['r1'] - 1
o = S.c[iH - 1][3]; S.c[iH] = [o, o + .9, 4188.4, 4196.5]
S.m[iH * 5:(iH + 1) * 5 + 1] = np.interp(np.linspace(0, 1, 6), [0, .2, .55, .8, 1], [o, o + .9, 4188.4, 4195.0, 4196.5])
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, 40), (a_('hook', 1), E['hook']), (a_('rechazo', 0), E['r0']), (a_('rechazo', .35), E['r1']), (a_('rechazo', 1), E['r1'] + 4),
           (a_('contexto', 1), E['r2']), (T, E['x'])]
P.nvis_k = [(0, 40)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)

def anatomy(fr, a, t):
    if a <= 0: return
    glass(fr, 70, 440, 940, 760, 36, a)
    red = ss(U(t, 'roja', .05, .3)); col = mixc(UP, DN, red)
    yH, yL = 530, 1110; yO = lerp(930, 680, red); yC = lerp(680, 930, red); cx = 380; bw = 190
    wick_hl = clamp(U(t, 'mechas', 0, .2)) * (1 - ss(U(t, 'rechazo', 0, .3)))
    wc = mixc(col, GOLD, wick_hl)
    ov(fr, a, lambda o_: cv2.line(o_, (cx, yH), (cx, yL), wc, 10 if wick_hl > 0 else 7, cv2.LINE_AA))
    ov(fr, a, lambda o_: cv2.rectangle(o_, (cx - bw // 2, int(min(yO, yC))), (cx + bw // 2, int(max(yO, yC))), col, -1))
    labs = [('MÁXIMO', yH, UP, .45), ('APERTURA', yO, BLUE, .25), ('CIERRE', yC, BLUE, .82), ('MÍNIMO', yL, DN, .62)]
    for s, y, c, f in labs:
        k = clamp((t - a_('ohlc', f)) / .25) * a
        lib5.dline(fr, cx + bw // 2 + 20, y, 690, (110, 110, 120), 2, 8, 6, k)
        pill(fr, s, 830, y, c, WHITE, 28, k, 'black')
    kb = fade(t, a_('verde', .3), a_('roja', 1) + .3) * a
    if kb > 0:
        x0 = cx - bw // 2 - 40
        ov(fr, kb, lambda o_: (cv2.line(o_, (x0, int(min(yO, yC))), (x0, int(max(yO, yC))), TXT, 3), cv2.line(o_, (x0, int(min(yO, yC))), (x0 + 16, int(min(yO, yC))), TXT, 3),
                                cv2.line(o_, (x0, int(max(yO, yC))), (x0 + 16, int(max(yO, yC))), TXT, 3)))
        text(fr, 'CUERPO', 'mono', 24, TXT, x0 - 18, (yO + yC) / 2 + 8, 'r', kb, sp=2)
    km = fade(t, a_('mechas', .05), a_('mechas', 1) + .2) * a
    if km > 0:
        text(fr, 'MECHA', 'mono', 24, GOLD, cx - 30, (yH + min(yO, yC)) / 2 + 8, 'r', km, sp=2)
        text(fr, 'MECHA', 'mono', 24, GOLD, cx - 30, (yL + max(yO, yC)) / 2 + 8, 'r', km, sp=2)
    tag = 'ALCISTA' if red < .5 else 'BAJISTA'
    pill(fr, tag, 380, 1160, UP if red < .5 else DN, WHITE, 30, fade(t, a_('verde', .2), a_('mechas', 0) + .1) * a, 'black')
from lib5 import mixc

SM = Series(4200, [(4, 4203, 1), (4, 4198, 1), (4, 4206, 1)], seed=8, sig=.5, tf=5)
def merge(fr, a, t):
    if a <= 0: return
    glass(fr, 70, 440, 940, 760, 36, a)
    text(fr, '12 VELAS DE 5 MIN', 'mono', 24, MUTE, 300, 510, 'c', a, sp=2); text(fr, '1 VELA DE 1 HORA', 'mono', 24, MUTE, 820, 510, 'c', a, sp=2)
    cs = SM.c; lo, hi = cs[:, 2].min(), cs[:, 1].max()
    Y = lambda p: 1120 - (p - lo) / (hi - lo) * 520
    k = ss(U(t, 'tf', .45, .85))
    for i, (o_, h_, l_, c_) in enumerate(cs):
        x = lerp(110 + i * 34, 820, k); c = UP if c_ >= o_ else DN
        ki = clamp((t - a_('tf', .05) - i * .08) / .15) * a * (1 - k * .9)
        ov(fr, ki, lambda q: (cv2.line(q, (int(x), int(Y(h_))), (int(x), int(Y(l_))), c, 2, cv2.LINE_AA),
                              cv2.rectangle(q, (int(x - 11), int(min(Y(o_), Y(c_)))), (int(x + 11), int(max(Y(o_), Y(c_)) + 2)), c, -1)))
    O, Hh, Ll, C = cs[0][0], cs[:, 1].max(), cs[:, 2].min(), cs[-1][3]; c = UP if C >= O else DN; kk = clamp(k * 1.3 - .2) * a
    ov(fr, kk, lambda q: (cv2.line(q, (820, int(Y(Hh))), (820, int(Y(Ll))), c, 6, cv2.LINE_AA),
                          cv2.rectangle(q, (750, int(min(Y(O), Y(C)))), (890, int(max(Y(O), Y(C)))), c, -1)))
    text(fr, '12 × 5m = 1 × 1h', 'black', 46, TXT, W / 2, 1170, 'c', clamp((t - a_('tf', .85)) / .2) * a)

def scene(fr, t):
    cards = max(fade(t, a_('ohlc', 0), a_('mechas', 1) + .1, .35), fade(t, a_('tf', 0), a_('tf', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35))
    P.draw(fr, t)
    # hook: resaltar la vela actual
    kh = fade(t, a_('hook', .3), a_('hook', 1) + .1)
    if kh > 0:
        i = int(P.tau_now) - 1; c = S.c[i]
        P.zone(fr, c[2] - .4, c[1] + .4, i, i, BLUE, kh, None, .12)
        pill(fr, 'compradores vs vendedores', P.X(i) - 200, P.Y(c[1]) - 60, (40, 40, 48), WHITE, 26, kh, 'black')
    kr = fade(t, a_('rechazo', .3), a_('contexto', 1) + .1)
    if kr > 0:
        c = S.c[iH]
        P.zone(fr, c[2] - .4, min(c[0], c[3]) - .1, iH, iH, GOLD, kr, None, .18)
        pill(fr, 'RECHAZO', P.X(iH), P.Y(c[2]) + 50, GOLD, INK, 28, kr, 'black')
    kc = fade(t, a_('contexto', 0), a_('contexto', 1) + .1)
    P.hline(fr, 4189, BLUE, 'SOPORTE', kc, x0=P.X(iH - 30))
    pill(fr, '¿DÓNDE aparece?', W / 2, 430, BLUE, WHITE, 34, fade(t, a_('contexto', .45), a_('contexto', 1) + .1), 'black')
    dim(fr, cards)
    anatomy(fr, fade(t, a_('ohlc', 0), a_('mechas', 1) + .1), t)
    merge(fr, fade(t, a_('tf', 0), a_('tf', 1) + .1), t)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Spread, comisión', TXT, 70, 1), ('y swap', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('ohlc', f), .8) for f in (.25, .45, .62, .82)]
    ev += [('boom', a_('roja', .05), .6), ('pop', a_('mechas', .05), .8), ('ding', a_('rechazo', .35), .7), ('boom', a_('tf', .85), .7),
           ('pop', a_('contexto', .45), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Cómo leer una vela'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l6', frames=[float(x) for x in sys.argv[2:]], num=6, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('ohlc', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l6_v.mp4', num=6, title=TITLE)
        mux('l6_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L06_vela_japonesa.mp4')
