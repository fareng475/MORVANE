"""Generates the placeholder ambience/footstep sounds (wind, city bed, player steps).
Usage: python3 tools/gen_audio.py   (needs numpy + ffmpeg)"""
import numpy as np, subprocess, os, wave
SR = 32000
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
rng = np.random.default_rng(7)

def circ_filter(n, lo, hi, slope=0.0):
    """Periodic (seamless) band-limited noise via FFT filtering over the whole loop."""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.zeros_like(f)
    band = (f >= lo) & (f <= hi)
    g[band] = 1.0 / np.maximum(f[band], 1.0) ** slope
    edge = 40.0
    g *= np.clip((f - lo) / edge, 0, 1) * np.clip((hi - f) / (edge * 4), 0, 1)
    x = np.fft.irfft(spec * g, n)
    return x / (np.max(np.abs(x)) + 1e-9)

def lfo(n, cycles, phase=0.0):
    t = np.arange(n) / n
    return np.sin(2 * np.pi * (cycles * t + phase))

def save_ogg(name, x, sub):
    x = np.clip(x, -1, 1)
    wav = os.path.join(OUT, sub, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32000).astype(np.int16).tobytes())
    ogg = os.path.join(OUT, sub, name + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "3", ogg], check=True)
    os.remove(wav)

# wind: 16 s seamless loop, slow gusts
n = SR * 16
low = circ_filter(n, 60, 700, 0.6)
hi = circ_filter(n, 700, 2600, 0.3)
gust = 0.55 + 0.30 * lfo(n, 2, 0.1) + 0.15 * lfo(n, 5, 0.6)
wind = (low * 0.8 + hi * 0.25 * (0.5 + 0.5 * lfo(n, 3, 0.3))) * gust
save_ogg("wind_loop", wind / np.max(np.abs(wind)) * 0.8, "ambient")

# city bed: 20 s seamless loop, deep distant rumble + faint hum + slow swells
n = SR * 20
rum = circ_filter(n, 25, 180, 0.8)
air = circ_filter(n, 180, 1200, 1.0) * (0.35 + 0.25 * lfo(n, 4, 0.2))
t = np.arange(n) / SR
hum = 0.12 * np.sin(2 * np.pi * 50 * t) + 0.06 * np.sin(2 * np.pi * 100 * t + 0.7)  # 50/100 Hz: whole cycles in 20 s
bed = rum * 0.7 * (0.7 + 0.3 * lfo(n, 3, 0.4)) + air * 0.35 + hum
save_ogg("city_ambience_loop", bed / np.max(np.abs(bed)) * 0.75, "ambient")

# player footsteps: 4 variations, dull concrete thud + grit
for i in range(4):
    d = int(SR * 0.28)
    tt = np.arange(d) / SR
    thud = np.sin(2 * np.pi * (70 + 12 * i) * tt) * np.exp(-tt * 30)
    grit = rng.standard_normal(d) * np.exp(-tt * 45)
    k = np.ones(6) / 6
    grit = np.convolve(grit, k, "same")
    x = thud * 0.9 + grit * (0.35 + 0.05 * i)
    x[: int(SR * 0.004)] *= np.linspace(0, 1, int(SR * 0.004))
    save_ogg(f"step_concrete_{i+1:02d}", x / np.max(np.abs(x)) * 0.8, "player")
print("ok")
