import sys
from lib6 import *
import lib6, audio5
NAME = 'TEMPORAL'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
def mk(start, K, seed, sig, tf, t0):
    E = {}; n = 0
    for k, c, *_ in K: n += c; E[k] = n
    return Series(start, [(c, p, v) for _, c, p, v in K], seed=seed, sig=sig, tf=tf, t0=t0, dec=0), E
S4, E4 = mk(4300, [('a', 6, 4255, 1), ('b', 4, 4280, .9), ('c', 6, 4215, 1), ('d', 4, 4245, .9), ('e', 7, 4170, 1.1), ('f', 5, 4212, .9)], 301, 1.0, 240, '00:00')
S1, E1 = mk(4172, [('a', 8, 4195, 1), ('b', 4, 4186, .8), ('c', 8, 4214, 1), ('d', 4, 4205, .8), ('e', 8, 4236, 1)], 302, .55, 60, '00:00')
S15, E15 = mk(4226, [('a', 8, 4238, 1), ('b', 5, 4245, .8), ('c', 5, 4236, 1), ('d', 10, 4221, 1.1), ('e', 8, 4206, 1)], 303, .28, 15, '09:00')
for S_, hi in ((S1, 4246), (S15, 4247)):
    S_.m = np.minimum(S_.m, hi)
    S_.c = np.array([[S_.m[i * S_.tf], S_.m[i * S_.tf:(i + 1) * S_.tf + 1].max(), S_.m[i * S_.tf:(i + 1) * S_.tf + 1].min(), S_.m[(i + 1) * S_.tf]] for i in range(S_.N)])
ZL, ZH = 4230, 4248
S4.time = lambda i: f"día {i // 6 + 1}"
P4 = Platform(S4, 'XAUUSD', 'dirección', '4H'); P1 = Platform(S1, 'XAUUSD', 'zona', '1H'); P15 = Platform(S15, 'XAUUSD', 'entrada', '15m')
iEn = E15['c']
P15.tau_k = [(0, 6), (a_('hook', .6), 13), (a_('entrada', 0), 13), (a_('entrada', .8), S15.N), (T, S15.N)]
P4.tau_k = [(0, 20), (a_('que', 0), 20), (a_('dir', .9), S4.N), (T, S4.N)]
P1.tau_k = [(0, 6), (a_('zona', 0), 6), (a_('zona', .9), S1.N), (T, S1.N)]
for P_ in (P4, P1, P15): P_.nvis_k = [(0, 40)]; P_.view_k = [(0, 39)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    if t < a_('hook', .55) or a_('entrada', 0) <= t < a_('factor', 0) or t >= a_('error', 0): P = P15
    elif t < a_('zona', 0): P = P4
    else: P = P1
    P.draw(fr, t, extra=(4300,) if P is P4 else ((ZH + 4, 4200) if P is P15 else (ZH + 4,)))
    if P is P15 and t < a_('hook', .55):
        pill(fr, '¿COMPRA PERFECTA?', P.px0 + 20, P.py0 + 30, UP, WHITE, 26, fade(t, a_('hook', .1), a_('hook', .55)), 'black', 'l', 18)
    if P is P4:
        pill(fr, 'SESGO BAJISTA', P.px0 + 20, P.py0 + 30, DN, WHITE, 26, fade(t, a_('dir', .6), a_('zona', 0)), 'black', 'l', 18)
        if P.tau_now > E4['d']: P.marker(fr, E4['d'] - 1, S4.c[E4['d'] - 1, 1], 'MÁX. MÁS BAJO', DN, fade(t, a_('dir', .2), a_('zona', 0)), below=False)
        if P.tau_now > E4['e']: P.marker(fr, E4['e'] - 1, S4.c[E4['e'] - 1, 2], 'MÍN. MÁS BAJO', DN, fade(t, a_('dir', .4), a_('zona', 0)), below=True)
        P.zone(fr, ZL, ZH, E4['c'], None, GOLD, fade(t, a_('dir', .8), a_('zona', 0)), 'ZONA')
    if P is P1:
        P.zone(fr, ZL, ZH, 0, None, GOLD, fade(t, a_('zona', .3), a_('entrada', 0)), 'ZONA DE VENTA (de 4H)')
    if P is P15 and t >= a_('entrada', 0):
        ke = fade(t, a_('entrada', 0), a_('factor', 0))
        P.zone(fr, ZL, ZH, 0, None, GOLD, ke * .8, 'ZONA')
        if P.tau_now > iEn + .5: P.position(fr, 'short', iEn, 4236, 4251, 4206, ke, i1=S15.N - 1, grow=U(t, 'entrada', .35, .6))
    cards = max(fade(t, a_('tres', 0), a_('tres', 1) + .1, .35), fade(t, a_('factor', 0), T + 1, .35))
    dim(fr, cards)
    eq_card(fr, [('DE ARRIBA HACIA ABAJO', MUTE, 30, 1), ('Grande', TXT, 66, 1), ('↓', MUTE, 44, 1), ('chica', TXT, 66, 1)], fade(t, a_('que', 0), a_('que', .5)), y=480)
    dt = L.S['tres'][1] - L.S['tres'][0]
    rows_card(fr, fade(t, a_('tres', 0), a_('tres', 1) + .1), t, a_('tres', 0), '3 TEMPORALIDADES',
              [('4H · dirección', 'sesgo', BLUE), ('1H · zona', 'dónde', GOLD), ('15m · entrada', 'cuándo', UP)], y=470, rh=130, stagger=dt * .22)
    eq_card(fr, [('GUÍA COMÚN', MUTE, 30, 1), ('×4 a ×6', BLUE, 80, 1), ('entre una y otra', TXT, 44, 1), ('4H → 1H → 15m', GOLD, 44, clamp((t - a_('factor', .4)) / .2))],
            fade(t, a_('factor', 0), a_('factor', 1) + .1), y=480)
    eq_card(fr, [('EL ERROR', DN, 30, 1), ('Bajar a 1 minuto', TXT, 60, 1), ('y comprar todo', TXT, 60, 1), ('contra la grande', DN, 40, clamp((t - a_('error', .5)) / .2))],
            fade(t, a_('error', 0), a_('error', 1) + .1), y=500)
    eq_card(fr, [('LA REGLA', MUTE, 30, 1), ('La grande: dirección', TXT, 56, 1), ('La chica: momento', TXT, 56, clamp((t - a_('regla', .45)) / .2))],
            fade(t, a_('regla', 0), a_('regla', 1) + .1), y=520)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Sesgos que', TXT, 62, 1), ('te hacen perder', TXT, 62, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .15), .7), ('boom', a_('hook', .6), .7), ('pop', a_('tres', .3), .6), ('pop', a_('tres', .55), .6), ('pop', a_('tres', .8), .6),
           ('ding', a_('dir', .6), .6), ('ding', a_('zona', .35), .6), ('ding', a_('entrada', .4), .7), ('pop', a_('factor', .2), .6), ('boom', a_('error', .6), .6),
           ('ding', a_('regla', .2), .7), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Temporalidades: de grande a chica'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l23', frames=[float(x) for x in sys.argv[2:]], num=23, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l23_v.mp4', num=23, title=TITLE)
        mux('l23_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L23_temporalidades.mp4')
