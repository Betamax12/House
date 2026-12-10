"""Lift the [hushed] opening: +4 dB on the first 8 s of the voice, easing back to 0 dB by 9 s.
v1 opened 4 dB quieter than the rest and lost 60% of viewers by 0:03 (docs/05).
Usage (from projects/sleeptwice): python3 audio/voice_hook.py && python3 audio/mix.py work/voice_hook.wav audio/music.wav audio/sfx.wav audio"""
import numpy as np, soundfile as sf
x, sr = sf.read('work/voice_tight.wav'); t = np.arange(len(x)) / sr
g = 10 ** (4 * np.clip(9 - t, 0, 1) / 20)          # 4 dB until 8 s, linear in dB to 0 at 9 s
y = (x.T * g).T; assert np.abs(y).max() < 1.0, 'boost would clip'
sf.write('work/voice_hook.wav', y, sr); print('voice_hook.wav peak', round(float(np.abs(y).max()), 3))
