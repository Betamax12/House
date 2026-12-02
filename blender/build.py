# Joins blender/parts/*.py (in name order) into one scene.py that Blender runs.
#   python build.py [out=scene.py] [--sets path/to/project_sets.py]
# --sets replaces parts/d_sets_example.py with a project's own sets file (same interface: SETS, SET_X, SET_LOOK, animate_sets).
import glob, os, sys
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
sets = None
if '--sets' in args:
    i = args.index('--sets'); sets = os.path.abspath(args[i + 1]); del args[i:i + 2]
out = args[0] if args else os.path.join(here, 'scene.py')
parts = sorted(glob.glob(os.path.join(here, 'parts', '*.py')))
if sets: parts = [sets if os.path.basename(p) == 'd_sets_example.py' else p for p in parts]
open(out, 'w', encoding='utf-8').write('\n'.join(open(p, encoding='utf-8').read() for p in parts))
print('built', out, 'from', len(parts), 'parts' + (f' (sets: {sets})' if sets else ''))
