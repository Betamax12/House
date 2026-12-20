def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
