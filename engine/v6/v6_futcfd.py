import sys
from lib6 import *
import lib6, audio5
NAME = 'FUTCFD'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre1', 12, 4188, 1), ('pre2', 12, 4196, 1), ('pre3', 12, 4191, 1), ('hook', 8, 4197, 1), ('fu', 8, 4193, .9), ('tf', 10, 4199, .9),
     ('ve', 6, 4196, .9), ('cf', 8, 4202, .9), ('tc', 10, 4198, .9), ('co', 8, 4204, .9), ('fo', 8, 4200, .9), ('cu0', 2, 4200, .4),
     ('cu1', 8, 4206.4, 1), ('x', 20, 4203, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4192, [(c, p, v) for _, c, p, v in K], seed=33, sig=.6, tf=5, t0='06:00')
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
P.tau_k = [(0, 36), (a_('hook', 1), E['hook']), (a_('futuro', 1), E['fu']), (a_('tamfut', 1), E['tf']), (a_('vence', 1), E['ve']),
           (a_('cfd', 1), E['cf']), (a_('tamcfd', 1), E['tc']), (a_('costos', 1), E['co']), (a_('fondeo', 1), E['fo']),
           (a_('cual', .15), E['cu0']), (a_('cual', 1), E['cu1']), (T, E['x'])]
iC = E['cu0'] - 1
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)

def exchange(fr, a, t, t0):
    """bolsa central con muchos participantes"""
    if a <= 0: return
    glass(fr, 70, 450, 940, 720, 36, a); cx, cy = W / 2, 790
    for j in range(8):
        ang = j / 8 * 2 * math.pi - math.pi / 2; k = clamp((t - t0 - .3 - j * .1) / .25) * a
        x, y = cx + 330 * math.cos(ang), cy + 250 * math.sin(ang)
        ov(fr, k * .7, lambda o: cv2.line(o, (int(cx), int(cy)), (int(x), int(y)), (70, 90, 150), 2, cv2.LINE_AA))
        ov(fr, k, lambda o: cv2.circle(o, (int(x), int(y)), 30, (40, 40, 48), -1, cv2.LINE_AA))
        ov(fr, k, lambda o: cv2.circle(o, (int(x), int(y - 6)), 9, (170, 170, 180), -1, cv2.LINE_AA))
        ov(fr, k, lambda o: cv2.ellipse(o, (int(x), int(y + 15)), (15, 9), 0, 180, 360, (170, 170, 180), -1, cv2.LINE_AA))
    rrect(fr, cx - 170, cy - 75, 340, 150, 26, BLUE, a)
    text(fr, 'BOLSA · CME', 'black', 40, WHITE, cx, cy - 2, 'c', a)
    text(fr, 'mismo contrato · precio público', 'semi', 22, (220, 228, 255), cx, cy + 40, 'c', a)
    text(fr, 'Todos ven el mismo precio y volumen', 'semi', 28, TXT, cx, 1130, 'c', a * clamp((t - t0 - 1.2) / .3))

def broker(fr, a, t, t0):
    if a <= 0: return
    glass(fr, 70, 450, 940, 720, 36, a)
    k1 = a; k2 = clamp((t - t0 - .5) / .3) * a
    rrect(fr, 150, 640, 260, 200, 30, (40, 40, 48), k1); text(fr, 'TÚ', 'black', 56, TXT, 280, 760, 'c', k1)
    rrect(fr, 670, 640, 260, 200, 30, GOLD, k2); text(fr, 'BRÓKER', 'black', 44, INK, 800, 756, 'c', k2)
    def arr(o):
        cv2.arrowedLine(o, (430, 710), (650, 710), (200, 200, 210), 4, cv2.LINE_AA, tipLength=.08)
        cv2.arrowedLine(o, (650, 770), (430, 770), (200, 200, 210), 4, cv2.LINE_AA, tipLength=.08)
    ov(fr, k2, arr)
    text(fr, 'contrato privado (OTC)', 'semi', 24, MUTE, W / 2, 610, 'c', k2)
    k3 = clamp((t - t0 - 1.6) / .3) * a
    pill(fr, 'SIN BOLSA DE POR MEDIO', W / 2, 950, DN, WHITE, 30, k3, 'black', 'c', 26)
    text(fr, 'El precio y la ejecución los pone el bróker', 'semi', 28, TXT, W / 2, 1060, 'c', clamp((t - t0 - 2.4) / .3) * a)

def roll(fr, a, t, t0):
    if a <= 0: return
    glass(fr, 70, 520, 940, 560, 36, a)
    text(fr, 'FUTURO DE ORO · MESES ACTIVOS', 'mono', 24, MUTE, W / 2, 590, 'c', a, sp=2)
    ms = [('FEB', 'G'), ('ABR', 'J'), ('JUN', 'M'), ('AGO', 'Q'), ('OCT', 'V'), ('DIC', 'Z')]
    for j, (m, c) in enumerate(ms):
        x = 150 + j * 156; act = m == 'DIC'; nxt = m == 'FEB'
        col = DN if act else (UP if nxt else (40, 40, 48)); k = clamp((t - t0 - .2 - j * .08) / .2) * a
        rrect(fr, x - 64, 640, 128, 150, 20, col, k)
        text(fr, m, 'black', 34, WHITE, x, 712, 'c', k); text(fr, 'GC' + c, 'semi', 24, WHITE, x, 760, 'c', k)
    k = clamp((t - t0 - 1.2) / .3) * a
    text(fr, 'GCZ26  vence  →  GCG27', 'black', 46, TXT, W / 2, 900, 'c', k)
    pill(fr, 'ROLLOVER', W / 2, 990, GOLD, INK, 34, clamp((t - t0 - 2.2) / .3) * a, 'black', 'c', 28)

