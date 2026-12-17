import sys
from lib6 import *
import lib6, audio5
NAME = 'APALANCA'; L = TL(NAME); T = L.T; a_ = L.a; U = L.U
pages = build_words(L.segs)
K = [('pre1', 12, 4214, 1), ('pre2', 12, 4206, 1), ('pre3', 12, 4211, 1), ('hook', 6, 4208, 1), ('q', 12, 4204, .8), ('m', 8, 4200, .7),
     ('a0', 2, 4201, .5), ('a1', 12, 4158, 1.4), ('mc', 10, 4134, 1.4), ('r', 10, 4150, 1), ('c', 10, 4196, 1), ('f0', 3, 4200, .5),
     ('f1', 8, 4203.5, .9), ('e1', 8, 4210.6, 1), ('x', 24, 4207, 1)]
E = {}; n = 0
for k, c, *_ in K: n += c; E[k] = n
S = Series(4210, [(c, p, v) for _, c, p, v in K], seed=7, sig=.65, tf=5, t0='06:00')
P = Platform(S, 'XAUUSD', 'Oro / Dólar', '5m')
iA, iF = E['m'] - 1, E['f0'] - 1
P.tau_k = [(0, 36), (a_('hook', 1), E['hook']), (a_('que', 1), E['q']), (a_('margen', 1), E['m']), (a_('amplifica', .1), E['a0']),
           (a_('amplifica', .75), E['a1']), (a_('margincall', .9), E['mc']), (a_('regula', 1), E['r']), (a_('control', 1), E['c']),
           (a_('formula', .2), E['f0']), (a_('formula', 1), E['f1']), (a_('ejemplo', 1), E['e1']), (T, E['x'])]
P.nvis_k = [(0, 46), (a_('amplifica', 0), 46), (a_('amplifica', .3), 40)]
cam = Cam()
for s in L.S: cam.punch(L.S[s][0], .035)
cam.key(0, 1.06); cam.key(a_('hook', .9), 1.0)

