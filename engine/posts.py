import sys, json, os
sys.path.insert(0, '/home/claude/work')
from lib4 import *
PH = 1350
def bg_post():
    yy, xx = np.mgrid[0:PH, 0:W].astype(np.float32)
    t = yy / PH
    top = np.array([247, 247, 249], np.float32); bot = np.array([226, 227, 232], np.float32)
    img = top * (1 - t[..., None]) + bot * t[..., None]
    d = np.hypot((xx - W * 0.5) / (W * 0.7), (yy - PH * 0.25) / (PH * 0.5))
    img += (np.clip(1 - d, 0, 1) ** 1.6)[..., None] * 8
    full = np.zeros((H, W, 3), np.uint8); full[:PH] = np.clip(img, 0, 255).astype(np.uint8)
    return full
BGP = bg_post()
def frame(i, n, seed=0):
    fr = BGP.copy()
    if i == 0 or i == n - 1:
        pos = [(900, 230, 2.4), (200, 230, -0.7)][(i + seed) % 2]
        paste(fr, BLOB_A, pos[0], pos[1], pos[2], 0.95, 0.7)
    return fr
def footer(fr, i, n):
    tw = twidth('CaelumJournal', FBLD, 30, -1); lw = LOGO_S.shape[1]
    x0 = 70
    paste(fr, LOGO_S, x0 + lw / 2, PH - 78, 0.0, 1.0)
    text(fr, 'CaelumJournal', FBLD, 30, (60, 60, 68), x=x0 + lw + 14, y=PH - 94, spacing=-1)
    ctext(fr, '%d / %d' % (i + 1, n), FMONO, 26, MUTE, W - 120, PH - 92, sp=4)
    if i < n - 1:
        line(fr, (W - 70, PH - 78), (W - 40, PH - 78), INK, 5); line(fr, (W - 52, PH - 90), (W - 40, PH - 78), INK, 5); line(fr, (W - 52, PH - 66), (W - 40, PH - 78), INK, 5)
def eyebrow(fr, txt, y):
    w = twidth(txt, FMONO, 26, 8)
    cv2.circle(fr, (int(W / 2 - w / 2 - 24), int(y + 16)), 9, BLUE, -1, cv2.LINE_AA)
    ctext(fr, txt, FMONO, 26, MUTE, W / 2, y, sp=8)
