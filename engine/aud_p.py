from lib4 import *
import p1, p2, p3, p4, p5, p6
S_ = ss
# p1 FOMO
ev = [('rumble', 3.0, 2.0), ('chime', 4.9, 659.25), ('buzz', 6.2, 0), ('tick', 6.25, 1200), ('rumble', 6.7, 3.0), ('whoosh', 7.5, 0)]
ev += [('tick', 6.8 + i / 5.2, 160) for i in range(10)] + [('thud', 8.95, 1.2), ('rumble', 14.4, 2.0), ('chime', 16.4, 783.99), ('chime', 17.1, 987.77), ('rumble', 18.6, 2.5), ('swell', 19.8, 0)]
make_audio2(p1.T, ev, lambda t: 0.15 + 0.7 * S_((t - 6.2) / 0.5) * (1 - S_((t - 11.5) / 1.0)), 19.5, 'a_p1.wav')
# p2 size
ev = [('whoosh', p - 0.05, 0) for p in p2.PUMPS] + [('tick', p + 0.3, 300 + 70 * i) for i, p in enumerate(p2.PUMPS)]
ev += [('pop', p2.POP, 0), ('thud', p2.POP + 0.05, 1.0), ('buzz', p2.POP + 0.2, 0)]
ev += [('whoosh', p - 0.05, 0) for p in p2.PUMPS2] + [('chime', 16.7, 783.99), ('swell', 19.6, 0)]
make_audio2(p2.T, ev, lambda t: 0.1 + 0.8 * S_((t - 7.0) / 3.5) * (1 - S_((t - 11.2) / 0.4)), 19.0, 'a_p2.wav')
# p3 streak
ev = [('tick', 3.6 + 0.333 * i, 700) for i in range(int((11.2 - 3.6) / 0.333))] + [('chime', w, [523.25, 587.33, 659.25, 783.99, 880.0][i]) for i, w in enumerate(p3.WINS)]
ev += [('whoosh', p3.ADD, 0), ('thud', p3.DROP + 0.35, 1.0), ('thud', p3.DROP + 0.5, 0.7), ('thud', p3.DROP + 0.6, 0.6), ('buzz', p3.DROP + 0.5, 0)]
ev += [('tick', 14.4 + 0.333 * i, 700) for i in range(int((19.6 - 14.4) / 0.333))] + [('chime', w - p3.WINS[0] + p3.R2 + 0.6, 659.25) for w in p3.WINS[:4]] + [('swell', 19.8, 0)]
make_audio2(p3.T, ev, lambda t: 0.15 + 0.7 * S_((t - p3.ADD) / 0.8) * (1 - S_((t - 12.0) / 0.6)), 19.5, 'a_p3.wav')
# p4 fishing
ev = []
for c in p4.CASTS:
    ev += [('whoosh', c + 0.15, 0), ('splash', c + 0.7, 0)]
ev += [('buzz', 9.6, 0), ('whoosh', p4.C2 + 0.15, 0), ('splash', p4.C2 + 0.7, 0), ('tick', p4.BITE - 0.25, 1200), ('splash', p4.BITE, 0), ('chime', p4.BITE + 0.6, 783.99), ('chime', p4.BITE + 0.9, 987.77), ('swell', 19.8, 0)]
make_audio2(p4.T, ev, lambda t: 0.15 + 0.6 * S_((t - 7) / 1) * (1 - S_((t - 11.8) / 0.5)), 19.5, 'a_p4.wav')
# p5 journal
ev = []
for d0 in p5.DAYS:
    ev += [('tick', d0 + i * 0.31, 150) for i in range(6)] + [('whoosh', d0 + p5.WALK, 0), ('thud', d0 + p5.WALK + 0.3, 1.0)]
ev += [('buzz', p5.DAYS[2] + p5.WALK + 0.4, 0), ('scribble', 13.1, 2.6), ('chime', 15.4, 523.25)]
ev += [('tick', p5.D4 + i * 0.31, 150) for i in range(5)] + [('tick', p5.D4 + 1.6, 1200), ('whoosh', p5.D4 + 2.1, 0), ('thud', p5.D4 + 2.9, 0.4), ('chime', p5.D4 + 3.0, 783.99), ('chime', p5.D4 + 3.3, 987.77), ('swell', 20.4, 0)]
make_audio2(p5.T, ev, lambda t: 0.15 + 0.15 * (t > p5.DAYS[1]) + 0.3 * (t > p5.DAYS[2]) - 0.6 * S_((t - 12.6) / 0.5), 19.5, 'a_p5.wav')
# p6 dominoes
ev = [('thud', p6.FALL1 + 0.55, 0.8), ('rain', p6.FALL1 + 0.8, 2.2), ('hit', p6.PUSH, 0.6)] + [('thud', c + 0.45, 0.9 + 0.15 * i) for i, c in enumerate(p6.CH)]
ev += [('buzz', p6.CH[3] + 0.5, 0), ('whoosh', 12.0, 0), ('thud', p6.FALL2 + 0.55, 0.8), ('chime', 15.0, 659.25), ('chime', 15.3, 783.99), ('swell', 18.4, 0)]
make_audio2(p6.T, ev, lambda t: 0.15 + 0.7 * S_((t - 4.6) / 1.0) * (1 - S_((t - 11.5) / 0.6)), 18.0, 'a_p6.wav')
print('audio ok')
