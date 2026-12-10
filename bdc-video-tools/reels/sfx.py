"""Synthesize short SFX (whoosh, pop, hit, riser, tick, ding, swoosh-up, bass drop) as 48k mono WAVs."""
import numpy as np, wave, os
SR = 48000
import bdcenv
OUT = str(bdcenv.WORK / "sfx")
os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def save(name, x, peak=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def onepole_lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def bandsweep(n, f0, f1, q=3.0):
    noise = rng.standard_normal(n)
    fc = np.geomspace(f0, f1, n)
    hi = onepole_lp(noise, np.minimum(fc * (1 + 1 / q), SR * 0.45))
    lo = onepole_lp(noise, fc * (1 - 1 / (q + 1)))
    return hi - lo


n = int(0.45 * SR); t = np.linspace(0, 1, n)
env = np.sin(np.pi * t ** 0.7) ** 2
save("whoosh", bandsweep(n, 300, 5000) * env, 0.7)
save("whoosh2", (bandsweep(n, 4500, 250) * env)[::-1], 0.7)

n = int(0.12 * SR); t = np.arange(n) / SR
f = 900 * np.exp(-t * 25) + 350
save("pop", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45), 0.6)

n = int(0.6 * SR); t = np.arange(n) / SR
f = 120 * np.exp(-t * 9) + 42
boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
click = rng.standard_normal(n) * np.exp(-t * 400) * 0.5
save("hit", np.tanh(2.2 * (boom + click)), 0.85)

n = int(1.2 * SR); t = np.arange(n) / SR; u = t / t[-1]
tone = np.sin(2 * np.pi * np.cumsum(200 * 2 ** (3 * u)) / SR) * 0.3
rs = bandsweep(n, 400, 8000) * 0.8
save("riser", (tone + rs) * u ** 2.2 * (1 - np.clip((u - 0.97) / 0.03, 0, 1)), 0.6)

n = int(0.05 * SR); t = np.arange(n) / SR
save("tick", np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160), 0.5)

n = int(1.0 * SR); t = np.arange(n) / SR
bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
           [(1318, 1, 4), (2637, .4, 6), (3951, .2, 9), (1975, .25, 5)])
save("ding", bell, 0.5)

# record scratch-ish "error" buzz (for wrong / myth)
n = int(0.35 * SR); t = np.arange(n) / SR
buzz = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.5
save("buzz", onepole_lp(buzz, 2500) * np.exp(-t * 6) * (t < 0.33), 0.55)

# counter tick-roll (fast ticks for numbers counting)
n = int(0.9 * SR); x = np.zeros(n)
for k in range(18):
    i = int((k / 18) ** 1.4 * 0.85 * SR)
    m = min(int(0.03 * SR), n - i); tt = np.arange(m) / SR
    x[i:i + m] += np.sin(2 * np.pi * (1800 + 40 * k) * tt) * np.exp(-tt * 220)
save("count", x, 0.45)

# camera shutter / snap for punch-in
n = int(0.09 * SR); t = np.arange(n) / SR
save("snap", rng.standard_normal(n) * np.exp(-t * 70) * (1 + 0.5 * np.sin(2 * np.pi * 900 * t)), 0.5)
print(sorted(os.listdir(OUT)))
