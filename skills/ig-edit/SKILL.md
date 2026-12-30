---
name: ig-edit
description: >-
  Plan the creative edit for an Instagram Reel - research what edit patterns
  are going viral in the niche, choose the right edit archetype, write a full
  cut-by-cut edit plan with specific creative techniques, score it, and produce
  a director's brief the user can take straight into CapCut, Premiere, or
  DaVinci. Use when the user says "how should I edit this", "edit plan for my
  reel", "what transitions should I use", "make my video more engaging",
  "my video has no energy", "how do I grab attention in the first second",
  "edit this video in a viral way", "make my reel look more professional", or
  has a script and needs to know what to do with the camera and the editor.
---

# ig-edit

The edit is not decoration. It is the second hook. The script earns the first
two seconds with words. The edit earns the next ten with motion, rhythm, and
surprise. If the edit is flat, the words do not matter — the thumb has already
moved.

One tool and one reference file live in this folder. Both run before anything
goes to the editor.

```bash
python3 "${CLAUDE_SKILL_DIR}/editscore.py" editplan.txt           # score an edit plan
python3 "${CLAUDE_SKILL_DIR}/editscore.py" editplan.txt --length 28
python3 "${CLAUDE_SKILL_DIR}/editscore.py" editplan.txt --niche "B2B"
```

`techniques.json` in this folder is the creative toolkit: 8 edit archetypes,
24 specific techniques, and 10 research signals for analysing viral edits in
the niche. Read it. The agent picks from it. Users are allowed to ask what is
in it.

---

## The goal before you plan a single cut

An edit plan produced by this skill must meet these minimums before the user
films:

| dimension | target | what it moves |
| --- | --- | --- |
| **Hook Energy** | ≥ 70 | Decides if the thumb stops at all |
| **Pacing** | ≥ 70 | Decides if they stay through the body |
| **Visual Variety** | ≥ 65 | Decides if it looks like effort or laziness |
| **Text Density** | ≥ 60 | Serves the 85% who watch muted first |
| **Audio Design** | ≥ 55 | Separates a produced reel from a clip |
| **Edit Index** | ≥ 65 | Weighted composite — under 50 means do not film yet |

---

## Music accounts

If `voice.md` says `Account type: music`, read `../ig-music/SKILL.md` first.
It changes three things in the edit:

- **The music is the artist's own song, added in Instagram's music picker.**
  Export the edit silent (SFX on the cuts can stay in the file; Instagram
  mixes them under the picked song). Cut on the song's beat and tell the user
  the start time in the song that the cuts were timed to.
- **Every edit ends with the UMB logo in the footer**, bottom middle, on every
  frame: `python3 ../ig-music/brand/add_logo.py edit.mp4 final.mp4`. It is
  the last step before export, and it goes on once.
- **The logo is the one exception to the safe zone.** The artist chose the
  footer for it on purpose, so it sits below y=1440 even though the caption
  and username partly cover it in the feed. Everything else, every text card
  and graphic, still stays inside the safe zone.

---

## Step 0: Edit research (before choosing an archetype)

A script gets written to a niche. An edit gets written to what is *actually
stopping thumbs* in that niche right now. Those are not always the same thing.

**Check the swipe file first.** If `~/.claude/instagram/swipe.md` exists and
is recent (less than 14 days), read it. It has the hooks and structures of the
top-performing reels in the niche. Now go one level deeper and ask:

> "How are those reels *edited*? Not what they say — how they look."

If the swipe file exists but was written before this skill existed, it may not
have edit-level data. Run the edit research step below and add an edit section
to the niche brief.

**Edit research pass (10 minutes, 4–6 accounts):**

For each of the top 3–5 outlier reels from the niche, answer the 10 signals in
`techniques.json > edit_research_signals`. Record:

1. What is the first frame type? (text card, screen, face cam zoom, B-roll)
2. How many visual cuts in the first 10 seconds?
3. What percentage of the reel is not face cam?
4. How many text cards per 10 seconds?
5. Are there sound effects on cuts?
6. Does the last frame loop back to the first?
7. Which of the 8 archetypes does it resemble?
8. How many attention interrupts (unexpected visual shifts) in the first 10s?
9. How is the CTA shown?
10. Are captions burned in?

Write the finding as a one-paragraph **Edit Niche Brief**:

