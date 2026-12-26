# Lessons (read before every video)

Every mistake that has already happened once, so it never happens twice.

## Style
- Characters that don't match the reference kill the whole look. Study close-up frames, use a thick brush outline,
  Ricks-style faces and chunky limbs. **Replicate the reference, never the kit default.**
- Thin outlines and limbs vanish at small sizes (banners, pfps): use `weight: 1.35` for branding.
- Moustache in the nose or mouth, a beard covering the mouth, hats floating above heads, hidden eyebrows: all wrong.
- Keep FX (smoke, sparkles) clear of faces and hats.
- His characters are more expressive than you think (eyes, faces) and have a thicker outline. Push expressiveness.

## Motion and shots
- **Something must move every second.** Characters walk, gesture, change expression, flap mouths and blink, and the background reacts.
  Holding poses while only the camera moves reads as flat and boring.
- Empty shots and slow straight-line camera moves kill retention.
- A frame showing only a hat means the camera is looking too high. Check stills of EVERY shot.
- 9:16 pushes characters out of frame. Keep them close together (two-shots ±0.5–0.7 m). Avoid over-zoomed frames.
- A procedural layer (beat nods, ±0.05 m hops, small gesture swaps) is invisible at 9:16 and isn't acting. Something has to happen
  **every frame**: in the background, in the foreground, on the character, around it, on the set, tied together by seamless camera
  movement. Measured fix: docs/07 (7 motion layers, story action on every clause, transitions as camera moves, composition change
  ≤ 2.2 s) and the `tools/study/qa_motion.py` gate. Never take the easy route of more camera wiggle.
- In all 19 Ricks clips, everything except the characters is 3D (flies, paper, lamps, coins). Flat 2D card FX look cheap.
  Every FX is real 3D geometry with the ink outline.
- Never frame body parts alone (a tilt-up starting on boots). A reveal starts on a named story object, and a face/context is always in frame.
- Sign text can overflow its board: auto-fit sign text.
- A camera that is fitted to "include everyone" can fly backwards through a wall. Clamp every camera key inside the set's walls and ceiling.

## Audio
- Trimming at whisper timestamps (-45 dB) cuts words mid-syllable. Trim on silence only (-58 dB, 90 ms guards).
  The video can be longer; a cut word can't be fixed.
- Music/SFX too loud drowns the narrator. Keep them under the voice like Ricks, or quieter.
- Use real downloaded sounds, never synthesized ones.
- **Never reuse the same music bed.** A different track for every video; keep a music log.
- Time-stretching the voice (even 1.1x) smears it. Write a shorter script instead.
- Long comma-chained sentences make the voice monotone. Short standalone lines, questions and real pauses sound natural.
- Glow must be **visible**: 0.16 opacity is invisible, 0.4 is right.

## Process and usage
- **ElevenLabs: one take only, and state the credit cost first.** Multiple takes burn thousands of credits.
- 192 kbps output needs a paid tier; use mp3_44100_128.
- Render on your own PC. Cloud renders are slow and expensive; use the cloud for checking stills only.
- Freesound's CDN can return 403 from cloud machines and Mixkit rate-limits (429). Keep a local SFX/music folder.
- Keep API keys out of git (`.env`, env var). Rotate a key if it was ever pasted somewhere public.

## The "huge drop in quality" checklist (root causes seen once, never repeat)
- **Choppy motion.** Gesture blends quantised to 0.1 steps (`q(..., 1)`) make arms jump in 10 visible steps. Never quantise motion
  coarser than 0.02. Render a low-res moving proxy of the whole video and pass qa_motion before shipping.
- **Low-quality sets.** Building many sets in one pass and shipping after one round of stills. Every set gets a full detail pass
  (textures, clutter, life, lighting) and a side-by-side comparison with the reference.
- **Bad TTS.** Guessed stock voice IDs that were never auditioned, stacked time-stretches, hard splice gaps. Audition every voice first.
- **Skipping the gate.** "Go" means run the checklist first, then ship.
- **EEVEE "Shadow buffer full".** Too many shadow-casting lamps on a 6 GB GPU. Raise `shadow_pool_size`, halve `shadow_resolution_scale`,
  and let only key lights cast shadows.
- **Captions out of sync (Pick6).** timing.py's silence-align fallback spreads words evenly inside each phrase, so captions drifted up to 0.7 s
  (the first words were late). Without whisper, force-align with tools/align_words.py (pocketsphinx; the en-us model ships in the wheel):
  `Decoder.set_align_text(script)` on 16 kHz mono voice, then use the per-word `seg()` start/end frames (10 ms). Then run captions.py.

