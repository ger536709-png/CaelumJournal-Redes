# Carruseles v6 · oscuros, expresivos, 1080x1350 (se dibujan en lienzo 1080x1920 y se recortan)
import sys, os, re, math, numpy as np, cv2
from PIL import Image
from lib6 import *
from lib5 import twidth, text, rrect
import lib5
PH = 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else 'posts6'

def canvas(acc):
    fr = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W * .85) / 700) ** 2 + ((yy - 120) / 600) ** 2))
    g2 = np.exp(-(((xx - W * .1) / 600) ** 2 + ((yy - 1300) / 500) ** 2))
    fr += g[..., None] * np.array(acc, np.float32) * .22 + g2[..., None] * np.array(acc, np.float32) * .08
    for y in range(60, PH, 54):
        for x in range(30, W, 54): fr[y:y + 2, x:x + 2] += 10
    return np.clip(fr, 0, 255).astype(np.uint8)

def rich(fr, s, x, y, size, maxw, acc, fname='black', col=TXT, lh=1.12, anchor='l'):
    """texto con *palabras resaltadas* y ajuste de línea; devuelve y final"""
    words = s.split(); lines = [[]]; cw = 0; sp = twidth(' ', fname, size)
    for w in words:
        ww = twidth(w.replace('*', ''), fname, size)
        if lines[-1] and cw + ww > maxw: lines.append([]); cw = 0
        lines[-1].append(w); cw += ww + sp
    hl = False
    for i, ln in enumerate(lines):
        tw = sum(twidth(w.replace('*', ''), fname, size) for w in ln) + sp * (len(ln) - 1)
        xx = x if anchor == 'l' else x - tw / 2
        for w in ln:
            on = w.startswith('*') or hl; hl = on and not w.endswith('*')
            if w.startswith('*') and w.endswith('*') and len(w) > 1: hl = False
            c = acc if (on or w.endswith('*')) else col
            ww = text(fr, w.replace('*', ''), fname, size, c, xx, y + i * size * lh, 'l')
            xx += ww + sp
    return y + len(lines) * size * lh

def chrome(fr, i, n, acc, tag):
    text(fr, '@caelumjournal', 'bold', 26, (200, 200, 206), 60, 82, 'l')
    text(fr, f"{i:02d}/{n:02d}", 'mono', 24, MUTE, W - 60, 82, 'r', sp=2)
    pill(fr, tag, W - 60 - 150 - twidth(tag, 'xb', 20) / 2, 74, (34, 34, 40), (200, 200, 206), 20, 1, 'xb')
    for j in range(n):
        rrect(fr, W / 2 - n * 14 + j * 28, PH - 52, 18 if j + 1 != i else 30, 8, 4, acc if j + 1 == i else (60, 60, 66))
    if i < n: text(fr, 'Desliza →', 'bold', 26, acc, W - 60, PH - 40, 'r')
    brand_small(fr)

def brand_small(fr):
    from lib5 import logo_patch
    lg = logo_patch(); h, ww = lg.shape[:2]; x0, y0 = 60, PH - 46 - h // 2 - 4
    rrect(fr, x0 - 10, y0 - 6, ww + 20 + twidth('CaelumJournal', 'bold', 26) + 18, h + 12, (h + 12) / 2, (236, 236, 239))
    roi = fr[y0:y0 + h, x0:x0 + ww].astype(np.float32); m = lg[..., 3:4] / 255
    fr[y0:y0 + h, x0:x0 + ww] = (roi * (1 - m) + lg[..., :3] * m).astype(np.uint8)
    text(fr, 'CaelumJournal', 'bold', 26, INK, x0 + ww + 10, y0 + h / 2 + 10, 'l')

def num_badge(fr, k, acc, y=190):
    rrect(fr, 60, y - 50, 86, 86, 24, acc); text(fr, str(k), 'black', 50, INK if acc == GOLD else WHITE, 103, y + 10, 'c')

def mini_chart(fr, seed, keys, start, x, y, w, h, sym='XAUUSD', desc='Oro / Dólar', tf='5m', show_all=True, extra=(), compact=False):
    S = Series(start, keys, seed=seed, sig=.6, tf=5, t0='09:00')
    P = Platform(S, sym, desc, tf, x=x, y=y, w=w, h=h, compact=compact)
    P.tau_k = [(0, S.N)]; P.nvis_k = [(0, S.N + 2)]; P.view_k = [(0, S.N + 1.5)]
    P.draw(fr, 0, extra=extra); return P, S

def save(fr, name):
    Image.fromarray(fr[:PH]).save(name, quality=93)

# ---------------- utilidades de contenido ----------------
def rows(fr, y, data, acc, rh=118, vcol=None, lw=600):
    for j, r in enumerate(data):
        l, v = r[:2]; sub = r[2] if len(r) > 2 else None
        rrect(fr, 60, y + j * rh, W - 120, rh - 18, 22, (24, 24, 28))
        rrect(fr, 60, y + j * rh, 8, rh - 18, 4, acc)
        text(fr, l, 'bold', 34, TXT, 100, y + j * rh + (44 if sub else 62), 'l')
        if sub: text(fr, sub, 'med', 24, MUTE, 100, y + j * rh + 82, 'l')
        text(fr, v, 'black', 46, vcol or acc, W - 96, y + j * rh + 66, 'r')
    return y + len(data) * rh

def cta(fr, acc, kw, q):
    y = rich(fr, 'Guárdalo para tenerlo a la mano.', 60, 260, 78, 900, acc)
    y = rich(fr, f'Comenta *"{kw}"* y te respondo {q}', 60, y + 30, 40, 900, acc, 'bold', (210, 210, 216))
    app_card(fr, 1, 5, y=y + 60)
    text(fr, 'Registra cada trade en CaelumJournal · link en el perfil', 'bold', 28, TXT, W / 2, y + 60 + 840 + 70, 'c') if False else None

def cta_slide(acc, kw, q, i, n, tag):
    fr = canvas(acc); chrome(fr, i, n, acc, tag)
    y = rich(fr, '*Guárdalo* para tenerlo a la mano.', 60, 230, 74, 940, acc)
    y = rich(fr, f'Comenta "{kw}" y te respondo.', 60, y + 20, 38, 940, acc, 'bold', (210, 210, 216))
    # mini promo de la app
    glass(fr, 60, y + 40, W - 120, 520, 36)
    from lib5 import logo_patch
    lg = logo_patch(); h, ww = lg.shape[:2]; yy = int(y + 80)
    rrect(fr, 96, yy - 8, ww + 24, h + 16, 14, (236, 236, 239))
    roi = fr[yy:yy + h, 108:108 + ww].astype(np.float32); m = lg[..., 3:4] / 255
    fr[yy:yy + h, 108:108 + ww] = (roi * (1 - m) + lg[..., :3] * m).astype(np.uint8)
    text(fr, 'CaelumJournal', 'black', 44, TXT, 140 + ww, yy + 44, 'l')
    ty = rich(fr, 'Tu diario de trading: registra cada operación y mira en *números* qué te funciona.', 96, yy + 140, 38, W - 200, UP, 'bold')
    for j, (l, v, c) in enumerate((('Trades', '37', TXT), ('Win rate', '54%', TXT), ('R prom.', '+0.8R', UP))):
        mx = 96 + j * 300; rrect(fr, mx, ty + 10, 280, 120, 20, (28, 28, 33))
        text(fr, l, 'semi', 24, MUTE, mx + 140, ty + 50, 'c'); text(fr, v, 'black', 44, c, mx + 140, ty + 105, 'c')
    text(fr, 'Vista de ejemplo · link en el perfil', 'med', 22, MUTE, W / 2, y + 540, 'c')
    text(fr, 'Información general, no asesoría financiera.', 'med', 24, MUTE, W / 2, PH - 110, 'c')
    return fr

# ================= CARRUSEL A · valor de 1 punto =================
def car_punto():
    acc = GOLD; n = 7; tag = 'GUÍA RÁPIDA'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, INK, 28, 1, 'black')
    y = rich(fr, '¿Cuánto ganas o pierdes si el precio se mueve *1 punto?*', 60, 330, 92, 960, acc)
    rich(fr, 'Oro, índices y divisas. La tabla que deberías tener antes de entrar.', 60, y + 20, 36, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 5, [(10, 4203, 1), (8, 4198, 1), (12, 4210, 1)], 4200, 60, 760, 960, 500)
    P.measure(fr, 22, 4204, 29, 4205, 1)
    out.append(fr)
    # 2 oro
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, '*Oro* · si se mueve $1', 170, 210, 62, 840, acc)
    rows(fr, 330, [('CFD XAUUSD · 1 lote', '$100', '100 oz en la mayoría de brókers'), ('CFD XAUUSD · 0.01 lotes', '$1', '1 oz'),
                   ('Futuro GC (CME)', '$100', '100 oz · tick 0.10 = $10'), ('Micro MGC (CME)', '$10', '10 oz · tick 0.10 = $1')], acc, rh=150)
    rich(fr, 'Mismo oro, *10 veces* de diferencia entre GC y MGC.', 60, 1020, 44, 960, acc, 'bold')
    out.append(fr)
    # 3 índices
    fr = canvas(acc); chrome(fr, 3, n, acc, tag); num_badge(fr, 2, acc)
    rich(fr, '*Índices* · valor de 1 punto', 170, 210, 62, 840, acc)
    rows(fr, 300, [('Nasdaq · NQ', '$20'), ('Micro Nasdaq · MNQ', '$2'), ('S&P 500 · ES', '$50'), ('Micro S&P · MES', '$5'),
                   ('Dow · YM', '$5'), ('Micro Dow · MYM', '$0.50')], acc, rh=120)
    text(fr, 'Futuros de CME Group, por contrato.', 'med', 26, MUTE, 60, 1060, 'l')
    out.append(fr)
    # 4 divisas
    fr = canvas(acc); chrome(fr, 4, n, acc, tag); num_badge(fr, 3, acc)
    rich(fr, '*Divisas* · valor de 1 pip', 170, 210, 62, 840, acc)
    rich(fr, 'En EURUSD, 1 pip = 0.0001. Si la segunda moneda es el dólar:', 60, 320, 36, 960, acc, 'semi', (200, 200, 206))
    rows(fr, 450, [('Lote estándar · 1.00', '$10', '100,000 unidades'), ('Mini lote · 0.10', '$1', '10,000 unidades'),
                   ('Micro lote · 0.01', '$0.10', '1,000 unidades')], acc, rh=150)
    rich(fr, 'Si el dólar no es la segunda moneda (USDJPY, EURGBP…), el valor del pip *cambia* con el tipo de cambio.', 60, 960, 34, 960, acc, 'bold')
    out.append(fr)
    # 5 fórmula
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'La *fórmula* del riesgo', 170, 210, 62, 840, acc)
    glass(fr, 60, 320, W - 120, 260, 36)
    text(fr, 'Riesgo $ =', 'bold', 40, MUTE, W / 2, 400, 'c')
    text(fr, 'puntos al stop × valor del punto × tamaño', 'black', 40, TXT, W / 2, 480, 'c')
    rich(fr, 'Ejemplo', 60, 680, 40, 900, acc, 'black', MUTE)
    rows(fr, 720, [('Stop de 20 puntos en MNQ', '20 pts'), ('Valor del punto', '$2'), ('2 contratos', '× 2')], acc, rh=110)
    rrect(fr, 60, 1060, W - 120, 120, 24, (40, 34, 12))
    text(fr, 'Riesgo = 20 × $2 × 2 = $80', 'black', 50, GOLD, W / 2, 1138, 'c')
    out.append(fr)
    # 6 ojo
    fr = canvas(DN); chrome(fr, 6, n, DN, tag)
    pill(fr, 'OJO', 120, 190, DN, WHITE, 32, 1, 'black')
    y = rich(fr, 'En CFDs el tamaño del lote lo define *tu bróker.*', 60, 330, 80, 960, DN)
    y = rich(fr, 'Antes de operar un instrumento nuevo, abre sus especificaciones y revisa:', 60, y + 30, 38, 960, DN, 'semi', (210, 210, 216))
    rows(fr, y + 40, [('Tamaño del contrato', '✓'), ('Valor del tick o punto', '✓'), ('Comisión y spread', '✓'), ('Horario y swap', '✓')], UP, rh=112, vcol=UP)
    out.append(fr)
    out.append(cta_slide(acc, 'PUNTO', '', 7, n, tag))
    return 'valor_punto', out

