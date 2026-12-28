"""Makes sounds/rain.wav (a loop), sounds/bell.wav and sounds/sluice.wav (a loop): plain Python, 48 kHz, mono, 16 bits."""
import math, os, random, struct, wave
RATE = 48000
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sounds')
def save(name, s, peak):
    top = max(abs(x) for x in s); k = peak / top
    with wave.open(os.path.join(here, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b''.join(struct.pack('<h', int(x * k * 32767)) for x in s))
    print(name, len(s) / RATE, 's', 'rms', round(math.sqrt(sum((x * k) ** 2 for x in s) / len(s)), 3))
def noise(n, seed, low, high):
    """White noise between two corners, in hertz, by two one-pole filters."""
    r = random.Random(seed); a, b = 1 - math.exp(-2 * math.pi * high / RATE), 1 - math.exp(-2 * math.pi * low / RATE); x = y = 0.0; out = []
    for _ in range(n): x += a * (r.uniform(-1, 1) - x); y += b * (x - y); out.append(x - y)
    return out
def loop(s, n, over):
    """The tail is faded into the head, by equal power, so the end runs on into the beginning."""
    return [s[i] * math.sin(math.pi / 2 * i / over) + s[n + i] * math.cos(math.pi / 2 * i / over) if i < over else s[i] for i in range(n)]

def rain():
    n, over = 7 * RATE, RATE // 2; r = random.Random(4)
    hiss, body = noise(n + over, 1, 1400, 7500), noise(n + over, 2, 180, 900)
    s = [0.55 * h + 0.5 * b for h, b in zip(hiss, body)]
    # Single drops near by: short, each with a pitch of its own, some on tin.
    for _ in range(900):
        at, f, long, g = r.randrange(n), r.uniform(900, 5200), r.uniform(.002, .012), r.uniform(.02, .22) ** 1.4
        for i in range(int(long * 5 * RATE)):
            if at + i < n + over: s[at + i] += g * math.exp(-i / (long * RATE)) * math.sin(2 * math.pi * f * i / RATE)
    save('rain.wav', loop(s, n, over), 0.5)
def bell():
    n = int(3.6 * RATE); s = [0.0] * n; f0 = 392.0
    # The partials of a small cast bell: hum, prime, tierce, quint, nominal and above.
    for k, g, d in ((.5, .30, 2.6), (1.0, .55, 1.7), (1.003, .3, 1.6), (1.19, .42, 1.3), (1.5, .18, 1.0), (2.0, .5, .9), (2.51, .16, .5), (2.66, .14, .45), (3.01, .16, .35), (4.17, .1, .2), (5.4, .07, .12)):
        w = 2 * math.pi * f0 * k / RATE
        for i in range(n): s[i] += g * math.exp(-i / (d * .55 * RATE)) * math.sin(w * i)
    for i in range(n): s[i] *= min(1.0, i / (0.002 * RATE)) * min(1.0, (n - i) / (0.3 * RATE))
    save('bell.wav', s, 0.7)
def sluice():
    n, over = 4 * RATE, RATE // 2
    a, b = noise(n + over, 7, 90, 700), noise(n + over, 8, 700, 3200)
    s = [x * (1 + .35 * math.sin(2 * math.pi * 2.75 * i / RATE)) + .45 * y * (1 + .3 * math.sin(2 * math.pi * 4.25 * i / RATE + 1)) for i, (x, y) in enumerate(zip(a, b))]
    save('sluice.wav', loop(s, n, over), 0.5)
rain(); bell(); sluice()
