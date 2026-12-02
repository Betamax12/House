#!/usr/bin/env python3
"""Expand the compact episode files into ready-to-paste Gemini (Veo) prompts.

Usage:  python3 build_prompts.py            -> writes Claude/EP01.md ... EP50.md + ALL_EPISODES.md
        python3 build_prompts.py --aspect 16:9   (default 9:16)

Source format (episodes_src/*.txt):
  ## EP01 | Title
  HOOK: on-screen hook text
  01 | visual action with {TOKENS} | N: narration   (or ARIN: "line", LYRA: "line" ...)
  CLIFF: what the cliffhanger is
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).parent
ASPECT = sys.argv[sys.argv.index("--aspect") + 1] if "--aspect" in sys.argv else "9:16"

CAST = {
    "ARIN": "Arin Vale (a lean 21-year-old man with messy black hair with one white streak, amber eyes, a worn grey academy coat with patched elbows, a bandaged left hand)",
    "NIL": "Nil (a small cat-sized black ink fox with smoky edges, glowing white eyes and a tiny cracked silver crown mark on its forehead)",
    "NILTRUE": "Nil's true form (a colossal wolf made of black smoke and starlight, glowing white eyes, a cracked silver crown floating above its head, broken silver chains trailing from its legs)",
    "LYRA": "Lyra Thorn (a 21-year-old woman with a long crimson braid, sharp green eyes, a crimson-and-gold academy uniform with a short cape)",
    "SOLENNE": "Solenne (a huge phoenix of living golden-red flame)",
    "DORIAN": "Dorian Hale (a tall arrogant 22-year-old noble with slicked-back platinum hair, ice-blue eyes, a white-and-gold armored coat)",
    "VEX": "Vex (a lightning griffin with silver feathers crackling with blue electricity)",
    "CORVIN": "Headmaster Corvin (an old man with a long silver beard, a monocle and deep-blue star-embroidered robes)",
    "GARRAN": "Instructor Garran (a huge bald man with a scarred face, a black eyepatch and heavy iron gauntlets)",
    "MALCOR": "Malcor (a tall figure in flowing black robes and a white porcelain mask with glowing gold cracks)",
    "CASSIAN": "Cassian Vale (a gaunt 28-year-old man with long black hair streaked white, amber eyes, a glowing silver sigil scar across his left cheek, black robes)",
    "MIRA": "Mira Vale (a 19-year-old woman with short black hair, amber eyes, a white healer's coat with a green sash)",
    "PIP": "Pip (a chubby cheerful 20-year-old cadet with round glasses, a messy green scarf and a tiny glowing green turtle on his shoulder)",
    "IGNAR": "Ignar (a colossal beast of glowing magma with wings of black smoke and burning horns)",
    "HALE": "Lord Hale (a stern 55-year-old nobleman with platinum hair, gold armor and a golden mask hanging from his belt)",
    "SHELL": "Old Shell (an ancient turtle as big as a hill, with moss, ruins and glowing green runes on its shell)",
    "FERRUM": "Ferrum (a towering giant of rusted iron plates with glowing molten-orange seams)",
    "THALASS": "Thalass (a gigantic sea serpent with dark teal scales and glowing blue fins)",
    "ZEPHRA": "Zephra (a vast eagle made of living thunderclouds with lightning for eyes)",
    "MORROW": "Morrow (a giant moth with wings of golden clockwork gears)",
    "SERAPHS": "the Seraphs (faceless knights of white marble with golden chain halos)",
}
EXTRAS = {
    "CROWD": "The crowd shouts", "TURTLE": "Old Shell says in a slow ancient voice", "LORD HALE": "Lord Hale says",
    "FIRST SUMMONER": "The faceless First Summoner says", "KADE": "Kade says in a hollow voice",
    "HOLLOW": "The masked Hollow elder says", "JAILER": "The four-armed jailer says",
    "COMMANDER": "The Seraph Commander says in a deep inhuman voice",
    "VOICE": "A deep inhuman voice echoing from everywhere says",
}
STYLE = (f"Style: high-quality 2D anime, cinematic lighting, dynamic camera, fast intense action, "
         f"vivid colors, {ASPECT} aspect ratio, 10 seconds of continuous motion. "
         "No narrator, no voice-over, only the characters' own voices and sound effects. "
         "Stylized fantasy action, no gore, no realistic injuries.")


def expand(text, seen):
    def sub(m):
        k = m.group(1)
        if k not in CAST:
            raise SystemExit(f"unknown token {{{k}}}")
        if k in seen:
            return CAST[k].split(" (")[0]
        seen.add(k)
        return CAST[k]
    return re.sub(r"\{([A-Z]+)\}", sub, text)


def audio(a):
    who, _, line = a.partition(":")
    who, line = who.strip(), line.strip().strip('"')
    if who == "SFX":
        return f"No dialogue. Sound only: {line}."
    if who in CAST:
        return f'{CAST[who].split(" (")[0]} says: "{line}"'
    if who in EXTRAS:
        return f'{EXTRAS[who]}: "{line}"'
    w = who.lower()
    return f'{"An" if w[0] in "aeiou" else "A"} {w} says: "{line}"'


def main():
    eps, cur = [], None
    for f in sorted((ROOT / "episodes_src").glob("*.txt")):
        for raw in f.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#!"):
                continue
            if line.startswith("## EP"):
                num, title = [s.strip() for s in line[3:].split("|", 1)]
                cur = {"num": num, "title": title, "clips": [], "hook": "", "cliff": ""}
                eps.append(cur)
            elif line.startswith("HOOK:"):
                cur["hook"] = line[5:].strip()
            elif line.startswith("CLIFF:"):
                cur["cliff"] = line[6:].strip()
            elif re.match(r"^\d\d \|", line):
                n, vis, aud = [s.strip() for s in line.split("|", 2)]
                cur["clips"].append((n, vis, aud))
    out = ROOT / "Claude"
    allmd = ["# THE ZERO-RANK SUMMONER — all 50 episodes (ready-to-paste Gemini prompts)\n"]
    for e in eps:
        if len(e["clips"]) != 12:
            raise SystemExit(f'{e["num"]} has {len(e["clips"])} clips, expected 12')
        md = [f'# {e["num"]} — {e["title"]}\n', f'**Hook (on-screen text, first 3 s):** {e["hook"]}\n',
              f'**Cliffhanger:** {e["cliff"]}\n']
        for n, vis, aud in e["clips"]:
            seen = set()
            md.append(f"### Clip {n}\n```\n{expand(vis, seen)}. {audio(aud)} {STYLE}\n```\n")
        (out / f'{e["num"]}.md').write_text("\n".join(md))
        allmd += md + ["\n---\n"]
    (out / "ALL_EPISODES.md").write_text("\n".join(allmd))
    print(f"built {len(eps)} episodes, {sum(len(e['clips']) for e in eps)} clips")


if __name__ == "__main__":
    main()
