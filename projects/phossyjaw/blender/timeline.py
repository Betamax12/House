"""Shot timing for Phossy Jaw (pure python). Grid: 1.77 s = 53.1 frames per shot; captions = 2 shots per line."""
G = 53.1
def g(i): return int(round(i * G))
# (id, grid start, grid end) ; montage subdivides grid 20-22
_S = [('s01a', 0, 1), ('s01b', 1, 2), ('s02a', 2, 3), ('s02b', 3, 4), ('s03a', 4, 5), ('s03b', 5, 6), ('s04a', 6, 7), ('s04b', 7, 8),
      ('s05a', 8, 9), ('s05b', 9, 10), ('s06a', 10, 11), ('s06b', 11, 12), ('s07a', 12, 13), ('s07b', 13, 14), ('s08a', 14, 15), ('s08b', 15, 16),
      ('s09a', 16, 17), ('s09b', 17, 18), ('s10a', 18, 19), ('s10b', 19, 20)]
SHOTS = [(sid, g(a), g(b) - g(a), 6) for sid, a, b in _S]
m0, m1 = g(20), g(22); n = 8
for i in range(n):
    a = m0 + round(i * (m1 - m0) / n); b = m0 + round((i + 1) * (m1 - m0) / n); SHOTS.append((f'm{i + 1}', a, b - a, 4))
for sid, a, b in [('s12a', 22, 23), ('s12b', 23, 24), ('s13a', 24, 25), ('s13b', 25, 26), ('s14a', 26, 27), ('s14b', 27, 28), ('s15a', 28, 29), ('s15b', 29, 30),
                  ('s16a', 30, 31), ('s16b', 31, 32), ('s17a', 32, 33), ('s17b', 33, 34)]:
    SHOTS.append((sid, g(a), g(b) - g(a), 6))
e = g(34); SHOTS.append(('s18a', e, 72, 6)); SHOTS.append(('s18b', e + 72, 1980 - e - 72, 0))
TOTAL = 1980
LINES = [  # (start s, end s, text, keyword, colour)
    (0.0, 3.54, 'Her smile glowed in the dark.', 'glowed', 'green'),
    (3.54, 7.08, '1888. Ada, fourteen, made matches in London.', 'Ada', 'gold'),
    (7.08, 10.62, 'Her little brother Tom loved her stories.', 'Tom', 'gold'),
    (10.62, 14.16, 'Every day, she breathed white phosphorus.', 'white phosphorus', 'red'),
    (14.16, 17.7, 'The fumes seeped through a bad tooth.', 'fumes', 'red'),
    (17.7, 21.24, 'Phosphorus kills the jawbone from inside.', 'kills', 'red'),
    (21.24, 24.78, 'First a toothache. Then her face swelled.', 'toothache', 'red'),
    (24.78, 28.32, 'One night, Tom saw her jaw glowing.', 'glowing', 'green'),
    (28.32, 31.86, 'He thought his sister was magic.', 'magic', 'gold'),
    (31.86, 35.4, 'The foreman said: work, or starve.', 'starve', 'red'),
    (35.4, 38.94, 'Her jawbone was dying, piece by piece.', 'dying', 'red'),
    (38.94, 42.48, 'The smell made people step away.', 'step away', 'red'),
    (42.48, 46.02, 'The only cure was cutting out her jaw.', 'cutting out', 'red'),
    (46.02, 49.56, 'In 1888, the matchgirls walked out.', 'walked out', 'gold'),
    (49.56, 53.1, 'It took over twenty years to ban the poison.', 'over twenty years', 'gold'),
    (53.1, 56.64, 'Today, matches use safe red phosphorus.', 'Today', 'teal'),
    (56.64, 60.18, 'Toxic fumes at work are never normal.', 'never', 'red'),
    (60.18, 65.0, 'The glow was never magic.', 'never magic', 'green'),
]
if __name__ == '__main__':
    for s in SHOTS: print(s)
    print(sum(s[2] for s in SHOTS), TOTAL)
