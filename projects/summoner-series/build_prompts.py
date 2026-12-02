#!/usr/bin/env python3
"""Build ready-to-paste Gemini (Veo) prompts, subtitles and edit notes for THE ZERO-RANK SUMMONER.

Style (from the reference video): photoreal live-action fantasy, 3 fast shots per 10 s clip, lots of
extreme close-ups, low angle on the bully / high angle on the victim, location + name cards and
burned-in subtitles added in the editor, the hero's inner voice over tinted flashbacks. No narrator.

Usage: python3 build_prompts.py [--aspect 16:9]   (default 9:16)
Output per episode: Claude/EPxx.md (prompts + edit notes) and Claude/srt/EPxx.srt (subtitles)

Source format (episodes_src/*.txt):
  ## EP01 | Title
  HOOK: one-line hook          CLIFF: the cliffhanger
  @ Location name — area       (location card, shown on the next clip)
  01 | shot / shot / shot | SPEAKER: "line" // ARIN-V: "inner voice line" // SFX: sounds
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).parent
ASPECT = sys.argv[sys.argv.index("--aspect") + 1] if "--aspect" in sys.argv else "9:16"

# token: (name, photoreal description, name-card role or None)
CAST = {
 "ARIN": ("Arin Vale", "a pale 21-year-old young man with messy dark curly hair with one white streak, amber eyes, a thin tired face, a worn black hooded jacket over a faded grey academy coat, fingerless gloves, a dirty bandage on his left hand", "Rank Zero — from the Ashmarket slums"),
 "NIL": ("Nil", "a small cat-sized black fox made of living ink and smoke, glowing white eyes, a tiny cracked silver crown mark on its forehead, photoreal CGI", "His summon — 'useless'"),
 "NILTRUE": ("Nihilus", "a colossal wolf of black smoke and starlight, glowing white eyes, a cracked silver crown floating above its head, broken silver chains on its legs, photoreal CGI", "Wolf of the Empty Sky"),
 "LYRA": ("Lyra Thorn", "a 21-year-old woman with a long crimson braid, sharp green eyes, freckles, a fitted crimson-and-black academy coat with gold trim", "Top-ranked fire summoner"),
 "SOLENNE": ("Solenne", "a huge phoenix of real golden-red fire, photoreal CGI", None),
 "DORIAN": ("Dorian Hale", "a tall 22-year-old man with styled wavy platinum-blond hair, ice-blue eyes, a sharp handsome face, a long black-and-ivory high-collar academy coat with gold buckles and a gold griffin pin", "Heir of House Hale — rich young master"),
 "VEX": ("Vex", "a large griffin with silver-white feathers crackling with blue electricity, photoreal CGI", "Rank-S lightning griffin"),
 "CORVIN": ("Headmaster Corvin", "a 70-year-old man with a long silver beard, a gold monocle and deep-blue robes embroidered with stars", "Headmaster of Highspire"),
 "GARRAN": ("Instructor Garran", "a huge bald 50-year-old man with a scarred face, a black eyepatch and heavy iron gauntlets", "Combat instructor"),
 "MALCOR": ("Malcor", "a tall figure in flowing black robes and a white porcelain mask with glowing gold cracks", "Leader of the Hollow Order"),
 "CASSIAN": ("Cassian Vale", "a gaunt 28-year-old man with long black hair streaked white, amber eyes, a glowing silver sigil scar across his left cheek, black robes", "Arin's lost older brother"),
 "MIRA": ("Mira Vale", "a 19-year-old woman with short black hair, amber eyes, a patched white healer's coat with a green sash", "Arin's sister — apprentice healer"),
 "ELLEN": ("Ellen Vale", "a gentle 45-year-old woman with tired eyes, greying dark hair in a loose bun, a worn knitted shawl", "Arin's mother"),
 "PIP": ("Pip", "a chubby cheerful 20-year-old man with round glasses, a messy green scarf and a tiny glowing green turtle on his shoulder", "Worst healer in the academy"),
 "HALE": ("Lord Hale", "a stern 55-year-old nobleman with slicked-back platinum hair, gold armor and a golden mask hanging from his belt", "Head of House Hale"),
 "SHELL": ("Old Shell", "an ancient turtle as big as a hill, moss and ruins on its shell, glowing green runes, photoreal CGI", None),
 "IGNAR": ("Ignar", "a colossal beast of glowing magma with wings of black smoke and burning horns, photoreal CGI", "Calamity of Flame"),
 "FERRUM": ("Ferrum", "a towering giant of rusted iron plates with glowing molten-orange seams, photoreal CGI", "Calamity of Iron"),
 "THALASS": ("Thalass", "a gigantic sea serpent with dark teal scales and glowing blue fins, photoreal CGI", "Calamity of the Sea"),
 "ZEPHRA": ("Zephra", "a vast eagle made of living thunderclouds with lightning for eyes, photoreal CGI", "Calamity of Storms"),
 "MORROW": ("Morrow", "a giant moth with wings of golden clockwork gears, photoreal CGI", "Calamity of Time"),
 "SERAPHS": ("the Seraphs", "faceless knights of white marble with golden chain halos, photoreal CGI", "The Hollow's marble knights"),
}
EXTRAS = {"CROWD": "The crowd", "TURTLE": "Old Shell (slow ancient voice)", "VOICE": "A deep inhuman voice from everywhere",
          "FIRST": "The faceless First Summoner", "COMMANDER": "The Seraph Commander (deep inhuman voice)"}
STYLE = (f"Photorealistic cinematic live-action fantasy film, shot on ARRI Alexa, anamorphic lens, shallow depth of field, "
         f"natural skin texture, dramatic moody lighting, film grain, {ASPECT} vertical frame, 10 seconds, fast cuts between the timed shots. "
         "No narrator, no voice-over except the marked inner voice. No on-screen text, no subtitles, no watermark. "
         "Fantasy action; minimal blood, no gore, no open wounds.")
TIMES = {1: [(0, 10)], 2: [(0, 5), (5, 10)], 3: [(0, 3), (3, 7), (7, 10)], 4: [(0, 2), (2, 5), (5, 8), (8, 10)]}


def who_is(k):
    if k in CAST: return CAST[k][0]
    return EXTRAS.get(k, ("An " if k[0] in "AEIOU" else "A ") + k.lower())


def expand(text, seen):
    def sub(m):
        k = m.group(1)
        if k not in CAST: raise SystemExit(f"unknown token {{{k}}} in: {text}")
        name, desc, _ = CAST[k]
        if k in seen: return name
        seen.add(k); return f"{name} ({desc})"
    return re.sub(r"\{([A-Z]+)\}", sub, text)


def audio(seg):
    who, _, line = seg.partition(":")
    who, line = who.strip(), line.strip().strip('"')
    if who == "SFX": return f"Sound: {line}.", None
    if who.endswith("-V"):
        n = who_is(who[:-2])
        return f'{n}\'s inner voice, quiet and emotional, heard over the shot (his lips do not move): "{line}"', (n, line)
    return f'{who_is(who)} says: "{line}"', (who_is(who), line)


def ts(s):
    return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)):03d}"


def main():
    eps, cur, loc = [], None, None
    for f in sorted((ROOT / "episodes_src").glob("*.txt")):
        for raw in f.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#!"): continue
            if line.startswith("## EP"):
                num, title = [s.strip() for s in line[3:].split("|", 1)]
                cur = {"num": num, "title": title, "clips": [], "hook": "", "cliff": ""}; eps.append(cur)
            elif line.startswith("HOOK:"): cur["hook"] = line[5:].strip()
            elif line.startswith("CLIFF:"): cur["cliff"] = line[6:].strip()
            elif line.startswith("@"): loc = line[1:].strip(); cur.setdefault("locs", {})[len(cur["clips"]) + 1] = loc
            elif re.match(r"^\d\d \|", line):
                n, vis, aud = [s.strip() for s in line.split("|", 2)]
                cur["clips"].append((n, vis, aud))
    out = ROOT / "Claude"; (out / "srt").mkdir(parents=True, exist_ok=True)
    introduced, allmd = set(), ["# THE ZERO-RANK SUMMONER — all 50 episodes\n"]
    for e in eps:
        if len(e["clips"]) != 12: raise SystemExit(f'{e["num"]} has {len(e["clips"])} clips, expected 12')
        md = [f'# {e["num"]} — {e["title"]}\n', f'**Hook:** {e["hook"]}  \n**Cliffhanger:** {e["cliff"]}\n']
        notes, srt, si = [], [], 1
        for ci, (n, vis, aud) in enumerate(e["clips"], 1):
            t0 = (ci - 1) * 10
            if ci in e.get("locs", {}): notes.append(f"- {t0//60}:{t0%60:02d} — location card: **{e['locs'][ci]}**")
            for k in re.findall(r"\{([A-Z]+)\}", vis):
                if k not in introduced and CAST[k][2]:
                    introduced.add(k); notes.append(f"- {t0//60}:{t0%60:02d} — name card: **{CAST[k][0]}** / _{CAST[k][2]}_")
            seen, shots = set(), [s.strip() for s in vis.split(" / ")]
            body = " ".join(f"[{a:02d}-{b:02d}s] {expand(s[0].upper() + s[1:], seen)}." for s, (a, b) in zip(shots, TIMES[len(shots)]))
            segs = [audio(s) for s in aud.split("//")]
            lines = [x[1] for x in segs if x[1]]
            for i, (spk, txt) in enumerate(lines):
                a = t0 + 10 * i / len(lines) + 0.3; b = t0 + 10 * (i + 1) / len(lines) - 0.2
                srt.append(f"{si}\n{ts(a)} --> {ts(b)}\n{txt}\n"); si += 1
            md.append(f"### Clip {n}  ({t0//60}:{t0%60:02d})\n```\n{body} {' '.join(x[0] for x in segs)} {STYLE}\n```\n")
        md.insert(2, "**Edit notes (add in CapCut/editor):** subtitles from `srt/" + e["num"] + ".srt`, white bold, lower third.\n" + "\n".join(notes) + "\n")
        (out / f'{e["num"]}.md').write_text("\n".join(md))
        (out / "srt" / f'{e["num"]}.srt').write_text("\n".join(srt))
        allmd += md + ["\n---\n"]
    (out / "ALL_EPISODES.md").write_text("\n".join(allmd))
    print(f"built {len(eps)} episodes, {sum(len(e['clips']) for e in eps)} clips")


if __name__ == "__main__":
    main()