# ================= CARRUSEL B · apalancamiento =================
def car_apal():
    acc = BLUE; n = 7; tag = 'APALANCAMIENTO'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Con $1,000 controlas *$100,000.*', 60, 300, 96, 960, UP)
    y = rich(fr, 'Y con solo 1% en contra… *lo pierdes todo.*', 60, y + 30, 70, 960, DN)
    rich(fr, 'Lo que el apalancamiento hace con tu cuenta, explicado sin humo.', 60, y + 30, 36, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 9, [(14, 4200, 1), (12, 4158, 1.4)], 4204, 60, 820, 960, 420, compact=True)
    P.hline(fr, 4200, (200, 200, 205), 'ENTRADA', 1, x0=P.X(13)); P.measure(fr, 14, 4200, 25, 4158, 1)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, '¿Qué es *1:100?*', 170, 210, 62, 840, acc)
    rich(fr, 'Cada dólar tuyo controla 100. El resto lo pone el bróker.', 60, 320, 40, 960, acc, 'semi', (210, 210, 216))
    g = 64; x0 = W / 2 - 4.5 * g
    for i in range(100):
        x = x0 + (i % 10) * g; yy = 470 + (i // 10) * g
        cv2.circle(fr, (int(x), int(yy)), 20 if i == 0 else 17, WHITE if i == 0 else BLUE, -1, cv2.LINE_AA)
    text(fr, '1 dólar tuyo', 'black', 38, WHITE, 280, 1170, 'c'); text(fr, '99 del bróker', 'black', 38, BLUE, 800, 1170, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 3, n, acc, tag); num_badge(fr, 2, acc)
    rich(fr, 'El *margen*', 170, 210, 62, 840, acc)
    rich(fr, 'Es lo que te bloquean como garantía para abrir la posición. No es un costo.', 60, 320, 40, 960, acc, 'semi', (210, 210, 216))
    text(fr, 'POSICIÓN', 'mono', 26, MUTE, 60, 540, 'l', sp=2); rrect(fr, 60, 565, W - 120, 120, 24, (40, 70, 160))
    text(fr, '$100,000', 'black', 70, WHITE, 100, 650, 'l')
    text(fr, 'MARGEN (1:100)', 'mono', 26, MUTE, 60, 790, 'l', sp=2); rrect(fr, 60, 815, 96, 120, 24, GOLD)
    text(fr, '$1,000 = 1%', 'black', 70, GOLD, 190, 900, 'l')
    rich(fr, 'Ganancias y pérdidas se calculan sobre los *$100,000*, no sobre tus $1,000.', 60, 1060, 40, 960, DN, 'bold')
    out.append(fr)
    fr = canvas(DN); chrome(fr, 4, n, DN, tag); num_badge(fr, 3, DN)
    rich(fr, 'El 1% que te *liquida*', 170, 210, 62, 840, DN)
    P, S = mini_chart(fr, 9, [(14, 4200, 1), (12, 4158, 1.4), (4, 4150, 1)], 4204, 60, 300, 960, 560)
    P.hline(fr, 4200, (200, 200, 205), 'ENTRADA', 1, x0=P.X(13)); P.measure(fr, 14, 4200, 25, 4158, 1)
    rows(fr, 900, [('Margin call', 'aviso', 'tus pérdidas se comen el margen'), ('Stop out', 'cierre', 'el bróker cierra tu posición')], DN, rh=150)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'Límites en la *UE*', 170, 210, 62, 840, acc)
    rows(fr, 300, [('Divisas principales', '30:1'), ('Otras divisas, oro, índices principales', '20:1'), ('Materias primas, otros índices', '10:1'),
                   ('Acciones', '5:1'), ('Criptomonedas', '2:1')], acc, rh=132)
    text(fr, 'Clientes minoristas · ESMA, intervención sobre CFDs (2018)', 'med', 24, MUTE, 60, 1010, 'l')
    text(fr, 'Fuera de la UE los límites cambian según el regulador.', 'med', 24, MUTE, 60, 1050, 'l')
    out.append(fr)
    fr = canvas(UP); chrome(fr, 6, n, UP, tag); num_badge(fr, 5, UP)
    rich(fr, 'Cómo se *controla*', 170, 210, 62, 840, UP)
    glass(fr, 60, 300, W - 120, 180, 32); text(fr, 'Tamaño = riesgo ÷ distancia al stop', 'black', 44, TXT, W / 2, 405, 'c')
    rows(fr, 520, [('Cuenta', '$10,000'), ('Riesgo 1%', '$100'), ('Stop en oro', '$5'), ('Tamaño', '20 oz')], UP, rh=108)
    rrect(fr, 60, 970, W - 120, 200, 26, (14, 46, 42))
    text(fr, '20 oz × $4,200 = $84,000', 'bold', 38, TXT, W / 2, 1040, 'c'); text(fr, '≈ 8:1 de apalancamiento real', 'black', 52, UP, W / 2, 1120, 'c')
    out.append(fr)
    out.append(cta_slide(acc, 'MARGEN', '', 7, n, tag))
    return 'apalancamiento', out

# ================= CARRUSEL C · futuros vs CFDs =================
def car_fut():
    acc = BLUE; n = 7; tag = 'FUTUROS VS CFDs'; out = []
    fr = canvas(GOLD); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Mismo oro. Mismo gráfico.', 60, 250, 80, 960, acc)
    y = rich(fr, '*Dos contratos* distintos.', 60, y + 10, 80, 960, GOLD)
    pill(fr, 'FUTUROS', 260, y + 90, BLUE, WHITE, 52, 1, 'black', 'c', 36); text(fr, 'vs', 'serif', 70, TXT, W / 2, y + 112, 'c')
    pill(fr, 'CFDs', 820, y + 90, GOLD, INK, 52, 1, 'black', 'c', 36)
    mini_chart(fr, 33, [(12, 4196, 1), (10, 4190, 1), (12, 4204, 1)], 4192, 60, y + 190, 960, 1240 - y - 190, compact=True)
    out.append(fr)
    comps = [('¿Dónde se negocia?', ('Bolsa (CME)', 'precio público, mismo para todos'), ('Tu bróker (OTC)', 'él pone precio y ejecución')),
             ('Tamaño', ('Fijo por contrato', 'GC 100 oz · MGC 10 oz'), ('Flexible en lotes', 'desde 0.01 · cambia por bróker')),
             ('¿Vence?', ('Sí', 'hay que hacer rollover'), ('No', 'pero pagas swap si duermes la posición')),
             ('Costos', ('Comisión', 'por contrato, por lado'), ('Spread + swap', 'a veces también comisión')),
             ]
    for k, (ttl, f, c) in enumerate(comps):
        fr = canvas(acc); chrome(fr, k + 2, n, acc, tag); num_badge(fr, k + 1, acc)
        rich(fr, ttl, 170, 210, 62, 840, acc, 'black', TXT)
        for j, (lab, (big, sub), col) in enumerate(((('FUTUROS'), f, BLUE), (('CFDs'), c, GOLD))):
            yy = 330 + j * 420; glass(fr, 60, yy, W - 120, 380, 34)
            pill(fr, lab, 60 + 40 + twidth(lab, 'black', 30) / 2 + 22, yy + 60, col, WHITE if col == BLUE else INK, 30, 1, 'black')
            rich(fr, big, 100, yy + 190, 72, W - 200, col, 'black', TXT)
            rich(fr, sub, 100, yy + 290, 34, W - 200, col, 'semi', (190, 190, 198))
        out.append(fr)
    fr = canvas(UP); chrome(fr, 6, n, UP, tag); num_badge(fr, 5, UP)
    rich(fr, '¿Cuál es *mejor?*', 170, 210, 62, 840, UP)
    y = rich(fr, 'Ninguno. Lo que importa es que sepas cuánto vale *cada punto* de lo que operas antes de entrar.', 60, 330, 54, 960, UP)
    rows(fr, y + 40, [('1 contrato GC · oro +$1', '$100'), ('1 contrato MGC · oro +$1', '$10'), ('1 lote CFD (100 oz) · oro +$1', '$100')], UP, rh=120)
    out.append(fr)
    out.append(cta_slide(acc, 'FUTUROS', '', 7, n, tag))
    return 'futuros_cfds', out


