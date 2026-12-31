"""Level-locked mix:  python3 mix.py voice.wav music.wav sfx.wav [out_dir]
- music: gated RMS = 50 % of the voice's gated RMS (-6.0 dB)
- sfx:   gated RMS = 50 % of the voice's (or less), peaks capped at 0.7 x the voice peak
- no ducking / compression; then ONE linear gain to -14 LUFS and a -1 dBFS peak limiter.
Writes mix_raw.wav (pre-master) and mix.wav (mastered, stereo 48 kHz) and prints the measured levels."""
import sys, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
SR = 48000
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def gated_rms(x, win=0.4, gate_db=-40):
    n = int(win * SR); k = len(x) // n
    if k == 0: return float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    r = np.sqrt(np.mean(x[: k * n].reshape(k, n) ** 2, axis=1)) + 1e-12
    keep = 20 * np.log10(r) > 20 * np.log10(r.max()) + gate_db
    return float(np.sqrt(np.mean(r[keep] ** 2)))
db = lambda a, b: 20 * np.log10(a / b)
v, m, s = (load(p) for p in sys.argv[1:4]); out = sys.argv[4] if len(sys.argv) > 4 else "."
N = max(len(v), len(m), len(s)); v, m, s = (np.pad(x, (0, N - len(x))) for x in (v, m, s))
vr, vp = gated_rms(v), np.abs(v).max()
m *= 0.5 * vr / gated_rms(m)
gs = 0.5 * vr / gated_rms(s); gs = min(gs, 0.7 * vp / np.abs(s).max()); s *= gs
print(f"voice  gated RMS {20*np.log10(vr):6.1f} dBFS, peak {20*np.log10(vp):5.1f} dBFS")
print(f"music  {db(gated_rms(m), vr):+5.1f} dB vs voice (target -6.0)")
print(f"sfx    {db(gated_rms(s), vr):+5.1f} dB vs voice (target <= -6.0), peak {db(np.abs(s).max(), vp):+5.1f} dB vs voice peak (cap {20*np.log10(0.7):+.1f})")
mix = v + m + s
sf.write(f"{out}/mix_raw.wav", mix, SR, subtype="FLOAT")
lufs = pyln.Meter(SR).integrated_loudness(mix.astype(np.float64)); gain = -14.0 - lufs
for _ in range(3):          # the limiter shaves a little loudness: re-measure and correct the single gain
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/mix_raw.wav", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.891:attack=2:release=50:level=disabled",
                    "-ac", "2", "-ar", str(SR), f"{out}/mix.wav"], check=True)
    fin = load(f"{out}/mix.wav"); got = pyln.Meter(SR).integrated_loudness(fin.astype(np.float64))
    if abs(got + 14.0) < 0.2: break
    gain += -14.0 - got
print(f"master {lufs:.1f} LUFS -> gain {gain:+.1f} dB -> {pyln.Meter(SR).integrated_loudness(fin.astype(np.float64)):.1f} LUFS, peak {20*np.log10(np.abs(fin).max()):.1f} dBFS")
