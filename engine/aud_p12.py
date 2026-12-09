from lib4 import *
import p12
S_ = ss
ev = []
for i, p in enumerate(p12.PULLS):
    ev += [('hit', p + 0.15, 0.6)] + [('tick', p + 0.25 + 0.06 * k, 900) for k in range(7)]
    ev += [('chime', p + p12.REV, 783.99)] if p12.RES[i] > 0 else [('thud', p + p12.REV, 0.8)]
ev += [('buzz', p12.LOSS + 0.1, 0), ('whoosh', 12.0, 0)]
for p in p12.PULLS2:
    ev += [('hit', p + 0.15, 0.6)] + [('tick', p + 0.25 + 0.06 * k, 900) for k in range(7)] + [('chime', p + p12.REV, 783.99)]
ev += [('tick', p12.CLOSE, 1200), ('chime', p12.CLOSE + 0.2, 987.77), ('swell', 18.6, 0)]
make_audio2(p12.T, ev, lambda t: 0.15 + 0.65 * S_((t - 7.2) / 1) * (1 - S_((t - 11.5) / 0.6)), 18.2, 'a_p12.wav')
print('audio ok')