# ================= CARRUSEL D · recuperación de drawdown =================
def car_dd():
    acc = DN; n = 6; tag = 'DRAWDOWN'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Pierdes 50%.', 60, 300, 110, 960, DN)
    y = rich(fr, 'Para volver necesitas *+100%.*', 60, y + 10, 84, 960, UP)
    rich(fr, 'Por qué cada pérdida grande cuesta el doble de recuperar.', 60, y + 30, 38, 900, acc, 'semi', (200, 200, 206))
    # barras
    for j, (l, v) in enumerate(((10, 11.1), (20, 25), (30, 42.9), (50, 100))):
        x = 110 + j * 230; yb = 1180
        rrect(fr, x, yb - l * 3.2, 80, l * 3.2, 12, DN); rrect(fr, x + 90, yb - v * 3.2, 80, v * 3.2, 12, UP)
        text(fr, f"-{l}%", 'black', 28, DN, x + 40, yb + 40, 'c'); text(fr, f"+{v:g}%", 'black', 28, UP, x + 130, yb + 40, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'La *tabla* que tienes que ver', 170, 210, 58, 840, acc)
    rows(fr, 300, [('Pierdes 5%', '+5.3%'), ('Pierdes 10%', '+11.1%'), ('Pierdes 20%', '+25%'), ('Pierdes 30%', '+42.9%'),
                   ('Pierdes 50%', '+100%'), ('Pierdes 75%', '+300%')], DN, rh=118, vcol=UP)
    text(fr, 'Lo que necesitas ganar para volver al balance inicial.', 'med', 26, MUTE, 60, 1040, 'l')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 3, n, acc, tag); num_badge(fr, 2, acc)
    rich(fr, '¿Por qué *pasa?*', 170, 210, 62, 840, acc)
    y = rich(fr, 'Porque la ganancia se calcula sobre una cuenta más chica.', 60, 330, 50, 960, acc, 'black', TXT)
    rows(fr, y + 40, [('Cuenta inicial', '$10,000', ''), ('Pierdes 50%', '$5,000', ''), ('Para volver a $10,000', '+$5,000', 'que es +100% de $5,000')], acc, rh=150, vcol=TXT)
    out.append(fr)
    fr = canvas(UP); chrome(fr, 4, n, UP, tag); num_badge(fr, 3, UP)
    rich(fr, 'La *solución* es aburrida', 170, 210, 58, 840, UP)
    y = rich(fr, 'Riesgo pequeño por operación. Con 1% por trade, 10 pérdidas seguidas te dejan en −9.6%, no en −50%.', 60, 330, 48, 960, UP, 'black', TXT)
    rows(fr, y + 40, [('1% por trade · 10 pérdidas', '−9.6%'), ('5% por trade · 10 pérdidas', '−40.1%'), ('10% por trade · 10 pérdidas', '−65.1%')], DN, rh=120, vcol=DN)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'En una *cuenta fondeada* es peor', 170, 210, 54, 840, acc)
    y = rich(fr, 'Ahí no tienes que recuperar: tienes un límite. Si tu drawdown máximo es 6%, cada pérdida te acerca a perder la cuenta.', 60, 330, 44, 960, acc, 'bold', TXT)
    rows(fr, y + 40, [('Límite de la cuenta', '6%'), ('Riesgo 1% por trade', '6 pérdidas'), ('Riesgo 2% por trade', '3 pérdidas')], acc, rh=120)
    out.append(fr)
    out.append(cta_slide(acc, 'DRAWDOWN', '', 6, n, tag))
    return 'drawdown', out

# ================= CARRUSEL E · win rate mínimo según R:B =================
def car_wr():
    acc = UP; n = 6; tag = 'WIN RATE'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Puedes perder *6 de cada 10* trades…', 60, 300, 92, 960, DN)
    y = rich(fr, '…y aun así *ganar dinero.*', 60, y + 10, 84, 960, UP)
    y = rich(fr, 'El win rate mínimo que necesitas según tu R:B.', 60, y + 30, 38, 900, acc, 'semi', (200, 200, 206))
    for j in range(10):
        win = j in (1, 4, 6, 9); x = 60 + (j % 5) * 196; yy = y + 60 + (j // 5) * 170
        rrect(fr, x, yy, 176, 150, 24, UP if win else (70, 30, 32))
        text(fr, '+2R' if win else '−1R', 'black', 44, WHITE if win else DN, x + 88, yy + 92, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Win rate para *no perder*', 170, 210, 58, 840, acc)
    rows(fr, 300, [('R:B 1:1', '50%'), ('R:B 1:1.5', '40%'), ('R:B 1:2', '33.3%'), ('R:B 1:3', '25%'), ('R:B 1:4', '20%')], acc, rh=124)
    text(fr, 'Antes de comisiones y spread. Fórmula: 1 ÷ (1 + R).', 'med', 26, MUTE, 60, 960, 'l')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 3, n, acc, tag); num_badge(fr, 2, acc)
    rich(fr, 'Hagamos la *cuenta*', 170, 210, 62, 840, acc)
    y = rich(fr, '10 trades con R:B 1:2, ganas 4 y pierdes 6:', 60, 330, 46, 960, acc, 'bold', TXT)
    rows(fr, y + 30, [('4 ganadoras × 2R', '+8R'), ('6 perdedoras × 1R', '−6R')], acc, rh=130)
    rrect(fr, 60, y + 330, W - 120, 140, 26, (14, 46, 42)); text(fr, 'Resultado: +2R', 'black', 64, UP, W / 2, y + 425, 'c')
    out.append(fr)
    fr = canvas(DN); chrome(fr, 4, n, DN, tag); num_badge(fr, 3, DN)
    rich(fr, 'La *trampa*', 170, 210, 62, 840, DN)
    y = rich(fr, 'Un win rate de 80% puede perder dinero si tus pérdidas son más grandes que tus ganancias.', 60, 330, 46, 960, DN, 'bold', TXT)
    rows(fr, y + 30, [('8 ganadoras × 0.2R', '+1.6R'), ('2 perdedoras × 1R', '−2R')], DN, rh=130)
    rrect(fr, 60, y + 330, W - 120, 140, 26, (60, 20, 22)); text(fr, 'Resultado: −0.4R', 'black', 64, DN, W / 2, y + 425, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'Lo que *importa*', 170, 210, 62, 840, acc)
    glass(fr, 60, 320, W - 120, 220, 34)
    text(fr, 'Esperanza por trade =', 'bold', 36, MUTE, W / 2, 395, 'c')
    text(fr, 'WR × ganancia − (1 − WR) × pérdida', 'black', 40, TXT, W / 2, 470, 'c')
    rich(fr, 'Solo la sabes si *anotas cada trade* con su R. Sin registro, es una sensación.', 60, 650, 50, 960, acc, 'black', TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'WINRATE', '', 6, n, tag))
    return 'winrate_rb', out

# ================= CARRUSEL F · sesiones en hora de México =================
def car_ses():
    acc = BLUE; n = 6; tag = 'SESIONES'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, '¿A qué hora se mueve el mercado *en México?*', 60, 300, 88, 960, acc)
    rich(fr, 'Sesiones de Asia, Londres y Nueva York en hora del centro de México (horario de invierno).', 60, y + 30, 38, 900, acc, 'semi', (200, 200, 206))
    # barra de 24h
    y0 = 960; rrect(fr, 60, y0, W - 120, 122, 20, (26, 26, 30))
    def X(h): return 60 + (W - 120) * h / 24
    for (a, b, col, lab) in ((18, 27, (90, 90, 110), 'TOKIO'), (2, 11, GOLD, 'LONDRES'), (7, 16, BLUE, 'NUEVA YORK')):
        segs = [(a, min(b, 24)), (0, b - 24)] if b > 24 else [(a, b)]
        for k, (s1, s2) in enumerate(segs):
            yy = y0 + 10 + (0 if col == GOLD else 70 if col == BLUE else 35)
            rrect(fr, X(s1), yy, X(s2) - X(s1), 32, 10, col)
            if k == 0: text(fr, lab, 'xb', 20, INK if col == GOLD else WHITE, X(s1) + 12, yy + 24, 'l')
    for h in (0, 6, 12, 18):
        text(fr, f"{h:02d}:00", 'mono', 22, MUTE, X(h) + 4, y0 + 160, 'l')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Horarios *aproximados*', 170, 210, 58, 840, acc)
    rows(fr, 300, [('Tokio', '18:00 – 03:00'), ('Londres', '02:00 – 11:00'), ('Nueva York', '07:00 – 16:00'), ('Apertura de la bolsa NY', '08:30')], acc, rh=130, vcol=TXT)
    text(fr, 'Hora del centro de México (UTC−6), dic–mar. Cambian cuando EE. UU. y', 'med', 24, MUTE, 60, 880, 'l')
    text(fr, 'Europa pasan a horario de verano.', 'med', 24, MUTE, 60, 914, 'l')
    out.append(fr)
    fr = canvas(GOLD); chrome(fr, 3, n, GOLD, tag); num_badge(fr, 2, GOLD)
    rich(fr, 'El *solapamiento*', 170, 210, 62, 840, GOLD)
    y = rich(fr, 'De 07:00 a 11:00, Londres y Nueva York están abiertas al mismo tiempo. Suele ser cuando hay más volumen.', 60, 330, 48, 960, GOLD, 'bold', TXT)
    rrect(fr, 60, y + 60, W - 120, 160, 28, (46, 38, 10)); text(fr, '07:00 – 11:00', 'black', 90, GOLD, W / 2, y + 175, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 4, n, acc, tag); num_badge(fr, 3, acc)
    rich(fr, 'Noticias que *mueven* todo', 170, 210, 56, 840, acc)
    rows(fr, 300, [('Empleo de EE. UU. (NFP)', '07:30', 'primer viernes del mes'), ('Inflación (CPI)', '07:30', 'una vez al mes'),
                   ('Decisión de tasas (Fed)', '13:00', '8 veces al año')], acc, rh=150, vcol=TXT)
    text(fr, 'Hora del centro de México en invierno. Revisa el calendario cada semana.', 'med', 24, MUTE, 60, 800, 'l')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'Tu *horario*, no el del mercado', 170, 210, 54, 840, acc)
    y = rich(fr, 'El mercado está abierto casi 24 horas. Tú no tienes que estarlo. Elige 1 ventana, opera solo ahí y mide tus resultados por horario.', 60, 330, 48, 960, acc, 'bold', TXT)
    rows(fr, y + 50, [('Ventana elegida', '07:00 – 10:00'), ('Fuera de la ventana', 'no se opera'), ('Cada semana', 'revisa R por hora')], acc, rh=120, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'HORARIO', '', 6, n, tag))
    return 'sesiones_mx', out

