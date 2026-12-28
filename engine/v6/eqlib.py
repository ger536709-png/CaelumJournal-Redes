import numpy as np
from lib6 import Series
def equity(seq, start=0.0, seed=1, wick=.18, tf=5):
    """serie de resultados en R: una vela por trade"""
    S = Series(start, [(len(seq), start, .1)], seed=seed, sig=.01, tf=tf)
    r = np.random.default_rng(seed); m = [start]; c = []; p = start
    for x in seq:
        q = p + x; hi = max(p, q) + wick * r.random(); lo = min(p, q) - wick * r.random()
        pts = [p, (lo if x > 0 else hi), (p + q) / 2, (hi if x > 0 else lo), q] if True else None
        seg = np.interp(np.linspace(0, 4, tf + 1), np.arange(5), pts)
        m += list(seg[1:]); c.append([p, max(seg.max(), hi), min(seg.min(), lo), q]); p = q
    S.m = np.array(m); S.c = np.array(c); S.N = len(seq)
    S.vol = np.array([abs(x) * (.8 + .4 * r.random()) for x in seq]); S.dec = 1
    S.time = lambda i: f"#{i + 1}"
    return S