def dots(fr, a, t0, t):
    """10x10: 1 punto tuyo + 99 del bróker"""
    if a <= 0: return
    x0, y0, g = W / 2 - 4.5 * 52, 610, 52
    glass(fr, 120, 470, 840, 700, 36, a)
    text(fr, '1:100', 'black', 64, BLUE, W / 2, 565, 'c', a)
    for i in range(100):
        k = clamp((t - t0 - .6 - i * .012) / .2)
        if k <= 0: continue
        x = x0 + (i % 10) * g; y = y0 + 40 + (i // 10) * g; col = WHITE if i == 0 else BLUE
        ov(fr, a * k, lambda o: cv2.circle(o, (int(x), int(y)), 17 if i == 0 else 14, col, -1, cv2.LINE_AA))
    text(fr, '1 dólar tuyo', 'bold', 30, WHITE, 300, 1145, 'c', a)
    text(fr, '99 del bróker', 'bold', 30, BLUE, 780, 1145, 'c', a)

def bar_card(fr, a, k, t):
    """posición 100,000 vs margen 1,000"""
    if a <= 0: return
    glass(fr, 90, 520, 900, 520, 36, a)
    text(fr, 'POSICIÓN QUE ABRES', 'mono', 24, MUTE, 140, 600, 'l', a, sp=2)
    w = 800 * eo(clamp(k * 1.5))
    rrect(fr, 140, 625, max(w, 1), 90, 18, (40, 70, 160), a)
    text(fr, '$100,000', 'black', 56, WHITE, 170, 690, 'l', a * clamp(k * 3))
    text(fr, 'MARGEN BLOQUEADO (TU DINERO)', 'mono', 24, MUTE, 140, 800, 'l', a * clamp(k * 2 - .6), sp=2)
    kk = clamp(k * 2 - .8)
    rrect(fr, 140, 825, 8 + 80 * eo(kk), 90, 18, GOLD, a * clamp(kk * 3))
    text(fr, '$1,000  =  1%', 'black', 56, GOLD, 260, 890, 'l', a * clamp(kk * 3))
    text(fr, 'Es una garantía, no un costo.', 'semi', 30, TXT, 140, 990, 'l', a * clamp(kk * 3 - 1))

def gauge(fr, a, lvl, state):
    """medidor de nivel de margen sobre el gráfico"""
    if a <= 0: return
    x, y, w, h = 70, 380, 520, 170
    glass(fr, x, y, w, h, 24, a, fill=(20, 20, 24))
    col = UP if lvl > 1.0 else (GOLD if lvl > .5 else DN)
    text(fr, 'MARGEN RESTANTE', 'mono', 20, MUTE, x + 24, y + 42, 'l', a, sp=2)
    text(fr, f"${max(0, 1000 * min(lvl, 1)):,.0f}", 'black', 46, col, x + w - 24, y + 52, 'r', a)
    rrect(fr, x + 24, y + 78, w - 48, 26, 13, (40, 40, 46), a)
    rrect(fr, x + 24, y + 78, max(2, (w - 48) * clamp(lvl)), 26, 13, col, a)
    if state: text(fr, state, 'black', 30, col, x + 24, y + 145, 'l', a)

def table(fr, a, t, t0):
    if a <= 0: return
    rows = [('Divisas principales', '30:1'), ('Divisas no principales, oro e índices principales', '20:1'),
            ('Materias primas e índices no principales', '10:1'), ('Acciones', '5:1'), ('Criptomonedas', '2:1')]
    glass(fr, 70, 440, 940, 760, 36, a)
    text(fr, 'APALANCAMIENTO MÁXIMO · MINORISTAS UE', 'mono', 24, MUTE, W / 2, 510, 'c', a, sp=2)
    for j, (l, v) in enumerate(rows):
        k = clamp((t - t0 - .3 - j * .35) / .25) * a
        y = 560 + j * 112
        rrect(fr, 110, y, 860, 96, 18, (28, 28, 33) if j > 1 else (30, 40, 70), k)
        lines = [l] if twidth(l, 'bold', 30) < 660 else [l[:l.index(' oro') + 0].rstrip(','), l[l.index('oro'):]]
        for q, ln in enumerate(lines):
            text(fr, ln, 'bold', 30 if len(lines) == 1 else 26, TXT, 140, y + (58 if len(lines) == 1 else 42 + q * 32), 'l', k)
        text(fr, v, 'black', 48, BLUE if j < 2 else TXT, 940, y + 66, 'r', k)
    text(fr, 'Fuente: ESMA, medidas de intervención sobre CFDs (2018)', 'med', 22, MUTE, W / 2, 1160, 'c', a)

def scene(fr, t):
    cards = max(fade(t, a_('hook', 0), a_('margen', 1) + .1, .35), fade(t, a_('regula', 0), a_('control', 1) + .1, .35),
                fade(t, a_('real', 0), T + 1, .35))
    P.draw(fr, t, extra=(4195,) if t > a_('formula', 0) and t < a_('real', 1) else ())
    # amplifica / margin call en el gráfico
    k = fade(t, a_('amplifica', .05), a_('margincall', 1) + .1)
    P.hline(fr, 4200, (200, 200, 205), 'COMPRA $100,000', k, x0=P.X(iA) - P.sp / 2)
    if t > a_('amplifica', .1):
        P.measure(fr, iA + 1, 4200, P.tau_now - .5, P.last[3], k)
        drop = (4200 - P.last[3]) / 4200
        lvl = 1 - drop / .01
        if t < a_('margincall', 0):
            st = '−1% = −$1,000' if t > a_('amplifica', .75) else None
            gauge(fr, k, max(lvl, 0), st)
        else:
            lv = lerp(1, 0, U(t, 'margincall', .05, .6))
            st = 'STOP OUT · posición cerrada' if lv <= .01 else ('MARGIN CALL' if lv < .5 else 'repetición')
            gauge(fr, k, lv, st)
    # fórmula / ejemplo
    k = fade(t, a_('formula', .15), a_('ejemplo', 1) + .1)
    P.position(fr, 'long', iF + 1, 4200, 4195, 4210, k, grow=U(t, 'formula', .15, .4),
               qty_label='20 oz' if t > a_('ejemplo', .5) else None)
    kf = fade(t, a_('formula', .55), a_('formula', 1) + .05)
    eq_card(fr, [('Tamaño =', MUTE, 40, 1), ('Riesgo ÷ distancia al stop', TXT, 52, 1)], kf, y=860)
    ke = fade(t, a_('ejemplo', 0), a_('ejemplo', 1) + .05)
    eq_card(fr, [('$10,000 × 1% = $100 de riesgo', TXT, 40, 1), ('$100 ÷ $5 = 20 oz', UP, 64, clamp((t - a_('ejemplo', .35)) / .2)),
                 ('(0.20 lotes de 100 oz)', MUTE, 30, clamp((t - a_('ejemplo', .45)) / .2))], ke, y=800)
    dim(fr, cards)
    # hook
    kh = fade(t, a_('hook', 0), a_('hook', 1) + .1)
    eq_card(fr, [('$1,000', TXT, 72, 1), ('× 100', BLUE, 44, clamp((t - a_('hook', .25)) / .2)), ('$100,000', UP, 110, clamp((t - a_('hook', .4)) / .2))], kh, y=520)
    dots(fr, fade(t, a_('que', 0), a_('que', 1) + .1), a_('que', 0), t)
    bar_card(fr, fade(t, a_('margen', 0), a_('margen', 1) + .1), U(t, 'margen', 0, .8), t)
    table(fr, fade(t, a_('regula', 0), a_('regula', 1) + .1), t, a_('regula', 0))
    kc = fade(t, a_('control', 0), a_('control', 1) + .1)
    eq_card(fr, [('El apalancamiento real', MUTE, 40, 1), ('lo decides TÚ', TXT, 76, clamp((t - a_('control', .4)) / .2)),
                 ('con el tamaño de tu posición', BLUE, 40, clamp((t - a_('control', .7)) / .2))], kc, y=560)
    kr = fade(t, a_('real', 0), a_('real', 1) + .1)
    eq_card(fr, [('20 oz × $4,200 = $84,000', TXT, 44, 1), ('$84,000 ÷ $10,000', MUTE, 40, clamp((t - a_('real', .2)) / .2)),
                 ('≈ 8:1 real', UP, 96, clamp((t - a_('real', .4)) / .2))], kr, y=540)
    app_card(fr, fade(t, a_('promo', 0), a_('cta', 0) + .1), t - a_('promo', 0), y=330)
    kc = fade(t, a_('cta', 0), T + 1)
    eq_card(fr, [('SIGUIENTE LECCIÓN', MUTE, 30, 1), ('Futuros vs CFDs', TXT, 76, 1), ('Síguenos para no perderla', BLUE, 36, 1)], kc, y=560)

def sfx():
    ev = [('whoosh', L.S[s][0] - .05, .7) for s in L.S]
    ev += [('boom', a_('hook', .4), .8), ('ding', a_('margen', .5), .6), ('boom', a_('amplifica', .75), .8), ('pop', a_('margincall', .1), 1),
           ('boom', a_('margincall', .62), .9), ('pop', a_('control', .4), .8), ('ding', a_('ejemplo', .35), .7), ('boom', a_('real', .4), .8),
           ('riser', a_('promo', 0), .6), ('ding', a_('cta', .1), .6)]
    ev += [('pop', a_('regula', 0) + .3 + j * .35, .6) for j in range(5)]
    return ev
TITLE = 'Apalancamiento'
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames': render(NAME, T, scene, cam, pages, 'fr/l2', frames=[float(x) for x in sys.argv[2:]], num=2, title=TITLE)
    elif cmd == 'audio': audio5.mix2(NAME, sfx(), drop=a_('que', 0))
    else:
        render(NAME, T, scene, cam, pages, 'l2_v.mp4', num=2, title=TITLE)
        mux('l2_v.mp4', f'mix_{NAME}.wav', 'CaelumJournal_L02_apalancamiento.mp4')