# ================= CARRUSEL G · spread, comisión y swap =================
def car_costos():
    acc = GOLD; n = 7; tag = 'COSTOS'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, INK, 28, 1, 'black')
    y = rich(fr, 'Aciertas la dirección… y aun así *pierdes.*', 60, 320, 88, 960, DN)
    rich(fr, 'Spread, comisión y swap: los 3 costos que se comen tus trades.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 12, [(12, 4206, 1), (10, 4196, 1), (10, 4203, 1)], 4200, 60, 760, 960, 480, compact=True)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'El *spread*', 170, 210, 62, 840, acc)
    rich(fr, 'La diferencia entre el precio al que compras (ask) y al que vendes (bid). Lo pagas al entrar.', 60, 320, 40, 960, acc, 'semi', (210, 210, 216))
    rows(fr, 520, [('ASK · compras', '1.08510'), ('BID · vendes', '1.08500'), ('Spread', '1 pip')], acc, rh=130, vcol=TXT)
    rrect(fr, 60, 940, W - 120, 140, 26, (46, 38, 10)); text(fr, '1 pip × 1 lote = $10', 'black', 60, GOLD, W / 2, 1032, 'c')
    out.append(fr)
    fr = canvas(BLUE); chrome(fr, 3, n, BLUE, tag); num_badge(fr, 2, BLUE)
    rich(fr, 'La *comisión*', 170, 210, 62, 840, BLUE)
    rich(fr, 'Un cobro fijo por operación. En futuros es por contrato y se cobra al entrar y al salir.', 60, 320, 40, 960, BLUE, 'semi', (210, 210, 216))
    rows(fr, 520, [('Entrar', '1 cobro'), ('Salir', '1 cobro'), ('Ida y vuelta', '2 cobros')], BLUE, rh=130, vcol=TXT)
    rich(fr, 'Más contratos = más comisión. Revisa la tabla de tu bróker o firma.', 60, 960, 38, 960, BLUE, 'bold')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 4, n, acc, tag); num_badge(fr, 3, acc)
    rich(fr, 'El *swap*', 170, 210, 62, 840, acc)
    rich(fr, 'Lo que te cobran (o pagan) por dejar un CFD abierto al cierre del día. Depende de las tasas de interés.', 60, 320, 40, 960, acc, 'semi', (210, 210, 216))
    rows(fr, 520, [('Lunes, martes, jueves, viernes', '×1'), ('Miércoles', '×3', 'cubre el fin de semana en muchos brókers')], acc, rh=150, vcol=TXT)
    rich(fr, 'Si cierras antes del fin del día, *no pagas swap.*', 60, 900, 44, 960, UP, 'bold')
    out.append(fr)
    fr = canvas(DN); chrome(fr, 5, n, DN, tag); num_badge(fr, 4, DN)
    rich(fr, 'Lo que te *cuestan*', 170, 210, 62, 840, DN)
    rich(fr, 'Riesgo $100, objetivo $200 (R:B 1:2). Win rate para quedar en 0:', 60, 320, 40, 960, DN, 'semi', (210, 210, 216))
    rows(fr, 470, [('Sin costos', '33%', 'gana $200 · pierde $100'), ('Con $20 de costos', '40%', 'gana $180 · pierde $120')], DN, rh=160, vcol=TXT)
    text(fr, 'Cuenta: 120 ÷ (180 + 120) = 40%', 'med', 28, MUTE, 60, 860, 'l')
    rich(fr, 'Los mismos trades, *7 puntos más* de win rate solo por los costos.', 60, 960, 44, 960, DN, 'bold')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 6, n, acc, tag); num_badge(fr, 5, acc)
    rich(fr, 'Cómo *bajarlos*', 170, 210, 62, 840, acc)
    rows(fr, 320, [('Menos trades, mejor elegidos', '✓'), ('Evita entrar en noticias', '✓', 'el spread se abre'), ('Opera en horario líquido', '✓', 'spreads más bajos'),
                   ('Cierra antes del fin del día', '✓', 'si no quieres swap'), ('Anota los costos en tu diario', '✓')], UP, rh=132, vcol=UP)
    out.append(fr)
    out.append(cta_slide(acc, 'COSTOS', '', 7, n, tag))
    return 'costos_trading', out

# ================= CARRUSEL H · tipos de órdenes =================
def car_ordenes():
    acc = BLUE; n = 7; tag = 'ÓRDENES'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'EN 1 IMAGEN', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, 'Mercado, límite y stop: *¿cuál usar?*', 60, 320, 88, 960, acc)
    rich(fr, 'El mapa de las 4 órdenes pendientes que tienes que saber de memoria.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 31, [(12, 4204, 1), (12, 4196, 1), (10, 4200, .8)], 4200, 60, 680, 960, 560, compact=True, extra=(4187, 4213))
    P.hline(fr, 4210, UP, 'COMPRA STOP · VENTA LÍMITE', 1); P.hline(fr, 4190, DN, 'COMPRA LÍMITE · VENTA STOP', 1)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Orden de *mercado*', 170, 210, 62, 840, acc)
    rows(fr, 320, [('Entra', 'YA'), ('Precio', 'el mejor disponible'), ('Riesgo', 'deslizamiento')], acc, rh=130, vcol=TXT)
    rich(fr, 'Úsala cuando entrar importa más que el precio exacto.', 60, 760, 44, 960, acc, 'bold')
    P, S = mini_chart(fr, 7, [(14, 4204, 1), (10, 4198, 1), (8, 4201, 1)], 4200, 60, 900, 960, 360, compact=True)
    P.marker(fr, S.N - 1, S.c[-1][2], 'MERCADO', BLUE, 1)
    out.append(fr)
    fr = canvas(UP); chrome(fr, 3, n, UP, tag); num_badge(fr, 2, UP)
    rich(fr, 'Orden *límite*', 170, 210, 62, 840, UP)
    rows(fr, 320, [('Compra límite', 'DEBAJO', 'del precio actual'), ('Venta límite', 'ARRIBA', 'del precio actual')], UP, rh=150, vcol=TXT)
    rich(fr, 'Garantiza tu precio (o mejor). *No* garantiza que entres.', 60, 720, 48, 960, UP, 'bold')
    P, S = mini_chart(fr, 31, [(12, 4206, 1), (10, 4199, 1), (6, 4190.3, 1), (6, 4196, 1)], 4202, 60, 880, 960, 380, compact=True, extra=(4188,))
    P.hline(fr, 4190, UP, 'COMPRA LÍMITE', 1)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 4, n, GOLD, tag); num_badge(fr, 3, GOLD)
    rich(fr, 'Orden *stop*', 170, 210, 62, 840, GOLD)
    rows(fr, 320, [('Compra stop', 'ARRIBA', 'entras si rompe hacia arriba'), ('Venta stop', 'ABAJO', 'entras si rompe hacia abajo')], GOLD, rh=150, vcol=TXT)
    rich(fr, 'Al tocarla se vuelve orden de mercado. Tu *stop loss* es una orden stop.', 60, 720, 48, 960, GOLD, 'bold')
    P, S = mini_chart(fr, 33, [(12, 4196, 1), (10, 4202, 1), (6, 4212, 1.2), (4, 4211, 1)], 4198, 60, 880, 960, 380, compact=True, extra=(4214,))
    P.hline(fr, 4210, GOLD, 'COMPRA STOP', 1)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'El *mapa*', 170, 210, 62, 840, acc)
    glass(fr, 60, 320, W - 120, 860, 36)
    yA, yP, yB = 470, 750, 1030
    for yy, lc, ll, rc, rl in ((yA, UP, 'COMPRA STOP', DN, 'VENTA LÍMITE'), (yB, UP, 'COMPRA LÍMITE', DN, 'VENTA STOP')):
        lib5.dline(fr, 100, yy, W - 100, (110, 110, 120), 2, 12, 8, 1)
        pill(fr, ll, 300, yy - 50, lc, WHITE, 30, 1, 'black'); pill(fr, rl, 780, yy - 50, rc, WHITE, 30, 1, 'black')
    cv2.line(fr, (100, yP), (W - 100, yP), BLUE, 4, cv2.LINE_AA)
    pill(fr, 'PRECIO ACTUAL · 4,200', W / 2, yP, BLUE, WHITE, 32, 1, 'black')
    text(fr, '4,210', 'black', 40, TXT, W / 2, yA + 60, 'c'); text(fr, '4,190', 'black', 40, TXT, W / 2, yB + 60, 'c')
    out.append(fr)
    fr = canvas(DN); chrome(fr, 6, n, DN, tag)
    pill(fr, 'ERROR TÍPICO', 170, 190, DN, WHITE, 32, 1, 'black')
    y = rich(fr, 'Compra límite *arriba* del precio.', 60, 330, 80, 960, DN)
    y = rich(fr, 'Según la plataforma, se ejecuta al instante como si fuera a mercado o te la rechaza.', 60, y + 30, 40, 960, DN, 'semi', (210, 210, 216))
    rows(fr, y + 50, [('¿Quieres comprar más barato?', 'límite'), ('¿Quieres comprar si rompe?', 'stop'), ('¿Tu entrada lleva SL y TP?', 'siempre')], acc, rh=130, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'ORDEN', '', 7, n, tag))
    return 'tipos_ordenes', out