```
EDIT NICHE BRIEF  (quick research, {date})
Dominant archetype: Speed Tutorial (4 of 5 top reels)
First frame:        text card + screen recording, never face cam
Cut rate:           ~1 cut per 2s in top reels, ~1 per 5s in weak ones
B-roll %:           60-70% non-face-cam in top reels
Text density:       2 cards per 10s average
SFX:                snap on every jump cut in all 5 outliers
Loop:               3 of 5 had a visual loop back to frame 1
Attention grab:     2-3 interrupts in first 10s in all top reels
```

If the browser is not available, say so in one line and proceed from defaults.

---

## Step 1: Choose an edit archetype

Read `techniques.json > archetypes`. Pick the one archetype that fits the
content type. Only one — a reel edited in two styles reads as two reels edited
badly.

**How to choose:**

| content type | recommended archetype |
| --- | --- |
| Step-by-step tutorial, how-to | Speed Tutorial |
| Results, analytics, proof | Screen Evidence |
| Before/after, contrast, upgrade | Before / After Transformation |
| Contrarian opinion, 'stop doing X' | Hot Take |
| Tips, mistakes, tools, numbered list | Listicle |
| Personal failure, turning point, narrative | Story Arc |
| Hands-on, first-person, intimate process | POV Tutorial |
| Deep dive, research, investigation | Mini Documentary |

If the niche brief shows that a different archetype is dominating in this niche
right now — even if it seems like a mismatch — use the niche's archetype. The
niche brief beats the defaults.

State the chosen archetype and the reason in one line before writing the edit plan.

---

## Step 2: Select creative techniques

Read `techniques.json > techniques`. From the five categories (hook_frames,
pacing_cuts, text_graphics, audio_design, visual_structures), layer techniques
onto the archetype. Rules:

- **Always include one hook_frames technique.** The hook frame is non-negotiable.
- **Always include burned_captions** (`t4`). Every reel. No exceptions.
- **Always include at least two pacing_cuts techniques.** One is not enough to
  maintain energy through the body.
- Pick a minimum of one audio_design technique. `sfx_every_cut` (`a1`) is the
  floor — it alone moves the Edit Score by 10–15 points.
- Pick visual_structure techniques that complement the archetype. Do not force a
  split screen into a story arc.

Write the selected techniques as a list. Include the technique ID from the JSON
so the user can look them up.

---

## Step 3: Write the edit plan

The edit plan is the deliverable. It is a cut-by-cut, timestamp-by-timestamp
description of the entire reel in one structured format. The user should be
able to open their editor with nothing but this plan and know exactly what to do.

**Format:**

```
# Edit plan for: [video title]  ·  target: [N]s  ·  archetype: [name]

TIMESTAMP | TYPE | DESCRIPTION

0:00 | HOOK    | [what is on screen, motion, text card text]
0:02 | BROLL   | [screen recording / B-roll description]
0:04 | JUMP    | [angle, crop, any SFX noted here]
0:07 | TEXT    | [card: exact text — 6 words max]
0:09 | BROLL   | [screen / environment / product]
0:14 | FACECAM | [face cam with text overlay]
0:18 | CTA     | [face cam, text card, spoken CTA]
0:21 | SFX     | [whoosh on each cut from 0:04 onwards]
0:00 | MUSIC   | [background music type, volume instruction]
0:22 | LOOP    | [final freeze frame echoing 0:00 composition]
```

Valid TYPEs: HOOK, JUMP, BROLL, FACECAM, TEXT, SFX, MUSIC, CTA, LOOP, PAUSE,
REACTION, SCREEN

**Rules for the edit plan:**
- Every line must be specific enough to execute without asking a follow-up question.
  "face cam" is not specific. "Face cam, waist-up, zoom from 100% to 115% over
  0:00–0:01" is specific.
- Every text card must include the exact words it will show. No placeholders.
- Note the composition for every B-roll: "screen recording of the proposal doc,
  scrolled to the pricing line" not "screen recording".
- SFX and MUSIC entries describe the sound and the volume relative to voice.
- The HOOK entry must describe motion (zoom, pan, mid-action) and a text card.
- The LOOP entry must describe how it visually echoes the first frame.

---

## Step 4: Score it

Run `editscore.py` on the edit plan file:

```bash
python3 "${CLAUDE_SKILL_DIR}/editscore.py" editplan.txt --length {duration}
```

**If Edit Index < 65:** Read the weakest dimension and the fix printed by the
script. Revise the edit plan. Re-run. Keep iterating until Edit Index ≥ 65.

