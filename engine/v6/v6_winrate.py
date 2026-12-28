import sys
from lib6 import *
import lib6, audio5
from eqlib import equity
NAME = 'WINRATE'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
SA = equity([-1, 2, -1, -1, 2, -1, 2, -1, -1, 2], seed=3)          # 4 de 10 a 1:2 -> +2R
SB = equity([.5, .5, -1, .5, .5, .5, -1, .5, -1, .5], seed=5)      # 7 de 10 a 0.5R -> +0.5R
PA = Platform(SA, 'TRADER A', 'acumulado en R', '4 de 10 · R:B 1:2')
PB = Platform(SB, 'TRADER B', 'acumulado en R', '7 de 10 · 0.5R')
for P_ in (PA, PB): P_.nvis_k = [(0, 12)]; P_.view_k = [(0, 11)]
PA.tau_k = [(0, .5), (a_('a', .05), .5), (a_('a', .9), 10), (T, 10)]
PB.tau_k = [(0, .5), (a_('b', .05), .5), (a_('b', .65), 10), (T, 10)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)
def scene(fr, t):
    P = PB if t >= a_('b', 0) else PA
    P.draw(fr, t, extra=(-2.5, 3))
    P.hline(fr, 0, MUTE, 'EMPIEZA EN 0R', .8, tag=False)
    if P is PA and PA.tau_now >= 10:
        P.marker(fr, 9, SA.c[9, 1], '+2R', UP, fade(t, a_('a', .85), a_('b', 0)), below=False)
    if P is PB and PB.tau_now >= 10:
        P.marker(fr, 9, SB.c[9, 1], '+0.5R', GOLD, fade(t, a_('b', .6), a_('min', 0)), below=False)
    cards = max(fade(t, a_('hook', 0), a_('dos', 1) + .1, .35), fade(t, a_('b', .7), a_('b', 1) + .1, .35), fade(t, a_('min', 0), a_('error', 1) + .1, .35),
                fade(t, a_('promo', 0), T + 1, .35))
    dim(fr, cards)
    two_col(fr, fade(t, a_('hook', .05), a_('hook', 1) + .1), t, a_('hook', .05), ('GANA 70%', ['y aun así', 'puede perder']),
            ('GANA 40%', ['y aun así', 'puede ganar']), y=520, lc=DN, rc=UP)
    eq_card(fr, [('LOS DOS JUNTOS', MUTE, 30, 1), ('WIN RATE', BLUE, 66, 1), ('×', MUTE, 44, 1), ('R:B', GOLD, 66, clamp((t - a_('dos', .5)) / .2))],
            fade(t, a_('dos', 0), a_('dos', 1) + .1), y=480)
    eq_card(fr, [('SI BAJA A 6 DE 10', MUTE, 30, 1), ('6 × 0.5R = 3R', TXT, 56, 1), ('− 4 pérdidas', TXT, 56, 1), ('= −1R', DN, 70, 1)],
            fade(t, a_('b', .72), a_('b', 1) + .1), y=480)
    dm = L.S['min'][1] - L.S['min'][0]
    rows_card(fr, fade(t, a_('min', 0), a_('min', 1) + .1), t, a_('min', .2), 'WIN RATE MÍNIMO = 1 ÷ (1 + R:B)',
              [('R:B 1:1', '50%', BLUE), ('R:B 1:2', '33%', BLUE), ('R:B 1:3', '25%', BLUE)], y=470, rh=130, stagger=dm * .2)
    rows_card(fr, fade(t, a_('costos', 0), a_('costos', 1) + .1), t, a_('costos', .05), 'RIESGO $100 · OBJETIVO $200',
              [('Sin costos', '33%', BLUE), ('Con $20 de costos', '40%', GOLD)], y=500, rh=140, stagger=.6)
    eq_card(fr, [('EL ERROR', DN, 30, 1), ('Cerrar ganancias', TXT, 60, 1), ('muy pronto', TXT, 60, 1),
                 ('ganas seguido… pero poquito', GOLD, 38, clamp((t - a_('error', .5)) / .2))], fade(t, a_('error', 0), a_('error', 1) + .1), y=500)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('El drawdown', TXT, 70, 1), ('y cómo se recupera', TXT, 56, 1), ('Síguenos para no perderla', BLUE, 36, 1)],
            fade(t, a_('cta', 0), T + 1), y=520)
def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('pop', a_('hook', .1), .7), ('pop', a_('dos', .5), .7), ('ding', a_('a', .88), .7), ('ding', a_('b', .6), .6), ('boom', a_('b', .8), .7),
           ('pop', a_('min', .3), .7), ('pop', a_('costos', .3), .7), ('boom', a_('error', .1), .6), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    return ev
TITLE = 'Win rate vs R:B'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l16', frames=[float(x) for x in sys.argv[2:]], num=16, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('a', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l16_v.mp4', num=16, title=TITLE)
        mux('l16_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L16_winrate_vs_rb.mp4')