# ================= CARRUSEL I · glosario =================
def car_glos():
    acc = BLUE; n = 6; tag = 'GLOSARIO'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, '12 palabras de trading que tienes que *entender.*', 60, 320, 88, 960, acc)
    rich(fr, 'Sin humo: qué significa cada una, en 1 línea.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    grid = ['PIP', 'LOTE', 'SPREAD', 'SWAP', 'MARGEN', 'STOP', 'R', 'DRAWDOWN']
    for j, w in enumerate(grid):
        x = 60 + (j % 4) * 245; yy = y + 80 + (j // 4) * 120
        rrect(fr, x, yy, 225, 96, 22, (28, 28, 33)); text(fr, w, 'black', 30, TXT, x + 112, yy + 60, 'c')
    out.append(fr)
    terms = [
        [('Pip', 'en divisas, 0.0001 (0.01 en pares con yen)'), ('Punto / tick', 'el movimiento mínimo de un contrato'), ('Lote', 'tamaño estándar de la posición en CFDs')],
        [('Spread', 'diferencia entre precio de compra y venta'), ('Comisión', 'cobro fijo por operación o contrato'), ('Swap', 'costo o pago por dejar un CFD abierto de noche')],
        [('Margen', 'garantía que te bloquean para abrir'), ('Apalancamiento', 'controlar más dinero que el de tu cuenta'), ('Stop loss', 'orden que te saca si te equivocas')],
        [('Take profit', 'orden que cobra en tu objetivo'), ('R', 'lo que arriesgas en un trade (1R)'), ('Drawdown', 'cuánto cae la cuenta desde su punto más alto')],
    ]
    for k, tt in enumerate(terms):
        fr = canvas(acc); chrome(fr, k + 2, n, acc, tag)
        for j, (w, d) in enumerate(tt):
            yy = 200 + j * 340; glass(fr, 60, yy, W - 120, 300, 34)
            text(fr, f'{k * 3 + j + 1:02d}', 'mono', 30, acc, 110, yy + 80, 'l', sp=2)
            text(fr, w, 'black', 66, TXT, 110, yy + 160, 'l')
            rich(fr, d, 110, yy + 225, 36, W - 240, acc, 'semi', (200, 200, 206))
        out.append(fr)
    out.append(cta_slide(acc, 'GLOSARIO', '', 6, n, tag))
    return 'glosario', out

# ================= CARRUSEL J · checklist antes de entrar =================
def car_check():
    acc = UP; n = 7; tag = 'CHECKLIST'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, '12 preguntas *antes de entrar* a un trade.', 60, 320, 92, 960, acc)
    rich(fr, 'Si una sola falla, no entras. Así de simple.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 41, [(12, 4204, 1), (10, 4194.5, 1), (8, 4200, 1)], 4200, 60, 800, 960, 440, compact=True)
    out.append(fr)
    groups = [('Antes del *gráfico*', UP, [('¿Está en mi plan?', 'setup escrito'), ('¿Es mi horario?', 'tu ventana'), ('¿Hay noticia fuerte cerca?', 'calendario')]),
              ('En el *gráfico*', BLUE, [('¿A favor de la tendencia?', 'temporalidad mayor'), ('¿Nivel claro?', 'soporte / resistencia'), ('¿Cerró la vela de confirmación?', 'no antes')]),
              ('Los *números*', GOLD, [('¿Stop donde la idea se rompe?', 'del otro lado'), ('¿Tamaño calculado?', 'riesgo ÷ distancia'), ('¿R:B mínimo de tu plan?', 'si no, no')]),
              ('Tu *cuenta* y tú', DN, [('¿Cuánto te queda del límite diario?', 'en $'), ('¿Cuántos trades llevas hoy?', 'tu máximo'), ('¿Estás tranquilo?', 'sin tilt')])]
    for k, (ttl, col, items) in enumerate(groups):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 62, 840, col)
        for j, (q, sub) in enumerate(items):
            yy = 320 + j * 270; glass(fr, 60, yy, W - 120, 230, 30)
            rrect(fr, 100, yy + 70, 90, 90, 22, col)
            text(fr, '✓', 'black', 56, INK if col == GOLD else WHITE, 145, yy + 135, 'c')
            rich(fr, q, 220, yy + 105, 42, W - 320, col, 'black', TXT)
            text(fr, sub, 'semi', 28, MUTE, 220, yy + 190, 'l')
        out.append(fr)
    fr = canvas(DN); chrome(fr, 6, n, DN, tag)
    pill(fr, 'LA REGLA', 140, 190, DN, WHITE, 32, 1, 'black')
    y = rich(fr, 'Si *una sola* respuesta es no, no entras.', 60, 330, 90, 960, DN)
    rich(fr, 'Otro trade siempre llega. Tu cuenta no se recupera tan fácil.', 60, y + 30, 44, 960, DN, 'bold', TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'CHECK', '', 7, n, tag))
    return 'checklist_entrada', out

# ================= CARRUSEL K · micro vs mini =================
def car_micro():
    acc = GOLD; n = 6; tag = 'CONTRATOS'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, INK, 28, 1, 'black')
    y = rich(fr, 'Micro vs mini: el mismo mercado, *10 veces* menos.', 60, 320, 88, 960, acc)
    rich(fr, 'Valor por punto y por tick de los futuros más operados (CME Group).', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    for j, (a1, b1) in enumerate((('NQ', 'MNQ'), ('ES', 'MES'), ('GC', 'MGC'))):
        x = 60 + j * 330; yy = y + 120
        rrect(fr, x, yy, 300, 230, 26, (28, 28, 33))
        text(fr, a1, 'black', 70, TXT, x + 150, yy + 100, 'c'); text(fr, 'vs ' + b1, 'black', 44, GOLD, x + 150, yy + 180, 'c')
    out.append(fr)
    tables = [('Índices · *Nasdaq-100*', [('NQ · por punto', '$20', 'tick 0.25 = $5.00'), ('MNQ · por punto', '$2', 'tick 0.25 = $0.50')]),
              ('Índices · *S&P 500 y Dow*', [('ES · por punto', '$50', 'tick 0.25 = $12.50'), ('MES · por punto', '$5', 'tick 0.25 = $1.25'),
                                              ('YM · por punto', '$5', 'tick 1 = $5'), ('MYM · por punto', '$0.50', 'tick 1 = $0.50')]),
              ('*Oro*', [('GC · 100 oz · por $1', '$100', 'tick 0.10 = $10'), ('MGC · 10 oz · por $1', '$10', 'tick 0.10 = $1')])]
    for k, (ttl, rws) in enumerate(tables):
        fr = canvas(acc); chrome(fr, k + 2, n, acc, tag); num_badge(fr, k + 1, acc)
        rich(fr, ttl, 170, 210, 58, 840, acc)
        rows(fr, 320, rws, acc, rh=160, vcol=TXT)
        text(fr, 'Fuente: especificaciones de contratos de CME Group.', 'med', 24, MUTE, 60, 320 + len(rws) * 160 + 30, 'l')
        out.append(fr)
    fr = canvas(UP); chrome(fr, 5, n, UP, tag); num_badge(fr, 4, UP)
    rich(fr, '¿Para qué *sirve?*', 170, 210, 62, 840, UP)
    y = rich(fr, 'Con micros ajustas el riesgo fino. Mismo stop de 25 puntos en Nasdaq:', 60, 330, 44, 960, UP, 'bold', TXT)
    rows(fr, y + 40, [('1 NQ', '$500'), ('1 MNQ', '$50'), ('3 MNQ', '$150')], UP, rh=130, vcol=TXT)
    rich(fr, 'Con minis, el salto mínimo de riesgo es *10 veces* más grande.', 60, y + 470, 40, 960, UP, 'bold')
    out.append(fr)
    out.append(cta_slide(acc, 'MICRO', '', 6, n, tag))
    return 'micro_vs_mini', out

# ================= CARRUSEL L · soporte y resistencia =================
def car_sr():
    acc = BLUE; n = 6; tag = 'NIVELES'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Soporte y resistencia en *5 diapositivas.*', 60, 300, 90, 960, acc)
    rich(fr, 'Dónde frena el precio y qué hacer con eso.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 52, [(10, 4191.2, 1), (9, 4208.5, 1), (9, 4190.6, 1), (8, 4209.2, 1), (9, 4191.4, 1), (6, 4203, 1)], 4200, 60, y + 120, 960, 1240 - y - 120, compact=True, extra=(4188, 4212))
    P.zone(fr, 4190, 4192, 0, None, UP, 1, 'SOPORTE', .2); P.zone(fr, 4208.5, 4210, 0, None, DN, 1, 'RESISTENCIA', .2)
    out.append(fr)
    sl = [('*Soporte*', UP, 'Zona donde el precio dejó de caer varias veces: aparecieron compradores.', [('Se marca como', 'zona'), ('Más toques', 'más visible'), ('Stop', 'debajo de la zona')]),
          ('*Resistencia*', DN, 'Zona donde el precio dejó de subir: aparecieron vendedores.', [('Se marca como', 'zona'), ('Objetivo de compras', 'antes de ella'), ('Stop de ventas', 'arriba de la zona')]),
          ('*Cambio de rol*', UP, 'Si rompe la resistencia y cierra arriba, muchas veces esa zona se vuelve soporte.', [('Rompe', 'con cierre'), ('Regresa a la zona', 'retesteo'), ('Aguanta', 'nuevo soporte')]),
          ('Ruptura *falsa*', GOLD, 'Sale solo con una mecha y vuelve a cerrar dentro. Por eso se espera el cierre de la vela.', [('Mecha fuera, cierre dentro', 'falsa'), ('Cierre fuera', 'ruptura'), ('Antes del cierre', 'no sabes')])]
    for k, (ttl, col, d, rws) in enumerate(sl):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 62, 840, col)
        y = rich(fr, d, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rws, col, rh=130, vcol=TXT)
        out.append(fr)
    out[-1] = out[-1]
    out.append(cta_slide(acc, 'NIVEL', '', 6, n, tag))
    return 'soporte_resistencia', out

# ================= CARRUSEL M · noticias de alto impacto =================
def car_news():
    acc = GOLD; n = 6; tag = 'NOTICIAS'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, INK, 28, 1, 'black')
    y = rich(fr, 'Las noticias que *más mueven* el mercado.', 60, 320, 90, 960, acc)
    rich(fr, 'Qué son, a qué hora salen en México y qué hacer antes.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 57, [(10, 4200.5, .4), (1, 4192, 3), (1, 4206, 3), (8, 4203, 1.2)], 4200, 60, 820, 960, 420, compact=True)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Las *3 grandes*', 170, 210, 62, 840, acc)
    rows(fr, 300, [('Empleo EE. UU. (NFP)', '07:30', 'normalmente el primer viernes del mes'), ('Inflación (CPI)', '07:30', 'una vez al mes'),
                   ('Tasas de la Fed', '13:00', '8 reuniones al año · conferencia 13:30')], acc, rh=150, vcol=TXT)
    text(fr, 'Hora del centro de México (UTC−6), invierno. En verano de EE. UU., 1 hora antes.', 'med', 24, MUTE, 60, 800, 'l')
    out.append(fr)
    fr = canvas(BLUE); chrome(fr, 3, n, BLUE, tag); num_badge(fr, 2, BLUE)
    rich(fr, 'También se *sienten*', 170, 210, 60, 840, BLUE)
    rows(fr, 300, [('Solicitudes de desempleo', '07:30', 'cada jueves'), ('PIB de EE. UU.', '07:30', 'trimestral, con revisiones'),
                   ('ISM manufacturero', '09:00', 'primer día hábil del mes')], BLUE, rh=150, vcol=TXT)
    text(fr, 'Revisa el impacto (alto / medio / bajo) en tu calendario económico.', 'med', 24, MUTE, 60, 800, 'l')
    out.append(fr)
    fr = canvas(DN); chrome(fr, 4, n, DN, tag); num_badge(fr, 3, DN)
    rich(fr, 'Qué *pasa* al salir', 170, 210, 60, 840, DN)
    rows(fr, 300, [('El precio', 'brinca'), ('El spread', 'se abre'), ('Tu stop', 'se desliza')], DN, rh=120, vcol=TXT)
    y = rich(fr, 'Stop de $5 con 20 oz = $100. Con $3 de deslizamiento pierdes *$160*.', 60, 700, 44, 960, DN, 'bold', TXT)
    out.append(fr)
    fr = canvas(UP); chrome(fr, 5, n, UP, tag); num_badge(fr, 4, UP)
    rich(fr, 'Tu *plan* de la semana', 170, 210, 58, 840, UP)
    rows(fr, 300, [('Domingo', 'revisa el calendario'), ('Antes del dato', 'fuera o menos tamaño'), ('Después', 'espera que se calme'),
                   ('Cuenta fondeada', 'lee sus reglas')], UP, rh=120, vcol=TXT)
    text(fr, 'Algunas firmas limitan operar cerca de noticias de alto impacto.', 'med', 24, MUTE, 60, 830, 'l')
    out.append(fr)
    out.append(cta_slide(acc, 'NOTICIAS', '', 6, n, tag))
    return 'noticias_alto_impacto', out

