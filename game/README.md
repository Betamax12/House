# House: browser rebuild

Rebuilds *House* (original game by Chris Rats & Isaac Nite) as one HTML file from a Stencyl export.

    pip install pillow
    python3 build.py data.zip graphics.zip      # writes dist/house.html

- `build.py` decodes the `.mbs` tables: rooms, actor positions, animations, collision boxes, door links, locks, lights.
- `game.js` is the game. Behaviour, dialogue and sound are newly written, because the export holds no scripts or audio.
- The art is not in this repo and `dist/` is ignored. Do not commit either: this repo is public.

Controls: arrows move, Shift run, A interact, S use item, Q/E switch item, Space menu, M mute. Gamepad and touch also work.

Tuning lives in `story()` (event times), the `monster({...})` calls (speed, health, reach) and `MIN` (real seconds per game minute).
