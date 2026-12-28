"""Checks on the test host's render. Test tooling only."""
import sys, numpy as np, struct
raw = open(sys.argv[1] if len(sys.argv) > 1 else 'build/render.wav', 'rb').read()
x = np.frombuffer(raw[44:], dtype='<f4').reshape(-1, 2).astype(np.float64)
L, R = x[:, 0], x[:, 1]; sr = 48000; fails = 0
def check(name, ok, detail):
    global fails; fails += (not ok); print(('PASS ' if ok else 'FAIL ') + name + ': ' + detail)
check('finite', np.isfinite(x).all(), 'all samples finite')
check('stereo match', np.array_equal(L, R), 'left equals right')
check('peak', np.abs(L).max() < 1.0, 'peak %.3f' % np.abs(L).max())
first = np.flatnonzero(np.abs(L) > 1e-7)[0]
check('onset follows the event time', 125 <= first <= 152, 'first non-silent sample %d (note-on at 100, plus 31.5 samples through the output decimator; the gate opens from closed, so the first samples are below 1e-7)' % first)
def spectrum(seg):
    w = np.hanning(len(seg)); S = np.abs(np.fft.rfft(seg * w)) * 2 / w.sum(); return S
a = L[int(0.3 * sr):int(0.3 * sr) + 32768]; S = spectrum(a); k = S.argmax()
f = (k + 0.5 * np.log(S[k + 1] / S[k - 1]) / np.log(S[k] ** 2 / (S[k - 1] * S[k + 1]))) * sr / len(a)
check('sine pitch', abs(f - 440) < 0.05, '%.3f Hz (want 440)' % f)
h = [S[int(round(n * 440 * len(a) / sr)) - 2:int(round(n * 440 * len(a) / sr)) + 3].max() for n in range(1, 8)]
thd = 20 * np.log10(np.sqrt(sum(v * v for v in h[1:])) / h[0])
check('sine purity at timbre 0', thd < -20, 'harmonics %.1f dB below the fundamental' % -thd)
check('held level', 0.05 < np.sqrt(np.mean(a * a)) < 0.5, 'RMS %.3f' % np.sqrt(np.mean(a * a)))
tail = L[int(1.9 * sr):int(2.0 * sr)]
check('release reaches silence', np.abs(tail).max() < 1e-4, 'peak %.2e, 0.9-1.0 s after note-off' % np.abs(tail).max())
b = L[int(2.3 * sr):int(2.3 * sr) + 32768]; S2 = spectrum(b)
hb = np.array([S2[int(round(n * 110 * len(b) / sr)) - 2:int(round(n * 110 * len(b) / sr)) + 3].max() for n in range(1, 41)])
check('fold adds harmonics', (hb[1:20] > hb.max() * 10 ** (-40 / 20)).sum() >= 8, '%d of harmonics 2-20 within 40 dB of the strongest' % (hb[1:20] > hb.max() * 10 ** (-40 / 20)).sum())
# Between the harmonics, in the audible band. A Hann window's own skirts stand 60 dB down a few
# bins from a strong harmonic, which is what this check used to report; a four-term
# Blackman-Harris window keeps them below 90 dB.
k = np.arange(len(b)); bh = 0.35875 - 0.48829 * np.cos(2 * np.pi * k / len(b)) + 0.14128 * np.cos(4 * np.pi * k / len(b)) - 0.01168 * np.cos(6 * np.pi * k / len(b))
S3 = np.abs(np.fft.rfft(b * bh)) * 2 / bh.sum()
mask = np.ones(len(S3), bool); mask[:12] = False; mask[int(20000 * len(b) / sr):] = False
for n in range(1, 218):
    c = int(round(n * 110 * len(b) / sr)); mask[max(0, c - 12):c + 13] = False
at = np.argmax(np.where(mask, S3, 0)); floor = 20 * np.log10(S3[at] / hb.max())
check('aliasing floor at full fold', floor < -80, 'strongest component between the harmonics, below 20 kHz: %.1f dB below the strongest harmonic, at %.0f Hz' % (-floor, at * sr / len(b)))
ra, rb = np.sqrt(np.mean(a * a)), np.sqrt(np.mean(b * b))
check('full fold against the sine', abs(20 * np.log10(rb / ra)) < 6.0, 'full fold is %+.1f dB against the sine (both through the gate filter)' % (20 * np.log10(rb / ra)))
print('RESULT', 'ok' if not fails else '%d failed' % fails); sys.exit(1 if fails else 0)