## Real-world performance (from the user's Facebook stats)
- **SleepTwice v1 flopped: 155 views, 0 engagement, 60% swiped away by 0:03, about 8% left by 0:19.** SaltCoffee got 4.7K views and held about 55% at 0:10.
  Root causes:
  1. Frame 0 broke H39. It showed a half-cropped sleeping face and a clock, and the shadow only appeared at 1.5 s. Facebook also used that dull frame as the cover.
  2. The voice opened with an ElevenLabs `[hushed]` tag, 4 dB quieter than the rest of the video.
  3. The hook resolved itself by 0:06 ("ninth time") and went straight into backstory, so no question stayed open.
     SaltCoffee kept one open ("Then they take one sip").
  4. The topic didn't match the page. Followers came for family/grandparent stories, and this was college horror in second person; follower views were 74% below typical.
  Fixes:
  - Frame 0 must show the scariest or funniest image of the story, with every face fully visible.
  - Check the first 4 s of the voice: within 2 LUFS of the rest. Avoid `[hushed]`/`[whispers]` on sentence 1.
  - Keep one question unanswered until the twist.
  - Pick topics in the page's proven lane: family members with a weird habit.
  - Set the Facebook cover by hand. Put an easy, specific question in the first description line, and pin a comment within the first minute.
- **qa_motion composition metric vs EEVEE.** The final EEVEE render measures about 2.6 s per composition change, while the WORKBENCH proxy of the same cut measured 1.67 s.
  Real lighting evens out the color histograms, so same-room shot changes stop registering. Leave margin on the proxy (target ≤ 1.6 s) or re-check on an EEVEE preview.

## 2026-12-11: match the railroad reference's characters and motion
- **Feedback:** the user compared our characters with "Why Perfect Railroads Don't Work" and asked to update everything.
- **What was different:** our heads were shaded 3D balls with big white eyes; theirs are flat white with dot eyes, heavy lids and thick
  angled brows. They wear hats and tailored costumes; ours had hair and plain pastel tops. Our hands and feet were big balls. Our bodies
  wobbled and bounced all the time; theirs snap into a pose and hold, with the face, camera and world carrying the motion.
- **Fix:** style bible §1b and rulebook 18, 26b–e, 31b, 36b. Code changes are in blender/char3d.py, blender/drive3d.py (new template,
  computes the expression `_age`), tools/faces3d.cjs, characters/rick.js and characters/rick_ext.js.
- **Rule of thumb:** if a body moves without a story reason, hold it. Move the camera, the face or the world instead.
- **Second pass ("look at the details thoroughly, like the arms"):** a close-up comparison showed our limbs were too thin and
  stick-like, the shoulders too low and the outline too thin. Their limbs are thick rubber hoses in one smooth arc, the hands are
  small or tucked away, and the ink is bold. Lesson: **measure details on crops at full resolution, never guess them from a contact sheet.**

### 2026-12-11 (third pass): "Look at the arms"
- Our arms were about half as thick as the reference (5% vs 9–10% of body width), lit navy-blue with shine, and the hanging arm
  floated away from the body. The reference limbs are solid, flat, near-black ink strokes as thick as the legs, and a hanging arm hugs the side.
