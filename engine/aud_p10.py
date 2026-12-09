from lib4 import *
import p10
S_ = ss
ev = [('whoosh', p10.BIG + 0.1, 0), ('splash', p10.BIG + 0.55, 0), ('rain', p10.BIG + 0.5, 1.0), ('splash', p10.BIG + 1.0, 0), ('chime', p10.BIG + 1.1, 659.25)]
for d in p10.DRIPS:
    ev += [('splash', d + 0.4, 0), ('tick', d + 0.5, 700)]
ev += [('thud', p10.LOSS, 1.0), ('buzz', p10.LOSS + 0.1, 0), ('whoosh', 12.0, 0)]
ev += [('splash', p + 0.35, 0) for p in p10.POURS2] + [('tick', p + 0.5, 400 + 70 * i) for i, p in enumerate(p10.POURS2)]
ev += [('chime', p10.POURS2[-1] + 0.9, 783.99), ('chime', p10.POURS2[-1] + 1.2, 987.77), ('swell', 18.6, 0)]
make_audio2(p10.T, ev, lambda t: 0.15 + 0.6 * S_((t - 6.5) / 1) * (1 - S_((t - 11.5) / 0.6)), 18.2, 'a_p10.wav')
print('audio ok')
