import sys
from lib6 import *
import lib6, audio5
NAME = 'FVGL'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre', 10, 4200.6, .8), ('c1', 1, 4201.5, 1), ('c2', 1, 4207, 1), ('c3', 1, 4208, 1), ('go', 5, 4211, 1), ('pb', 7, 4203.6, 1), ('up', 10, 4215, 1.1), ('x', 6, 4213.5, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4200, [(c, p, v) for _, c, p, v in K], seed=153, sig=.4, tf=5, t0='08:00')
i1 = E['c1'] - 1; i2 = i1 + 1; i3 = i1 + 2; iP = E['pb']
S.m[:i1 * 5 + 1] = np.clip(S.m[:i1 * 5 + 1], 4198.4, 4201.8)
S.m[i1 * 5:i1 * 5 + 6] = [4200.6, 4201.4, 4202.0, 4201.2, 4201.6, 4201.5]
S.m[i2 * 5:i2 * 5 + 6] = [4201.5, 4201.3, 4203.5, 4205.5, 4206.5, 4207.0]
S.m[i3 * 5:i3 * 5 + 6] = [4207.0, 4207.6, 4205.0, 4206.5, 4207.8, 4208.0]
S.m[(i3 + 1) * 5:(iP - 3) * 5] = np.maximum(S.m[(i3 + 1) * 5:(iP - 3) * 5], 4205.4)
S.m[(iP - 3) * 5:] = np.maximum(S.m[(iP - 3) * 5:], 4203.6); S.m[(iP - 1) * 5 + 3] = 4203.6
S.c = np.array([[S.m[i * 5], S.m[i * 5:(i + 1) * 5 + 1].max(), S.m[i * 5:(i + 1) * 5 + 1].min(), S.m[(i + 1) * 5]] for i in range(S.N)])
GL, GH = 4202.0, 4205.0
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, i1), (a_('hook', .3), i1), (a_('hook', .9), i3 + 1), (a_('hueco', 1), i3 + 1), (a_('regreso', .1), i3 + 1), (a_('regreso', 1), iP), (a_('bajista', 1), iP), (a_('ojo', .9), S.N), (T, S.N)]
Z0, Z1, Z2, Z3 = a_('tres', 0), a_('tres', .3), a_('regreso', 0), a_('regreso', .35)
P.nvis_k = [(0, 46), (Z0, 46), (Z1, 16), (Z2, 16), (Z3, 46)]; P.view_k = [(0, 45), (Z0, 45), (Z1, i3 + 5), (Z2, i3 + 5), (Z3, 45)]
def zoom(t): return clamp((t - Z0) / (Z1 - Z0)) * (1 - clamp((t - Z2) / (Z3 - Z2)))
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    z = eio(zoom(t)) if 'eio' in globals() else zoom(t)
    P.draw(fr, t, extra=(lerp(4196, 4199.5, z), lerp(4217, 4209.5, z)))
    kn = fade(t, a_('tres', .1), a_('hueco', .2))
    for k, i in enumerate((i1, i2, i3)):
        lab = str(k + 1); c = S.c[i]
        pill(fr, lab, P.X(i), P.Y(c[2]) + 40, BLUE, WHITE, 26, kn * clamp((t - a_('tres', .1) - k * .35) / .2), 'black')
    kw = fade(t, a_('tres', .55), a_('ejemplo', 1) + .1)
    P.hline(fr, GL, BLUE, 'MÁX. VELA 1', kw * clamp((t - a_('tres', .55)) / .2), x0=P.X(i1 - 1), dash=True)
    P.hline(fr, GH, BLUE, 'MÍN. VELA 3', kw * clamp((t - a_('tres', .75)) / .2), x0=P.X(i3 - 1), dash=True)
    kz = fade(t, a_('hueco', .05), a_('promo', 0) + .1)
    P.zone(fr, GL, GH, i2, None, GOLD, kz, None, .22)
    pill(fr, 'FVG', P.X(i2) - 34, P.Y((GL + GH) / 2), GOLD, INK, 26, kz, 'black', 'r')
    if P.tau_now > iP - .2:
        P.marker(fr, iP - 1, S.c[iP - 1, 2], 'RELLENA', GOLD, fade(t, a_('regreso', .85), a_('ejemplo', 0) + .1), below=True)
    cards = max(fade(t, a_('ejemplo', .05), a_('ejemplo', 1) + .1, .35), fade(t, a_('bajista', 0), a_('bajista', 1) + .1, .35), fade(t, a_('ojo', .3), a_('ojo', 1) + .1, .35),
                fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    de = L.S['ejemplo'][1] - L.S['ejemplo'][0]
    rows_card(fr, fade(t, a_('ejemplo', .05), a_('ejemplo', 1) + .1), t, a_('ejemplo', .05), 'ORO · FVG ALCISTA',
              [('Máximo de la vela 1', '4,202', BLUE), ('Mínimo de la vela 3', '4,205', BLUE), ('El hueco mide', '$3', GOLD)], y=470, rh=130, stagger=de * .28)
    two_col(fr, fade(t, a_('bajista', 0), a_('bajista', 1) + .1), t, a_('bajista', 0), ('ALCISTA', ['máx. vela 1', 'DEBAJO de', 'mín. vela 3']),
            ('BAJISTA', ['mín. vela 1', 'ARRIBA de', 'máx. vela 3']), y=480, lc=UP, rc=DN)
    eq_card(fr, [('OJO', DN, 30, 1), ('No todo hueco', TXT, 60, 1), ('se rellena', TXT, 60, 1), ('úsalo con estructura y niveles', BLUE, 36, clamp((t - a_('ojo', .6)) / .2))],
            fade(t, a_('ojo', .3), a_('ojo', 1) + .1), y=500)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Cómo manejar', TXT, 66, 1), ('la posición abierta', TXT, 56, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('boom', a_('hook', .7), .7), ('pop', a_('tres', .1), .6), ('pop', a_('tres', .45), .6), ('pop', a_('tres', .8), .6), ('ding', a_('hueco', .1), .7),
           ('pop', a_('regreso', .85), .8), ('ding', a_('ejemplo', .75), .6), ('pop', a_('bajista', .2), .7), ('boom', a_('ojo', .3), .6), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Fair Value Gap'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l20', frames=[float(x) for x in sys.argv[2:]], num=20, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('tres', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l20_v.mp4', num=20, title=TITLE)
        mux('l20_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L20_fair_value_gap.mp4')