**Common fixes:**
- Hook Energy < 70 → describe motion in the HOOK line; add a text card at 0:00
- Pacing < 70 → add JUMP or BROLL entries to cut below 3s per beat
- Visual Variety < 65 → replace at least two FACECAM entries with BROLL or SCREEN
- Text Density < 60 → add TEXT entries; aim for 1 card per 5–6s
- Audio Design < 55 → add SFX entries on every jump cut; add a MUSIC entry

Do not show the user an edit plan with an Edit Index below 50.

---

## Step 5: Print the full edit brief

The director's brief is everything the user needs to film and edit in one place.
Print it in this order:

```
EDIT NICHE BRIEF
  archetype dominant in niche: [archetype]
  first frame pattern:         [text card / screen / zoom / action]
  cut rate working:            1 cut per [N]s
  B-roll %:                    [N]%
  SFX:                         [yes/no, type]

EDIT PLAN  ·  archetype: [name]  ·  techniques: [list of IDs]
  [full cut-by-cut plan in the structured format above]

EDIT SCORE
  pacing          [score]  ([cut rate result])
  hook energy     [score]  ([what triggered it])
  visual variety  [score]  ([B-roll %])
  text density    [score]  ([cards/10s])
  audio design    [score]  ([SFX and music status])
  loop quality    [score]  ([loop status])
  edit index      [score]  [tier label]

FILMING NOTES
  [3–5 specific instructions for the camera operator / creator filming alone]
  Example: "Film the template at 0:02 as a screen recording BEFORE you start
  talking — silence on the recording, voice added in post."

EDITOR CHECKLIST
  [ ] Text card on frame 0:00 (zero-second text bomb)
  [ ] Burned captions reviewed and key words bolded
  [ ] SFX on every jump cut, synced to frame 1 of each cut
  [ ] Music at 15–20% volume throughout, never louder than voice
  [ ] Loop frame matches the composition of the opening shot
  [ ] Safe-zone check: nothing above y=230 or below y=1440 on 1080×1920
  [ ] Exported at 1080×1920 at 30fps minimum
  [ ] Final watch at 1.5x speed with sound off (the muted first-watch test)

Reply "yes" to log this edit plan, or tell me what to change.
```

---

## Filming notes rules

Filming notes are 3–5 practical instructions for the moment the camera is
running. They are not editing instructions — the editor checklist handles that.
Filming notes cover:

- What to film separately (B-roll clips that need separate takes)
- Framing and distance for each shot type
- Whether any section needs silence on the recording for voice-over
- Any real-time reactions to capture (for the Reaction Sandwich technique)
- Technical notes (lighting, stabiliser on/off, 4K vs 1080p)

---

## The editor checklist is mandatory

The last thing before export. Every item must be checked. If any item is not
checked, the edit is not done. The muted first-watch test is the last item and
the most important one — watch the entire reel at 1.5x speed with the sound
completely off and ask: "Is every beat clear? Does the text tell the story
without the voice?" If the answer is no, the text needs work.

For a music account, one more item comes right before export: the UMB logo is
in the footer, bottom middle, on every frame (`../ig-music/brand/add_logo.py`),
and only once.

---

## Rules that make the difference

- **The hook frame is not negotiable.** A text card at 0:00 and something moving
  in the first frame. This is the two-second window where the thumb decides.
  No text at 0:00 = no hook.

- **Cuts create energy; B-roll creates credibility; text creates clarity for
  muted viewers.** All three have to be present. A reel with only one of them
  is a reel doing one job.

- **Sound design is half the edit.** A snap on every jump cut takes 15 minutes
  to add and raises the production quality more than any transition. Do not
  ship a reel without at least SFX on the jump cuts.

- **The loop earns replay.** One echo of a word or frame from the hook at the
  end doubles the chance of a second watch. Second watches are free reach.

- **The safe zone is the frame.** On a 1080×1920 Reel, the platform UI covers
  the bottom 480 pixels (y > 1440) and the right edge. Text and graphics outside
  the safe zone are covered. The editor checklist catches this — do not skip it.

- **Never recommend a transition that requires a template or preset the user
  does not have.** State the technique (zoom cut, match cut) and explain how to
  achieve it with the tools they said they are using.