# ================= CARRUSEL N · mover a breakeven =================
def car_be():
    acc = BLUE; n = 6; tag = 'BREAKEVEN'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Mover a *breakeven*: cuándo sí y cuándo te cuesta.', 60, 300, 86, 960, acc)
    rich(fr, 'Llevar el stop a tu precio de entrada para ya no perder.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 64, [(8, 4197, 1), (6, 4200, .8), (10, 4207, 1), (6, 4205, 1)], 4199, 60, 820, 960, 420, compact=True, extra=(4194, 4211))
    P.position(fr, 'long', 14, 4200, 4195, 4210, .9, i1=29, qty_label='20 oz')
    P.hline(fr, 4200, BLUE, 'stop → entrada', 1, x0=P.X(20), dash=False, th=3, tag=False)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Qué *es*', 170, 210, 62, 840, acc)
    y = rich(fr, 'El precio va a tu favor y mueves el stop a tu entrada. Si regresa, sales en cero (más o menos).', 60, 330, 46, 960, acc, 'bold', TXT)
    rows(fr, y + 50, [('Entrada', '4,200'), ('Stop inicial', '4,195'), ('Precio llega a', '4,205 (+1R)'), ('Stop nuevo', '4,200')], acc, rh=118, vcol=TXT)
    out.append(fr)
    fr = canvas(DN); chrome(fr, 3, n, DN, tag); num_badge(fr, 2, DN)
    rich(fr, 'El error: *muy pronto*', 170, 210, 58, 840, DN)
    y = rich(fr, 'Si lo mueves con +$1 o +$2, el ruido normal del mercado te saca. Y luego el precio se va a tu objetivo sin ti.', 60, 330, 46, 960, DN, 'bold', TXT)
    rows(fr, y + 50, [('Breakeven en +0.2R', 'te saca el ruido'), ('Resultado', '0R en vez de +2R')], DN, rh=118, vcol=TXT)
    out.append(fr)
    fr = canvas(UP); chrome(fr, 4, n, UP, tag); num_badge(fr, 3, UP)
    rich(fr, 'Reglas *comunes*', 170, 210, 62, 840, UP)
    rows(fr, 300, [('Después de +1R', 'regla fija'), ('Al romper estructura', 'nuevo mínimo más alto'), ('Tras tomar un parcial', 'resto en cero')], UP, rh=130, vcol=TXT)
    text(fr, 'Elige una, escríbela en tu plan y no la cambies a media operación.', 'med', 26, MUTE, 60, 760, 'l')
    out.append(fr)
    fr = canvas(GOLD); chrome(fr, 5, n, GOLD, tag); num_badge(fr, 4, GOLD)
    rich(fr, 'Ojo con los *costos*', 170, 210, 60, 840, GOLD)
    y = rich(fr, 'Con comisión, salir en tu entrada exacta es una pérdida pequeña. Tu breakeven real es entrada + costos.', 60, 330, 46, 960, GOLD, 'bold', TXT)
    rows(fr, y + 50, [('Sale en la entrada', '−comisión'), ('Breakeven real', 'entrada + costos')], GOLD, rh=118, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'BE', '', 6, n, tag))
    return 'breakeven', out

# ================= CARRUSEL O · rutina post-mercado =================
def car_post():
    acc = UP; n = 6; tag = 'RUTINA'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, 'Tu rutina *después* de operar, en 10 minutos.', 60, 320, 90, 960, acc)
    rich(fr, 'Lo que haces al cerrar el día decide cómo operas mañana.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    yy = y + 110
    for j, (m, s_) in enumerate((('2 min', 'capturas'), ('3 min', 'números'), ('3 min', 'revisión'), ('2 min', 'mañana'))):
        x = 60 + j * 245; rrect(fr, x, yy, 225, 200, 24, (28, 28, 33))
        text(fr, m, 'black', 48, UP, x + 112, yy + 95, 'c'); text(fr, s_, 'semi', 28, TXT, x + 112, yy + 150, 'c')
    out.append(fr)
    steps = [('*Captura* cada trade', UP, 'Entrada, stop y salida marcados en el gráfico. Aunque haya sido una pérdida.',
              [('Gráfico', 'antes y después'), ('Niveles', 'marcados')]),
             ('Anota los *números*', BLUE, 'El resultado en R, no solo en dinero. Y si seguiste tu plan: sí o no.',
              [('Resultado', 'en R'), ('¿Seguí el plan?', 'sí / no'), ('Trades del día', 'vs tu máximo')]),
             ('Revisa *sin juzgarte*', GOLD, 'Una cosa que hiciste bien y un error. Solo uno, para trabajarlo mañana.',
              [('Hice bien', '1 cosa'), ('Error', '1 cosa'), ('Cómo me sentí', 'calma / tilt')]),
             ('Prepara *mañana*', DN, 'Niveles clave, noticias del día y tu horario. Así no improvisas al abrir.',
              [('Niveles', 'marcados'), ('Noticias', 'con hora'), ('Ventana', 'definida')])]
    for k, (ttl, col, body, rr) in enumerate(steps):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 58, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=118, vcol=TXT)
        out.append(fr)
    out.append(cta_slide(acc, 'RUTINA', '', 6, n, tag))
    return 'rutina_post_mercado', out

# ================= CARRUSEL P · tu R:B real =================
def car_rbreal():
    acc = GOLD; n = 6; tag = 'R:B REAL'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, INK, 28, 1, 'black')
    y = rich(fr, 'Tu R:B en el plan dice 1:2. *¿Y en la realidad?*', 60, 320, 90, 960, acc)
    rich(fr, 'La diferencia entre lo que planeas y lo que cierras.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    yy = y + 120
    for j, (a1, b1, c1) in enumerate((('PLAN', '1:2', BLUE), ('REAL', '1:1.3', DN))):
        x = 60 + j * 495; rrect(fr, x, yy, 465, 230, 26, (28, 28, 33))
        text(fr, a1, 'xb', 34, MUTE, x + 232, yy + 70, 'c'); text(fr, b1, 'black', 96, c1, x + 232, yy + 185, 'c')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'Por qué *se encoge*', 170, 210, 60, 840, acc)
    rows(fr, 300, [('Cierras antes del objetivo', 'miedo'), ('Alejas el stop', 'pérdida > 1R'), ('Deslizamiento y costos', 'te comen R')], acc, rh=130, vcol=TXT)
    out.append(fr)
    fr = canvas(BLUE); chrome(fr, 3, n, BLUE, tag); num_badge(fr, 2, BLUE)
    rich(fr, 'Un *ejemplo*', 170, 210, 62, 840, BLUE)
    rows(fr, 300, [('Ganancia promedio', '+1.4R', 'plan: +2R'), ('Pérdida promedio', '−1.1R', 'plan: −1R'), ('R:B real', '1:1.3', '1.4 ÷ 1.1')], BLUE, rh=150, vcol=TXT)
    out.append(fr)
    fr = canvas(DN); chrome(fr, 4, n, DN, tag); num_badge(fr, 3, DN)
    rich(fr, 'Lo que *cambia*', 170, 210, 62, 840, DN)
    y = rich(fr, 'Win rate mínimo = pérdida ÷ (pérdida + ganancia).', 60, 330, 44, 960, DN, 'bold', TXT)
    rows(fr, y + 50, [('Con el plan (1R vs 2R)', '33%'), ('Con lo real (1.1R vs 1.4R)', '44%')], DN, rh=130, vcol=TXT)
    text(fr, 'Con el mismo win rate, lo real puede pasar de ganar a perder.', 'med', 26, MUTE, 60, y + 360, 'l')
    out.append(fr)
    fr = canvas(UP); chrome(fr, 5, n, UP, tag); num_badge(fr, 4, UP)
    rich(fr, 'Cómo *medirlo*', 170, 210, 62, 840, UP)
    rows(fr, 300, [('Anota cada resultado', 'en R'), ('Ganancias y pérdidas', 'promedio aparte'), ('Compara con tu plan', 'cada semana')], UP, rh=130, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'REAL', '', 6, n, tag))
    return 'rb_real', out