- Fix: ARM 0.024, LIMB 0.025, HAND 0.034; the flat `limb_ink` material (#120d0c, emission); the 'hang' pose and P_stand hands moved in to the body.
- Lesson: measure limb thickness as a fraction of **body width** on full-resolution crops of both videos side by side, and check the
  colour after exposure (a dark brown base renders medium brown at exposure 0.45).
- Follow-up, user: "the arms, its bent so strange". Cause: every arm point was pushed onto the body surface (arms traced the body
  outline), and a fixed 0.6 arm length folded into a zig-zag when the hand was near the shoulder. Fix: `_hose_arm`, one quadratic
  curve through an IK elbow that swings out and down, a reach-adaptive length (d x 1.3, max 0.58), and the elbow kept clear of the body by about 2.6x the arm
  margin; 'hip' target raised to the waist.

## Side Door (2026-12-11) – user: "some walls are blocking camera, he walks through the door, spot other mistakes"
- Camera targets an actor/point with azimuth/elevation/distance (story.py K()), clamped to the subject's side of every wall (zones out/in/club), and is pushed out of every character (0.75 m) and every revolving-door drum (1.35 m). The first pass put the lens inside Gary's head and inside Brenda.
- Never follow a subject who passes behind a wall/glass drum from the other side: split the shot and cut to the side he ends up on (s16 outside -> s17 inside).
- Doors: open a door wide enough for the walker's body (leaf tip clear of the body radius ~0.22 m at s 0.65) and route the path through the gap; check the leaf line against the path numerically.
- Clear props out of crowd lanes and dance floors (club tables were under the dancers and in the rush lane).
- Preview in EEVEE (scale 0.25, 4 samples), not Workbench: Workbench draws glass as solid grey walls and the user reads them as walls blocking the camera.

### Side Door, pass 2 (EEVEE contact-sheet review)
- A zone clamp (camera can't go past the wall) silently pulls the camera in and over-zooms. When the subject stands near a wall, aim the camera along the wall (from the side), never into it. After every camera edit, print the camera's real position and distance to the subject.
- Check which way the subject is facing: a camera on the wrong side shows the back of the head. Put the camera on the side the character faces.
- Through-glass shots: pick the angle where the door's centre post and frame posts land between faces, not across them. Test ±30° and keep whichever angle is clear.
- Signs and handles on glass doors cover faces at eye level. Raise the camera (el 25–30) so the line of sight passes over them.
- After editing CAM, always re-run story.py: rebuild.sh does NOT regenerate frames.json.

### Side Door, pass 3 (user: "Gary's door entrance, turnstile heads glitching through each other, people passing through things")
- Collision only covers solid set objects. Glass, doors, revolving wings and other characters are NOT covered. Run `work/clip_check.py`, which checks body vs body (with lean), facade glass, door leaf, wings, drum walls and turnstiles, and fix until it is clean.
- `lean` tips the head forward ~0.5 m at 1.0. Two characters leaning into each other need ~1.2 m between their feet and lean ≤ 0.5, so they meet forehead to forehead instead of passing through.
- Doors need real choreography: walk up, reach for the handle on the correct side, the door swings clear of the body, walk through the middle of the opening, the door closes behind. Hardware must match the swing direction: a pull handle on the side it opens toward, a push bar on the other side.
- Crowds converging on one spot need fixed end slots (≥ 0.5 m apart), and they leave in front-to-back order so nobody walks through anybody.
- Anything that sweeps (wings, doors) must never sweep through a character: choose the sweep direction, or move the people first.
- Check crowd positions against furniture footprints (the reception desk swallowed one row of the turnstile crowd).

## Jason vs the Skinwalker corrections (2026-12-20)
- **No 2-frame moves.** The user saw "only 2 frames every movement" (stop motion). Every pose change now gets 10–15 real in-between frames: a small anticipation dip, an eased move, a slight overshoot, a settle (`pose_c` in story.py, used by snapv/snapy). Arm-mode switches ('hang'→'raise', hand targets jumping) blend over 10 frames along an outward arc (`arms_prev`/`arms_u` in pose_jason; Char3D L/R card arms ease in the driver). Never let a limb pop from one pose to the next.
- **Nothing between the lens and the subject.** Check every key for walls, posts, props and other actors on the line from camera to target, especially two-target framings, which push the camera back into walls. Azimuth interpolation is linear: write 240, not -120, or the camera orbits the long way through the set.
- A shapeshifter mid-transformation changes only what the script says: "her arm transformed" means mom stays mom and only the arm becomes the monster's. "He laughs with its smile" means her face with the monster's grin.
- A face decal (the wide grin) must replace the face's own mouth: switch the base expression to one with a tiny mouth ('neutral'), or the two mouths overlap.
- A biter riding a back needs its head on the shoulder it bites. Snap the head, not the pelvis.

## Jason vs Chara corrections (2026-12-26) – user: "The way chara stab jason weird the way chara run weird"
- A small character's run must match cadence and stride to ground speed (Chara: hip_y 1.07, run_rate ~12.9, stride 0.42, upright hunch ≤0.14), or the feet slide and the legs look bow-legged.
- Stab targets must be within the small character's reach: jump into an overhead strike or thrust upward into a tall victim's belly; never stab sideways into the hip.
- Put stab cameras on the knife side so the blade is seen going in.
- Props parented to ROOT need the set x offset (W()); props parented to the set group use set-local coordinates.
- Occluder hiding: call view_layer.update() before casting silhouette rays, or the world matrices are stale.
