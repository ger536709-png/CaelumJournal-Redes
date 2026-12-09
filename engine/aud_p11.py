from lib4 import *
import p11
S_ = ss
ev = [('rumble', 0.3, 3.0), ('rumble', 4.0, 4.0), ('rumble', 8.0, 4.0)]
for h in p11.HITS:
    ev += [('hit', h, 1.0), ('thud', h + 0.05, 0.8)]
ev += [('buzz', p11.LOSS + 0.2, 0), ('whoosh', 12.0, 0), ('rumble', 12.4, 4.0), ('rumble', 16.0, 3.0)]
ev += [('whoosh', p11.SIGN - 0.2, 0), ('chime', p11.SIGN + 0.1, 783.99), ('chime', p11.SIGN + 0.4, 987.77), ('swell', 18.6, 0)]
make_audio2(p11.T, ev, lambda t: 0.2 + 0.6 * S_((t - 5.5) / 1) * (1 - S_((t - 11.5) / 0.6)), 18.2, 'a_p11.wav')
print('audio ok')