# ================= CARRUSEL Q · parciales =================
def car_parc():
    acc = BLUE; n = 6; tag = 'PARCIALES'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Tomar *parciales*: lo que ganas y lo que dejas.', 60, 300, 88, 960, acc)
    rich(fr, 'Cerrar una parte de la posición antes del objetivo.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 77, [(8, 4197, 1), (6, 4200, .8), (8, 4205.5, 1), (8, 4210.5, 1)], 4199, 60, 820, 960, 420, compact=True, extra=(4194, 4212))
    P.position(fr, 'long', 14, 4200, 4195, 4210, .9, i1=29, qty_label='20 oz')
    P.hline(fr, 4205, GOLD, 'parcial 10 oz', 1, x0=P.X(14), dash=True, th=2, tag=False)
    out.append(fr)
    fr = canvas(acc); chrome(fr, 2, n, acc, tag); num_badge(fr, 1, acc)
    rich(fr, 'El *ejemplo*', 170, 210, 62, 840, acc)
    rows(fr, 300, [('Oro: entrada 4,200', 'stop 4,195'), ('20 oz', '1R = $100'), ('Objetivo 4,210', '+2R = $200')], acc, rh=130, vcol=TXT)
    out.append(fr)
    fr = canvas(UP); chrome(fr, 3, n, UP, tag); num_badge(fr, 2, UP)
    rich(fr, 'Si llega al *objetivo*', 170, 210, 58, 840, UP)
    rows(fr, 300, [('10 oz en +1R (4,205)', '+$50'), ('10 oz en +2R (4,210)', '+$100'), ('Total con parcial', '+1.5R'), ('Sin parcial', '+2R')], UP, rh=125, vcol=TXT)
    out.append(fr)
    fr = canvas(GOLD); chrome(fr, 4, n, GOLD, tag); num_badge(fr, 3, GOLD)
    rich(fr, 'Si *regresa* tras +1R', 170, 210, 58, 840, GOLD)
    rows(fr, 300, [('Con parcial + stop a entrada', '+0.5R'), ('Sin parcial, stop a entrada', '0R'), ('Sin parcial ni breakeven', '−1R')], GOLD, rh=130, vcol=TXT)
    text(fr, 'Sin contar comisiones.', 'med', 26, MUTE, 60, 720, 'l')
    out.append(fr)
    fr = canvas(acc); chrome(fr, 5, n, acc, tag); num_badge(fr, 4, acc)
    rich(fr, 'La *regla*', 170, 210, 62, 840, acc)
    y = rich(fr, 'Los parciales bajan la variación de tus resultados, pero también tu R promedio. Decide antes y escríbelo en tu plan.', 60, 330, 46, 960, acc, 'bold', TXT)
    rows(fr, y + 50, [('Cuándo', 'nivel fijo (ej. +1R)'), ('Cuánto', '% fijo (ej. 50%)')], acc, rh=120, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'PARCIAL', '', 6, n, tag))
    return 'parciales', out

# ================= CARRUSEL R · errores al pasar a fondeada =================
def car_errf():
    acc = DN; n = 7; tag = 'FONDEADA'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, '5 errores al pasar a *cuenta fondeada*.', 60, 320, 92, 960, acc)
    y = rich(fr, 'Pasar el reto es la mitad. Mantener la cuenta es la otra.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    for j, s_ in enumerate(('Subir el tamaño', 'Correr al retiro', 'No leer las reglas nuevas', 'Ignorar la consistencia', 'Olvidar el trailing')):
        yy = y + 60 + j * 88; rrect(fr, 60, yy, W - 120, 72, 18, (28, 28, 33))
        text(fr, str(j + 1), 'black', 36, acc, 100, yy + 49, 'c'); text(fr, s_, 'bold', 32, TXT, 140, yy + 48, 'l')
    out.append(fr)
    errs = [('Subir el *tamaño*', 'Pasaste con 0.5% por trade. No cambies a 2% porque "ya es real".', [('Riesgo en el reto', '0.5%'), ('Riesgo en la fondeada', 'el mismo')]),
            ('Correr al *retiro*', 'Operar de más para cobrar rápido es la forma más rápida de perder la cuenta.', [('Trades por día', 'tu máximo'), ('Meta', 'consistencia')]),
            ('No leer las *reglas nuevas*', 'Muchas firmas cambian reglas en la fondeada: noticias, consistencia, días de retiro.', [('Antes de operar', 'lee todo'), ('Duda', 'pregunta a soporte')]),
            ('Ignorar la *consistencia*', 'Algunas firmas limitan cuánto puede pesar tu mejor día sobre el total.', [('Un día gigante', 'puede frenar tu retiro'), ('Mejor', 'días parecidos')]),
            ('Olvidar el *trailing*', 'En muchas de futuros el límite sube con tu cuenta. Tu colchón real es menor de lo que crees.', [('Colchón real', 'balance − límite'), ('Revísalo', 'cada día')])]
    cols = [GOLD, BLUE, DN, GOLD, BLUE]
    for k, (ttl, body, rr) in enumerate(errs):
        col = cols[k]; fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 58, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=120, vcol=TXT)
        out.append(fr)
    out.append(cta_slide(UP, 'FONDEADA', '', 7, n, tag))
    return 'errores_fondeada', out

# ================= CARRUSEL S · tamaño de posición =================
def car_size():
    acc = BLUE; n = 6; tag = 'TAMAÑO'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, 'Cómo calcular *cuánto* comprar en cada trade.', 60, 320, 90, 960, acc)
    rich(fr, 'Primero decides cuánto arriesgar. El tamaño sale de ahí.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    rrect(fr, 60, y + 120, W - 120, 220, 28, (24, 30, 52))
    text(fr, 'Tamaño =', 'black', 48, TXT, W / 2, y + 195, 'c')
    text(fr, 'riesgo $ ÷ (stop × valor por punto)', 'black', 40, BLUE, W / 2, y + 280, 'c')
    out.append(fr)
    ex = [('*Oro* (CFD)', GOLD, [('Riesgo', '$100'), ('Stop', '$5'), ('1 lote = 100 oz', '$100 por $1'), ('Tamaño', '0.20 lotes')], '100 ÷ (5 × 100) = 0.20'),
          ('*Nasdaq* (micro)', BLUE, [('Riesgo', '$100'), ('Stop', '25 puntos'), ('MNQ', '$2 por punto'), ('Tamaño', '2 MNQ')], '100 ÷ (25 × 2) = 2'),
          ('*EURUSD*', UP, [('Riesgo', '$100'), ('Stop', '20 pips'), ('1 lote', '$10 por pip'), ('Tamaño', '0.50 lotes')], '100 ÷ (20 × 10) = 0.50')]
    for k, (ttl, col, rr, eq) in enumerate(ex):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 62, 840, col)
        y = rows(fr, 300, rr, col, rh=118, vcol=TXT)
        rrect(fr, 60, y + 30, W - 120, 120, 24, (28, 28, 33)); text(fr, eq, 'black', 44, col, W / 2, y + 108, 'c')
        out.append(fr)
    fr = canvas(DN); chrome(fr, 5, n, DN, tag); num_badge(fr, 4, DN)
    rich(fr, 'Si no da *exacto*', 170, 210, 60, 840, DN)
    y = rich(fr, 'Redondea hacia abajo. Si el stop es tan grande que ni el tamaño mínimo cabe en tu riesgo, ese trade no es para tu cuenta.', 60, 330, 46, 960, DN, 'bold', TXT)
    rows(fr, y + 50, [('2.6 contratos', '→ 2'), ('Mínimo > tu riesgo', 'no entras')], DN, rh=120, vcol=TXT)
    out.append(fr)
    out.append(cta_slide(acc, 'TAMAÑO', '', 6, n, tag))
    return 'tamano_posicion', out