def scene(fr, t):
    cards = fade(t, a_('futuro', 0), a_('fondeo', 1) + .1, .35)
    cards = max(cards, fade(t, a_('promo', 0), T + 1, .35))
    hk = U(t, 'hook', .45, .5)
    P.sym, P.desc = (('GC', 'Futuro de oro · CME') if (t > a_('hook', .45) and t < a_('hook', .72)) else ('XAUUSD', 'Oro / Dólar · CFD'))
    if t < a_('hook', .45): P.desc = 'Oro / Dólar'
    P.draw(fr, t, extra=(4195, 4211) if t > a_('cual', 0) - .5 else ())
    for j, (s, col) in enumerate((('FUTURO', BLUE), ('CFD', GOLD))):
        k = fade(t, a_('hook', .78 + j * .08), a_('hook', 1) + .1, .2)
        pill(fr, s, 330 + j * 420, 640, col, WHITE if col == BLUE else INK, 60, k, 'black', 'c', 40, .8 + .2 * back(U(t, 'hook', .78 + j * .08, .86 + j * .08)))
    if fade(t, a_('hook', .78), a_('hook', 1)) > 0: text(fr, 'vs', 'serif', 64, TXT, W / 2, 660, 'c', fade(t, a_('hook', .82), a_('hook', 1) + .1))
    # cual: valor de 1 punto
    k = fade(t, a_('cual', .1), a_('promo', 0) + .1)
    P.position(fr, 'long', iC + 1, 4200, 4195, 4210, k, grow=U(t, 'cual', .1, .35))
    dim(fr, cards)
    exchange(fr, fade(t, a_('futuro', 0), a_('futuro', 1) + .1), t, a_('futuro', 0))
    rows_card(fr, fade(t, a_('tamfut', 0), a_('tamfut', 1) + .1), t, a_('tamfut', 0), 'FUTUROS · TAMAÑO FIJO (CME)',
              [('Oro · GC', '100 oz', BLUE), ('Micro oro · MGC', '10 oz', BLUE), ('Nasdaq-100 · NQ', '$20 / punto', BLUE), ('Micro Nasdaq · MNQ', '$2 / punto', BLUE)],
              y=440, rh=120, stagger=(L.S['tamfut'][1] - L.S['tamfut'][0]) / 4.6,
              src='Especificaciones de contrato de CME Group')
    roll(fr, fade(t, a_('vence', 0), a_('vence', 1) + .1), t, a_('vence', 0))
    broker(fr, fade(t, a_('cfd', 0), a_('cfd', 1) + .1), t, a_('cfd', 0))
    rows_card(fr, fade(t, a_('tamcfd', 0), a_('tamcfd', 1) + .1), t, a_('tamcfd', 0), 'CFD DE ORO · TAMAÑO EN LOTES (TÍPICO)',
              [('1.00 lote', '100 oz', GOLD), ('0.10 lotes', '10 oz', GOLD), ('0.01 lotes', '1 oz', GOLD)], y=470, rh=120,
              stagger=(L.S['tamcfd'][1] - L.S['tamcfd'][0]) / 6, src=None)
    pill(fr, '⚠ El tamaño del lote cambia entre brókers', W / 2, 1010, DN, WHITE, 28, fade(t, a_('tamcfd', .62), a_('tamcfd', 1) + .1), 'black', 'c', 24)
    two_col(fr, fade(t, a_('costos', 0), a_('costos', 1) + .1), t, a_('costos', 0), ('FUTUROS', ['Comisión', 'por contrato', 'Sin swap']),
            ('CFDs', ['Spread', 'Swap si duermes', 'la posición']), y=500)
    two_col(fr, fade(t, a_('fondeo', 0), a_('fondeo', 1) + .1), t, a_('fondeo', 0), ('FUTUROS', ['Firmas de futuros', 'Tradovate, Rithmic…', 'Drawdown propio']),
            ('CFDs', ['Firmas de CFDs', 'MetaTrader', 'Drawdown propio']), y=500)
    kc = fade(t, a_('cual', .35), a_('cual', 1) + .1)
    rows_card(fr, kc, t, a_('cual', .35), 'SI EL ORO SE MUEVE $1, GANAS O PIERDES…',
              [('1 contrato GC', '$100', TXT), ('1 contrato MGC', '$10', TXT), ('1 lote CFD (100 oz)', '$100', TXT)], y=640, rh=104, stagger=.3)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    kc = fade(t, a_('cta', 0), T + 1)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Las divisas', TXT, 76, 1), ('Síguenos para no perderla', BLUE, 36, 1)], kc, y=560)

def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('boom', a_('hook', .78), .8), ('pop', a_('hook', .86), 1), ('pop', a_('cfd', 0) + 1.6, .8), ('ding', a_('vence', 0) + 2.2, .7),
           ('pop', a_('tamcfd', .62), .8), ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    d = (L.S['tamfut'][1] - L.S['tamfut'][0]) / 4.6
    ev += [('pop', a_('tamfut', 0) + .3 + j * d, .7) for j in range(4)]
    return ev
TITLE = 'Futuros vs CFDs'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l3', frames=[float(x) for x in sys.argv[2:]], num=3, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('futuro', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l3_v.mp4', num=3, title=TITLE)
        mux('l3_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L03_futuros_vs_cfds.mp4')