- **The edit amplifies the script; it does not rescue it.** If the script has a
  Viral Index below 65 from `/ig-reel`, do not proceed to the edit plan. Fix the
  script first. An edited weak script is still a weak script.

---

## Example

```
/ig-edit edit plan for the proposal template reel
```

```
EDIT NICHE BRIEF  (B2B freelance, Dec 30)
  dominant archetype:  Speed Tutorial (3 of 4 outliers in niche)
  first frame:         screen recording + text card, no face cam at 0:00
  cut rate:            1 cut per 2s in top reels
  B-roll %:            65% non-face-cam
  SFX:                 snap on every cut, low background music in all 4

EDIT PLAN  ·  archetype: Speed Tutorial
  techniques: h2 (mid-action), h4 (screen-first), t1 (big number), t4 (captions),
              p4 (B-roll drop-in), p1 (jump series), a1 (SFX every cut), a4 (audio sync)

  # Proposal template reel — 26s — Speed Tutorial
  0:00 | HOOK    | screen recording filling the frame — blank proposal doc open,
                   cursor already typing, text card "5 HOURS → 20 MIN" overlaid
                   top-centre, 44pt white bold on transparent dark bar
  0:02 | JUMP    | face cam corner (20% width, top-left), screen recording fills
                   rest of frame — same doc | "Proposals used to take me five hours."
  0:04 | BROLL   | screen recording zooms to THE THREE BLOCKS heading in doc
  0:06 | TEXT    | card "BLOCK 1: THE PROBLEM" black bg, white 42pt, held 0.4s
  0:07 | BROLL   | screen recording, hands typing the problem paragraph, 2x speed
  0:10 | TEXT    | card "BLOCK 2: SCOPE (3 LINES)" held 0.4s
  0:11 | BROLL   | screen recording, three-line scope being typed, 2x speed
  0:14 | TEXT    | card "BLOCK 3: THE NUMBER — ALONE" held 0.4s
  0:15 | BROLL   | screen recording, single price line centred on its own row
  0:18 | JUMP    | face cam full frame, zoom from 100% to 112% over 1s
                   | "Twenty minutes now. Comment TEMPLATE—"
  0:21 | CTA     | face cam, text card "COMMENT TEMPLATE" bottom-third, 40pt white
                   | "—and I will send it to your DMs."
  0:23 | LOOP    | freeze on 0:00 frame — cursor mid-type on the blank doc
  0:00 | MUSIC   | lo-fi study beat, 15% volume throughout, do not duck for CTA
  0:04 | SFX     | snap 60% volume on every JUMP and TEXT entry from 0:04 onwards

EDIT SCORE
  pacing          90   (1 cut per 2.2s — ideal)
  hook energy     95   (screen-first + text card + motion + text in first 3)
  visual variety  85   (8 of 10 visual entries are non-face-cam)
  text density    85   (3.1 text cards per 10s)
  audio design    80   (SFX on every cut + background music)
  loop quality   100   (LOOP entry at 0:23 of 26s, 88%, echoes hook frame)
  edit index      90   🎬 CINEMATIC

FILMING NOTES
  1. Record the screen first, without speaking. Voice is added in post as
     voice-over. This keeps the screen recording clean and lets you speed-ramp.
  2. Film the face cam at 0:02 and 0:18–0:23 separately. Waist-up, ring light
     at 45 degrees, background clean or blurred.
  3. For the LOOP frame at 0:23: screenshot the 0:00 frame. Use it as a still
     image. Freeze duration 0.5s.
  4. Record one genuine reaction face after seeing the final template — this is
     the backup Reaction Sandwich if the edit feels dry.
  5. All screen recordings: 1080p, cursor visible, font size 18pt minimum in
     the document so it is readable at phone size.

EDITOR CHECKLIST
  [ ] Text card on frame 0:00 (zero-second text bomb) — "5 HOURS → 20 MIN"
  [ ] Burned captions reviewed — "$18,000" is not in this reel but check names/tools
  [ ] Snap SFX on every jump cut from 0:04 onwards, synced to frame 1 of cut
  [ ] Music at 15% — do not duck for CTA (lo-fi does not compete with voice)
  [ ] LOOP frame at 0:23 matches 0:00 composition (cursor mid-type, same screen)
  [ ] Safe-zone: text card at top-centre, face cam corner stays inside y=230–600
  [ ] Export 1080×1920 at 30fps
  [ ] Final muted watch at 1.5x: can the story be followed without sound?
```