# ================= CARRUSEL T · plan de trading en 1 página =================
def car_plan():
    acc = UP; n = 6; tag = 'PLAN'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, 'Tu plan de trading *en 1 página*.', 60, 320, 92, 960, acc)
    rich(fr, '8 respuestas que tienes que escribir antes de operar.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    for j, s_ in enumerate(('Qué opero', 'Cuándo', 'Qué setup', 'Cuánto arriesgo', 'Cuándo paro', 'Cómo gestiono', 'Cómo reviso', 'Qué cambio')):
        x = 60 + (j % 2) * 490; yy = y + 70 + (j // 2) * 92
        rrect(fr, x, yy, 470, 76, 18, (28, 28, 33)); text(fr, str(j + 1), 'black', 34, UP, x + 36, yy + 50, 'c'); text(fr, s_, 'bold', 30, TXT, x + 70, yy + 49, 'l')
    out.append(fr)
    pages_ = [('*Qué* y *cuándo*', BLUE, [('Mercados', 'ej. oro y Nasdaq'), ('Horario', 'ej. 07:00 – 10:00'), ('No opero', 'noticias fuertes')]),
              ('Tu *setup*', GOLD, [('Contexto', 'tendencia en 1 h'), ('Zona', 'nivel marcado'), ('Gatillo', 'vela de confirmación')]),
              ('Tu *riesgo*', DN, [('Por trade', 'ej. 0.5%'), ('Límite diario', 'ej. 2 pérdidas'), ('Trades por día', 'máximo 3')]),
              ('Gestión y *revisión*', UP, [('Stop', 'del otro lado de la zona'), ('Objetivo', 'siguiente nivel'), ('Revisión', 'cada viernes')])]
    for k, (ttl, col, rr) in enumerate(pages_):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 60, 840, col)
        rows(fr, 300, rr, col, rh=130, vcol=TXT)
        text(fr, 'Ejemplos: cambia cada valor por el tuyo.', 'med', 26, MUTE, 60, 720, 'l')
        out.append(fr)
    out.append(cta_slide(acc, 'PLAN', '', 6, n, tag))
    return 'plan_trading', out

# ================= CARRUSEL U · liquidez en 4 slides =================
def car_liq():
    acc = GOLD; n = 6; tag = 'LIQUIDEZ'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Liquidez y barridos en *4 slides*.', 60, 300, 90, 960, acc)
    rich(fr, 'Por qué el precio toca tu stop y luego se va.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    P, S = mini_chart(fr, 88, [(8, 4199, 1), (8, 4194.4, 1), (8, 4201, 1), (6, 4194.6, 1), (1, 4196, 2.2), (8, 4205, 1)], 4199, 60, 820, 960, 420, compact=True, extra=(4190, 4207))
    P.hline(fr, 4194.2, GOLD, 'mínimos iguales', 1, tag=False)
    out.append(fr)
    pages_ = [('Qué *es*', BLUE, 'Donde hay muchas órdenes esperando: stops y órdenes pendientes.', [('Arriba de máximos', 'stops de cortos'), ('Abajo de mínimos', 'stops de largos')]),
              ('Dónde *se junta*', GOLD, 'En lo que todos ven: máximos y mínimos del día, dobles techos y suelos, niveles redondos.', [('Mínimos iguales', 'mucha liquidez'), ('Nivel redondo', 'ej. 4,200')]),
              ('Barrido vs *ruptura*', DN, 'Lo que decide es el cierre de la vela.', [('Mecha fuera, cierra dentro', 'barrido'), ('Cierra fuera y sigue', 'ruptura')]),
              ('Y tu *stop*', UP, 'Si está justo en el nivel obvio, es parte de esa liquidez. Dale espacio del otro lado de la zona.', [('Stop en el nivel', 'fácil de tomar'), ('Stop con espacio', 'más aire')])]
    for k, (ttl, col, body, rr) in enumerate(pages_):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 60, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=120, vcol=TXT)
        out.append(fr)
    out.append(cta_slide(acc, 'LIQUIDEZ', '', 6, n, tag))
    return 'liquidez_4', out

# ================= CARRUSEL V · rutina pre-mercado =================
def car_pre():
    acc = BLUE; n = 6; tag = 'PREMERCADO'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    pill(fr, 'GUARDA ESTO', 160, 190, acc, WHITE, 28, 1, 'black')
    y = rich(fr, 'Tu rutina *antes* de operar, en 15 minutos.', 60, 320, 90, 960, acc)
    rich(fr, 'Llegar con un plan cambia cómo tomas cada decisión.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    yy = y + 110
    for j, (m, s_) in enumerate((('3 min', 'contexto'), ('4 min', 'niveles'), ('3 min', 'noticias'), ('5 min', 'plan'))):
        x = 60 + j * 245; rrect(fr, x, yy, 225, 200, 24, (28, 28, 33))
        text(fr, m, 'black', 48, BLUE, x + 112, yy + 95, 'c'); text(fr, s_, 'semi', 28, TXT, x + 112, yy + 150, 'c')
    out.append(fr)
    steps = [('Mira el *contexto*', BLUE, 'Empieza en la temporalidad grande: ¿tendencia o rango? Eso decide qué buscas hoy.',
              [('4H o diario', 'tendencia o rango'), ('Sesgo del día', 'compras / ventas / nada')]),
             ('Marca tus *niveles*', GOLD, 'Solo los que vas a usar. Menos líneas, más claridad.',
              [('Ayer', 'máximo y mínimo'), ('Asia', 'máximo y mínimo'), ('Zonas claras', '2 o 3')]),
             ('Revisa las *noticias*', DN, 'Anota la hora de los datos fuertes en hora de México. Cerca de esa hora no entras.',
              [('Alto impacto', 'con su hora'), ('Sin trades', 'ej. ±15 min')]),
             ('Escribe tu *plan del día*', UP, 'Qué setup esperas, dónde, cuánto arriesgas y cuándo paras.',
              [('Setup', 'cuál y dónde'), ('Riesgo', 'ej. 0.5% por trade'), ('Paro si', 'ej. 2 pérdidas')])]
    for k, (ttl, col, body, rr) in enumerate(steps):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 58, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=118, vcol=TXT)
        out.append(fr)
    out.append(cta_slide(acc, 'PREMERCADO', '', 6, n, tag))
    return 'rutina_pre_mercado', out

# ================= CARRUSEL W · cuándo NO operar =================
def car_nop():
    acc = DN; n = 6; tag = 'NO OPERAR'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Cuándo *NO* operar: 12 momentos.', 60, 320, 92, 960, acc)
    rich(fr, 'No operar también es una decisión de trading.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    for j, (s_, c) in enumerate((('El mercado', GOLD), ('Tu estado', DN), ('Tus reglas', BLUE), ('Sin setup', UP))):
        x = 60 + (j % 2) * 490; yy = y + 80 + (j // 2) * 110
        rrect(fr, x, yy, 470, 92, 20, (28, 28, 33)); rrect(fr, x, yy, 8, 92, 4, c); text(fr, s_, 'bold', 34, TXT, x + 40, yy + 58, 'l')
    out.append(fr)
    pages_ = [('Por *el mercado*', GOLD, 'Momentos en que el precio no se comporta como tu setup espera.',
               [('Noticia fuerte en minutos', 'espera'), ('Fuera de tu horario', 'espera'), ('Feriado o cierre corto', 'espera')]),
              ('Por *tu estado*', DN, 'Tu cabeza también es una condición de mercado.',
               [('Cansado o sin dormir', 'no'), ('Enojado tras una pérdida', 'no'), ('Necesitas ese dinero hoy', 'no')]),
              ('Por *tus reglas*', BLUE, 'Si llegaste a un límite, el día terminó. Sin excepciones.',
               [('Límite diario tocado', 'cierra'), ('Máximo de trades', 'cierra'), ('Regla de pérdidas seguidas', 'cierra')]),
              ('Sin *setup*', UP, 'Esperar es parte del plan. El mercado abre todos los días.',
               [('No hay setup', 'espera'), ('Setup a medias', 'no cuenta'), ('"Por si acaso"', 'no')])]
    for k, (ttl, col, body, rr) in enumerate(pages_):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 60, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=118, vcol=col)
        out.append(fr)
    out.append(cta_slide(acc, 'NO OPERAR', '', 6, n, tag))
    return 'cuando_no_operar', out

# ================= CARRUSEL X · temporalidades =================
def car_tf():
    acc = BLUE; n = 6; tag = 'TEMPORALIDADES'; out = []
    fr = canvas(acc); chrome(fr, 1, n, acc, tag)
    y = rich(fr, 'Temporalidades *de arriba hacia abajo*.', 60, 300, 88, 960, acc)
    rich(fr, 'La grande decide la dirección. La chica, solo el momento.', 60, y + 20, 38, 900, acc, 'semi', (200, 200, 206))
    for j, (tf_, s_, c) in enumerate((('4H', 'dirección', BLUE), ('1H', 'zona', GOLD), ('15m', 'entrada', UP))):
        yy = y + 150 + j * 130; x = 60 + j * 90
        rrect(fr, x, yy, W - 120 - j * 180, 110, 22, (28, 28, 33)); rrect(fr, x, yy, 8, 110, 4, c)
        text(fr, tf_, 'black', 52, c, x + 40, yy + 74, 'l'); text(fr, s_, 'bold', 36, TXT, x + W - 120 - j * 180 - 36, yy + 70, 'r')
    out.append(fr)
    pages_ = [('*4H*: la dirección', BLUE, 'Cómo van los máximos y mínimos te dice qué buscar.',
               [('Cada vez más altos', 'compras'), ('Cada vez más bajos', 'ventas'), ('Sin orden claro', 'rango')]),
              ('*1H*: la zona', GOLD, 'Dónde te interesa entrar a favor de esa dirección.',
               [('Dirección bajista', 'zona arriba'), ('Dirección alcista', 'zona abajo')]),
              ('*15m*: la entrada', UP, 'Dentro de la zona esperas la señal de tu plan. El stop va del otro lado de la zona.',
               [('Señal', 'la de tu plan'), ('Stop', 'fuera de la zona')]),
              ('Combinaciones *comunes*', DN, 'Guía común: cada temporalidad, de 4 a 6 veces la siguiente.',
               [('Swing', 'semana · día · 4H'), ('Intradía', '4H · 1H · 15m'), ('Corto plazo', '1H · 15m · 3m')])]
    for k, (ttl, col, body, rr) in enumerate(pages_):
        fr = canvas(col); chrome(fr, k + 2, n, col, tag); num_badge(fr, k + 1, col)
        rich(fr, ttl, 170, 210, 60, 840, col)
        y = rich(fr, body, 60, 330, 46, 960, col, 'bold', TXT)
        rows(fr, y + 50, rr, col, rh=118, vcol=TXT)
        out.append(fr)
    out.append(cta_slide(acc, 'TEMPORALIDADES', '', 6, n, tag))
    return 'temporalidades', out

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sel = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    for fn in (car_punto, car_apal, car_fut, car_dd, car_wr, car_ses, car_costos, car_ordenes, car_glos, car_check, car_micro, car_sr, car_news, car_be, car_post, car_rbreal, car_parc, car_errf, car_size, car_plan, car_liq, car_pre, car_nop, car_tf):
        if sel and fn.__name__ not in sel: continue
        cid, slides = fn()
        for i, fr in enumerate(slides): save(fr, f'{OUT}/{cid}_{i + 1}.jpg')
        print(cid, len(slides))