def wrap(txt, font, size, maxw):
    words = txt.split(); lines = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if twidth(t2, font, size) <= maxw: cur = t2
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines
COL = {'ink': INK, 'red': RED, 'green': GREEN, 'blue': BLUE, 'mute': MUTE}
def slide(s, i, n, tag, seed):
    fr = frame(i, n, seed)
    k = s['type']
    TY = 150; CY = 300
    if k == 'cover':
        lines = s['lines']; hh = 230 + 150 * len(lines)
        y0 = (PH - hh) / 2 - 40
        card(fr, 60, y0, 960, hh, 64)
        eyebrow(fr, tag, y0 + 50)
        for j, (tx, c) in enumerate(lines):
            ctext(fr, tx, FBLK, fit(tx, FBLK, 860, 140), COL[c], W / 2, y0 + 120 + j * 150, sp=-6)
        if s.get('sub'):
            ctext(fr, s['sub'], FSEMI, 40, MUTE, W / 2, y0 + hh + 40, sp=0)
    elif k == 'list':
        ctext(fr, s['title'], FBLK, fit(s['title'], FBLK, 940, 84), INK, W / 2, TY, sp=-3)
        y = CY
        for j, it in enumerate(s['items']):
            body = wrap(it[1], FMED, 36, 700) if len(it) > 1 and it[1] else []
            hh = 120 + 46 * len(body)
            card(fr, 70, y, 940, hh, 44)
            c = COL[it[2]] if len(it) > 2 else BLUE
            cv2.circle(fr, (150, int(y + 60)), 34, c, -1, cv2.LINE_AA)
            ctext(fr, str(j + 1), FBLK, 40, WHITE, 150, y + 36)
            text(fr, it[0], FBLD, 44, INK, x=230, y=y + 34, spacing=-1)
            for m, bl in enumerate(body):
                text(fr, bl, FMED, 36, MUTE, x=230, y=y + 96 + m * 46)
            y += hh + 26
    elif k == 'formula':
        ctext(fr, s['title'], FBLK, fit(s['title'], FBLK, 940, 84), INK, W / 2, TY, sp=-3)
        card(fr, 70, 290, 940, 260, 52)
        ctext(fr, 'FÓRMULA', FMONO, 24, MUTE, W / 2, 318, sp=6)
        for j, fl in enumerate(s['formula']):
            ctext(fr, fl, FBLK, fit(fl, FBLK, 860, 56), BLUE, W / 2, 370 + j * 74, sp=-2)
        y = 610
        card(fr, 70, y, 940, 110 + 74 * len(s['rows']), 52)
        ctext(fr, s.get('ex', 'EJEMPLO'), FMONO, 24, MUTE, W / 2, y + 28, sp=6)
        for j, (a_, b_, c_) in enumerate(s['rows']):
            yy = y + 84 + j * 74
            text(fr, a_, FSEMI, 38, MUTE, x=140, y=yy)
            bw = twidth(b_, FBLK, 44)
            text(fr, b_, FBLK, 44, COL[c_], x=W - 120 - bw, y=yy - 4, spacing=-1)
            if j < len(s['rows']) - 1:
                cv2.line(fr, (130, int(yy + 62)), (950, int(yy + 62)), (230, 230, 234), 2, cv2.LINE_AA)
    elif k == 'compare':
        ctext(fr, s['title'], FBLK, fit(s['title'], FBLK, 940, 84), INK, W / 2, TY, sp=-3)
        for j, colm in enumerate(s['cols']):
            x = 70 + j * 480
            card(fr, x, 290, 460, 760, 48, tint=(14, 14, 16) if colm.get('dark') else None)
            fg = WHITE if colm.get('dark') else INK
            ctext(fr, colm['name'], FMONO, 26, (190, 190, 196) if colm.get('dark') else MUTE, x + 230, 330, sp=6)
            for m, (lab, val, c_) in enumerate(colm['rows']):
                yy = 400 + m * 150
                ctext(fr, lab, FSEMI, 32, (190, 190, 196) if colm.get('dark') else MUTE, x + 230, yy, sp=0)
                ctext(fr, val, FBLK, fit(val, FBLK, 400, 70), COL.get(c_, fg) if c_ != 'ink' else fg, x + 230, yy + 44, sp=-2)
        if s.get('note'):
            for m, ln in enumerate(wrap(s['note'], FSEMI, 38, 920)):
                ctext(fr, ln, FSEMI, 38, INK, W / 2, 1090 + m * 50, sp=0)
    elif k == 'rule':
        card(fr, 60, 230, 960, 640, 64)
        eyebrow(fr, 'LA REGLA', 280)
        y = 350
        for ln in wrap(s['l1'], FSEMI, 52, 840):
            ctext(fr, ln, FSEMI, 52, (80, 80, 88), W / 2, y); y += 66
        y += 20
        sz = min(fit(x, FBLK, 860, 104) for x in s['l2'])
        for ln in s['l2']:
            ctext(fr, ln, FBLK, sz, RED, W / 2, y, sp=-4); y += sz * 1.12
        ctext(fr, 'Información general, no asesoría financiera.', FMED, 26, MUTE, W / 2, 820, sp=0)
        pill(fr, s.get('cta', 'Guárdalo para tu próximo trade'), FBLD, 46, W / 2, 940, 1.0, INK, GREEN, h=116)
    footer(fr, i, n)
    return fr[:PH]
def build(post):
    out = []
    n = len(post['slides'])
    for i, s in enumerate(post['slides']):
        im = slide(s, i, n, post['tag'], post.get('seed', 0))
        p = f"/home/claude/work/posts/{post['id']}_{i + 1}.jpg"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        Image.fromarray(im).save(p, quality=92)
        out.append(p)
    return out
if __name__ == '__main__':
    data = json.load(open(sys.argv[1]))
    for post in data:
        if len(sys.argv) > 2 and post['id'] not in sys.argv[2:]: continue
        print(build(post))
