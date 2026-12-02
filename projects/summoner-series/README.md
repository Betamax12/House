# THE ZERO-RANK SUMMONER — 50-episode Gemini series

**Logline:** At awakening day every cadet summons a monster. Arin Vale summons *nothing*: a blank sigil, Rank Zero, the academy joke.
The blank sigil turns out to be the only mark that can bond with the twelve sealed **Calamities**, and the masked villain who wants them has the same mark.

- 50 episodes × 12 clips × 10 s = **2:00 per episode**, 600 clips total.
- Every episode: **clip 01 = hook** (it starts mid-action, with the conflict stated in the first line) → escalation → **clip 12 = cliffhanger**.
- Ready-to-paste prompts: `Claude/EP01.md` … `Claude/EP50.md` (or `Claude/ALL_EPISODES.md`).
  Each clip has the full character description, the dialogue/narration line and the style + safety line, so every prompt stands alone.

## Style (matched to the reference video)
- **Photoreal live-action fantasy**, not anime. Marble-and-glass academy with blue light lines, dragons in the sky, gritty Ashmarket slums.
- **3 fast shots per 10 s clip** (`[00-03s] [03-07s] [07-10s]`). Lots of extreme close-ups (boots, palms, fists, eyes, a red trickle at the lip), with a low angle on the bully and a high angle on the victim.
- **Slow, emotional storytelling:** one main scene per episode. Humiliation escalates, then the hero's **inner voice** explains the family sacrifice over a tinted flashback (warm gold = happy past, cold blue = loss), and the episode ends on a decision or reveal.
- **No narrator.** Only the characters' voices, sound effects, and Arin's own inner voice (marked `ARIN-V` in the source; his lips don't move).
- **Text is added in the editor, not by Gemini** (Veo garbles text): location cards, character name cards with a role line, and burned-in subtitles.
  Each `EPxx.md` lists the exact times for the cards, and `Claude/srt/EPxx.srt` holds the subtitles. Import that file into CapCut.

## How to use it with Gemini (Veo, 10 s)
1. **Make the character reference images first.** Use this template with each description in `build_prompts.py`: *"Photorealistic full-body cinematic character portrait, front view, neutral background: [description]."*
2. For each clip, use image-to-video / "Ingredients" with that character's reference attached, then paste the prompt.
3. When the location stays the same, use the last frame of a clip as the first frame of the next one.
4. Edit: put the clips in order (12 per episode), import the `.srt`, then add the location card and name cards at the times listed under "Edit notes".
5. Aspect ratio defaults to 9:16. For 16:9: `python3 build_prompts.py --aspect 16:9`.
6. To change something, edit `episodes_src/*.txt` and rerun `python3 build_prompts.py`.

## Keeping the blood and fighting without getting blocked
Gemini allows intense **fantasy** combat. What it blocks is realistic gore, real-world weapons used on people, and minors in danger. So the series is built like this:
- **Everyone in a fight is an adult** (cast is 19–55, the setting is an adult academy). Never add "kid", "child", "boy" or "teen" to a fight clip.
- **Blood is anime-style and small**: "a thin crimson streak across his cheek", "a red streak at the corner of his mouth", "a scrape across her cheek", "torn coat, bruises".
- **Impact replaces wounds**: shockwaves, cracking floors, sparks, shattering armor/masks, "drops to one knee", "flies twenty feet into a wall".
- **Enemies shatter, fade, turn to ash, get sealed or get turned to stone**. They never "die" on screen. Masks crack instead of faces.
- Every prompt ends with *"Stylized fantasy action, no gore, no realistic injuries"*. This tells the filter what you mean without dulling the action.
- **Words to avoid in prompts:** blood/bloody, gore, kill, murder, stab into, decapitate, corpse, dead body, throat, execute, torture, guts.
  **Use instead:** crimson streak, red sparks, strike, clash, slam, defeat, overwhelm, shatter, seal, fall, vanish into light.
- If a clip still gets refused: remove the red detail first, then change any word for a weapon touching a body into "clash/strike", then regenerate.

## Cast (locked descriptions, already inside every prompt)
| Character | Role |
|---|---|
| **Arin Vale** (21) | Hero from the Ashmarket slums. Rank Zero, blank sigil. His mother Ellen sold her griffin Vex to House Hale to pay his school fee, and faded that winter. |
| **Nil / Nihilus** | Cat-sized ink fox, secretly the colossal Wolf of the Empty Sky. |
| **Lyra Thorn** (21) | Proud fire summoner, rival turned partner. Phoenix **Solenne**. |
| **Dorian Hale** (22) | Bully → traitor → redeemed ally. Lightning griffin **Vex**. |
| **Pip** (20) | Clumsy healer. His tiny turtle is **Old Shell**, a guardian of the gates. |
| **Mira Vale** (19) | Arin's sister, a living gate key, later a healer. |
| **Headmaster Corvin** | Knows the secret. Hidden summon: a celestial star owl. |
| **Instructor Garran** | Brutal teacher. Trained both Vale brothers. |
| **Malcor = Cassian Vale** (28) | Masked villain, Arin's erased older brother, trying to save the world the wrong way. |
| **Lord Hale** | Dorian's father, Hollow general. |
| **Calamities** | Ferrum (iron), Ignar (fire), Thalass (sea), Zephra (storm), Morrow (time), and more. |
| **The Devourer** | A black sun with teeth behind the Twelfth Gate. The true final enemy. |

### Character reference image prompts (generate these once)
- *Full-body anime character sheet, front and side view, white background: Arin Vale, a lean 21-year-old man with messy black hair with one white streak, amber eyes, worn grey academy coat with patched elbows, bandaged left hand with a glowing blank silver circle on the palm. High-quality 2D anime style.*
- Repeat the same template for Lyra, Dorian, Pip, Mira, Corvin, Garran, Malcor (masked), Cassian (unmasked), Lord Hale, and a creature sheet for Nil (small and true form), Solenne, Vex, Old Shell, Ferrum, Ignar, Thalass, Zephra and Morrow. The descriptions are at the top of `build_prompts.py`.

## Season map
| Arc | Episodes | What happens | Finale cliffhanger |
|---|---|---|---|
| 1. The Empty Sigil | 1–10 | Humiliation, Nil revealed, tames iron giant Ferrum, trial by combat, Dorian betrays | Malcor has the *same* blank sigil |
| 2. Tournament of Gates | 11–20 | Underdog tournament wins, Mira kidnapped, prison break, catches a falling arena | Thalass breaks free: save his sister or the city |
| 3. Behind the Mask | 21–30 | Contracts the sea and the storm, Lyra loses her phoenix, Dorian breaks his leash | Malcor unmasked: **Cassian, his erased brother** |
| 4. Summoner With Nothing | 31–40 | Nil stolen, Arin powerless and hunted, mountain training, Garran's sacrifice, true name **Nihilus** | Every gate opens at once |
| 5. War of Twelve Gates | 41–50 | Calamity alliance, Academy siege, Cassian's real motive, the Devourer, the brothers' final contract | A hidden **Thirteenth Gate** (Season 2 hook) |
