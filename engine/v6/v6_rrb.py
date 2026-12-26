import sys
from lib6 import *
import lib6, audio5
NAME = 'RRB'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 8, 4203, 1), ('base', 6, 4196.8, 1), ('in', 4, 4200.0, .8), ('dip', 4, 4197.3, .9), ('run', 12, 4210.6, 1.1), ('x', 10, 4207, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4202, [(c, p, v) for _, c, p, v in K], seed=105, sig=.5, tf=5, t0='08:00')
iE = E['in']; iT = E['run'] - 1
S.m[iE * 5:iT * 5] = np.clip(S.m[iE * 5:iT * 5], 4196.2, 4209.6)
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
ENT, SL, TP = 4200.0, 4195.0, 4210.0
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, iE), (a_('ejemplo', .35), iE), (a_('ejemplo', 1), iT + 1), (a_('promo', 0), S.N), (T, S.N)]
P.nvis_k = [(0, 46)]; P.view_k = [(0, 45)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P.draw(fr, t, extra=(4192, 4213))
    kp = fade(t, a_('r', .1), a_('error', 0) + .1)
    P.position(fr, 'long', iE, ENT, SL, TP, kp, i1=iT + 3, qty_label='20 oz', grow=clamp((t - a_('r', .1)) / .5))
    km = fade(t, a_('r', .45), a_('mide', 0))
    P.measure(fr, iE - 3, ENT, iE - 3, SL, km, grow=clamp((t - a_('r', .45)) / .4), unit='USD', mult=20, dec=0)
    pill(fr, '1R = $100', P.X(iE - 3), P.Y(SL) + 70, BLUE, WHITE, 30, km * clamp((t - a_('r', .75)) / .2), 'black')
    kr = fade(t, a_('rb', .4), a_('ejemplo', .1))
    P.measure(fr, iE - 3, ENT, iE - 3, TP, kr, grow=clamp((t - a_('rb', .4)) / .4), unit='USD', mult=20, dec=0)
    if P.tau_now > iT + .9:
        kt = fade(t, a_('ejemplo', .95), a_('porque', 0))
        P.marker(fr, iT, S.c[iT, 1], '+2R', UP, kt, below=False)
    cards = max(fade(t, a_('mide', 0), a_('mide', 1) + .1, .35), fade(t, a_('porque', 0), a_('error', 1) + .1, .35), fade(t, a_('promo', 0), T + 1, .35),
                fade(t, a_('hook', 0), a_('hook', 1) + .1, .35))
    dim(fr, cards)
    two_col(fr, fade(t, a_('hook', .1), a_('hook', 1) + .1), t, a_('hook', .1), ('TRADER A', ['ganó $500', 'arriesgaba', '$100']),
            ('TRADER B', ['ganó $500', 'arriesgaba', '$1,000']), y=480, lc=BLUE, rc=GOLD)
    eq_card(fr, [('CADA RESULTADO EN R', MUTE, 30, 1), ('+$200 = +2R', UP, 66, 1), ('−$100 = −1R', DN, 66, clamp((t - a_('mide', .5)) / .2)),
                 ('con 1R = $100', MUTE, 34, 1)], fade(t, a_('mide', 0), a_('mide', 1) + .1), y=500)
    two_col(fr, fade(t, a_('porque', 0), a_('porque', 1) + .1), t, a_('porque', .25), ('TRADER A', ['1R = $100', '+$500', '= +5R']),
            ('TRADER B', ['1R = $1,000', '+$500', '= +0.5R']), y=480, lc=UP, rc=GOLD)
    de = L.S['error'][1] - L.S['error'][0]
    rows_card(fr, fade(t, a_('error', 0), a_('error', 1) + .1), t, a_('error', .1), 'ALEJAR EL STOP · MISMO OBJETIVO',
              [('Stop', '$5 → $10', DN), ('1R (20 oz)', '$100 → $200', DN), ('R:B', '1:2 → 1:1', DN)], y=470, rh=130, stagger=de * .2)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Win rate', TXT, 70, 1), ('vs R:B', TXT, 70, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .5), .7), ('pop', a_('r', .1), .8), ('ding', a_('r', .75), .7), ('pop', a_('mide', .1), .7), ('pop', a_('mide', .5), .7),
           ('ding', a_('rb', .6), .7), ('boom', a_('ejemplo', .95), .7), ('pop', a_('porque', .3), .7), ('ding', a_('porque', .8), .7), ('boom', a_('error', .1), .6),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Qué es la R y el R:B'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l15', frames=[float(x) for x in sys.argv[2:]], num=15, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('r', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l15_v.mp4', num=15, title=TITLE)
        mux('l15_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L15_que_es_r_rb.mp4')
