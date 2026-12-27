"""Building blocks for small game sounds, 44.1 kHz mono. Import them and write your clips; run with a folder to measure its clips."""
import array, math, random, struct, sys, wave
from pathlib import Path

RATE = 44100
PENTATONIC = [0, 2, 4, 7, 9]

def hz(step, base=523.25):
    """Note number `step` of the pentatonic scale over `base` (C5)."""
    return base * 2 ** (step // 5 + PENTATONIC[step % 5] / 12)

def sine(f, t): return math.sin(2 * math.pi * f * t)

def hit(t, attack, decay):
    """Envelope: up in `attack` s, then falling away."""
    return 0 if t < 0 else t / attack if t < attack else math.exp(-(t - attack) / decay)

def bell(t, f, decay):
    return 0 if t < 0 else (sine(f, t) + .35 * sine(2.01 * f, t) * math.exp(-t / decay) + .18 * sine(3.98 * f, t) * math.exp(-3 * t / decay)) * hit(t, .003, decay)

def glide(t, start, end, k):
    """A tone that moves from `start` to `end` Hz in about `k` s."""
    return math.sin(2 * math.pi * (end * t + (start - end) * k * (1 - math.exp(-t / k))))

class Noise:
    """Low-passed noise, the same for the same seed."""
    def __init__(self, seed): self.random, self.value = random.Random(seed), 0
    def __call__(self, cutoff):
        self.value += (self.random.uniform(-1, 1) - self.value) * min(1, 2 * math.pi * cutoff / RATE)
        return self.value

def write(path, length, peak, f):
    """Saves f(t) for `length` s, its loudest sample at `peak` (0..1), with a 12 ms fade at the end."""
    n = int(length * RATE)
    samples = [f(i / RATE) for i in range(n)]
    top, fade = max(map(abs, samples)) or 1, int(.012 * RATE)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(32767 * peak * x / top * min(1, (n - i) / fade))) for i, x in enumerate(samples)))

def measure(path):
    with wave.open(str(path)) as w:
        assert w.getsampwidth() == 2, f'{path}: only 16 bit'
        rate, channels = w.getframerate(), w.getnchannels()
        data = array.array('h', w.readframes(w.getnframes()))[::channels]
    x = [v / 32768 for v in data] or [0]
    peak, db = max(map(abs, x)), lambda v: 20 * math.log10(max(v, 1e-6))
    start = next((i for i, v in enumerate(x) if abs(v) > peak * .1), 0)
    return dict(name=Path(path).stem, seconds=round(len(x) / rate, 2), peak_db=round(db(peak), 1), rms_db=round(db(math.sqrt(sum(v * v for v in x) / len(x))), 1),
                start_ms=round(1000 * start / rate, 1), dc=round(sum(x) / len(x), 4), end=round(abs(x[-1]), 4))

if __name__ == '__main__':
    for clip in sorted(Path(sys.argv[1]).glob('**/*.wav')):
        print(*(f'{k} {v}' for k, v in measure(clip).items()), sep='  ')
