from lib4 import *
import p7, p8, p9
S_ = ss
# p7 cosecha
ev = []
for p in p7.PICKS:
    ev += [('whoosh', p - 0.25, 0), ('pop', p, 0), ('tick', p + 0.2, 900)]
ev += [('thud', p7.LOSS, 1.0), ('buzz', p7.LOSS + 0.1, 0), ('whoosh', 12.0, 0)]
ev += [('tick', p7.GROW0 + 0.5 * i, 400 + 60 * i) for i in range(6)]
ev += [('pop', p7.PICK2, 0), ('chime', p7.PICK2 + 0.2, 783.99), ('chime', p7.PICK2 + 0.5, 987.77), ('swell', 18.6, 0)]
make_audio2(p7.T, ev, lambda t: 0.15 + 0.6 * S_((t - 4) / 1) * (1 - S_((t - 11.5) / 0.6)), 18.2, 'a_p7.wav')
# p8 carril
ev = [('tick', 0.4 + 0.32 * i, 180) for i in range(int((p8.TRIP - 0.4) / 0.32))]
ev += [('chime', p8.SOC + 0.1, 659.25), ('whoosh', p8.UP, 0), ('thud', p8.TRIP + 0.5, 1.2), ('buzz', p8.TRIP + 0.7, 0), ('whoosh', 12.0, 0)]
ev += [('tick', 12.3 + 0.32 * i, 180) for i in range(18)]
ev += [('whoosh', j - 0.3, 0) for j in p8.JUMPS] + [('chime', j + 0.3, [523.25, 659.25, 783.99][i]) for i, j in enumerate(p8.JUMPS)] + [('swell', 18.6, 0)]
make_audio2(p8.T, ev, lambda t: 0.15 + 0.7 * S_((t - p8.UP) / 0.6) * (1 - S_((t - 11.5) / 0.6)), 18.2, 'a_p8.wav')
# p9 olas
ev = []
for a0 in p9.ATT:
    ev += [('whoosh', a0, 0), ('splash', a0 + 1.0, 0), ('thud', a0 + 1.05, 0.5)]
ev += [('buzz', 10.2, 0), ('whoosh', 12.0, 0), ('rumble', p9.WAVE - 0.2, 2.2), ('splash', p9.STAND, 0), ('whoosh', p9.STAND, 0)]
ev += [('chime', p9.WIN, 783.99), ('chime', p9.WIN + 0.3, 987.77), ('swell', 18.6, 0)]
make_audio2(p9.T, ev, lambda t: 0.15 + 0.15 * (t > p9.ATT[1]) + 0.3 * (t > p9.ATT[2]) - 0.6 * S_((t - 11.8) / 0.5), 18.2, 'a_p9.wav')
print('audio ok')
