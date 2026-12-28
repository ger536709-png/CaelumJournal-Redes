import sys
from lib6 import *
import lib6, audio5
NAME = 'DRAWDOWN'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 5, 10000, 1), ('dn', 9, 9000, 1.1), ('up', 12, 10000, 1), ('x', 4, 10060, .8)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(9920, [(c, p, v) for _, c, p, v in K], seed=117, sig=28, tf=5, t0='00:00', dec=0)
iP, iL, iR = E['pre'], E['dn'], E['up']
S.m[:iP * 5 + 1] = np.minimum(S.m[:iP * 5 + 1], 10000)
S.m[iP * 5:iR * 5] = np.clip(S.m[iP * 5:iR * 5], 9000, 9998)
S.m[iP * 5] = 10000; S.m[iL * 5] = 9000
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
S.time = lambda i: f"día {i + 1}"
P = Platform(S, 'CUENTA', 'Balance en USD', '1 vela = 1 día')
P.tau_k = [(0, 1), (a_('que', 0), iP), (a_('ejemplo', .35), iL), (a_('ejemplo', .55), iL), (a_('ejemplo', .95), iR), (a_('tabla', 0), S.N), (T, S.N)]
P.nvis_k = [(0, 32)]; P.view_k = [(0, 31)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(8850, 10150))
    kq = fade(t, a_('que', .1), a_('tabla', 0) + .1)
    P.hline(fr, 10000, BLUE, 'MÁXIMO $10,000', kq)
    if P.tau_now > iL:
        kd = fade(t, a_('que', .5), a_('tabla', 0) + .1)
        P.measure(fr, iP, 10000, iP, 9000, kd * clamp((t - a_('ejemplo', .3)) / .1), grow=clamp((t - a_('ejemplo', .3)) / .3), unit='USD')
        P.hline(fr, 9000, DN, '−10%', fade(t, a_('ejemplo', .3), a_('tabla', 0) + .1))
    if P.tau_now > iL + 1:
        P.measure(fr, iR - 1, 9000, iR - 1, 10000, fade(t, a_('ejemplo', .6), a_('tabla', 0) + .1), grow=clamp((t - a_('ejemplo', .6)) / .35), unit='USD')
        pill(fr, '+11.1%', P.X(iR - 1), P.Y(9500), UP, WHITE, 34, fade(t, a_('ejemplo', .85), a_('tabla', 0) + .1), 'black')
    cards = max(fade(t, a_('tabla', 0), a_('fondeo', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35), fade(t, a_('hook', .1), a_('hook', 1) + .1, .35))
    dim(fr, cards)
    two_col(fr, fade(t, a_('hook', .1), a_('hook', 1) + .1), t, a_('hook', .1), ('PIERDES', ['−50%']), ('NECESITAS', ['+100%']), y=560, lc=DN, rc=GOLD)
    dt = L.S['tabla'][1] - L.S['tabla'][0]
    rows_card(fr, fade(t, a_('tabla', 0), a_('por', 1) + .1), t, a_('tabla', 0), 'PIERDES → NECESITAS PARA VOLVER',
              [('−10%', '+11%', UP), ('−20%', '+25%', GOLD), ('−30%', '+43%', GOLD), ('−50%', '+100%', DN)], y=420, rh=124, stagger=dt * .22)
    two_col(fr, fade(t, a_('riesgo', 0), a_('riesgo', 1) + .1), t, a_('riesgo', .3), ('1% POR TRADE', ['10 pérdidas', 'seguidas', '≈ −10%']),
            ('5% POR TRADE', ['10 pérdidas', 'seguidas', '≈ −40%']), y=480, lc=UP, rc=DN)
    eq_card(fr, [('CUENTAS FONDEADAS', MUTE, 30, 1), ('El drawdown', TXT, 62, 1), ('tiene límite', TXT, 62, 1), ('si lo tocas, pierdes la cuenta', DN, 36, 1)],
            fade(t, a_('fondeo', 0), a_('fondeo', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Cómo funcionan', TXT, 64, 1), ('las cuentas fondeadas', TXT, 56, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .3), .7), ('pop', a_('que', .1), .7), ('boom', a_('ejemplo', .3), .7), ('ding', a_('ejemplo', .85), .7),
           ('pop', a_('tabla', .25), .6), ('pop', a_('tabla', .5), .6), ('boom', a_('tabla', .8), .7), ('pop', a_('riesgo', .3), .7), ('boom', a_('fondeo', .1), .6),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'El drawdown'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l17', frames=[float(x) for x in sys.argv[2:]], num=17, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l17_v.mp4', num=17, title=TITLE)
        mux('l17_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L17_drawdown.mp4')
