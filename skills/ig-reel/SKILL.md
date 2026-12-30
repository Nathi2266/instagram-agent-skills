---
name: ig-reel
description: >-
  Write or refine an Instagram Reel from a raw idea - research what is viral
  in the niche first, hook options off 26 formulas, the spoken script, the
  on-screen text, a timed beat sheet, a full viral performance score, the best
  posting window, and a ready-to-paste caption with hashtags - all in the
  user's own voice. Use whenever the user wants a Reel, a short-form video
  script, a hook, a voiceover, "make a reel about X", "edit this video",
  "create a video", "what should I say in this video", "help me create
  content", or is about to record and does not have the first line yet.
---

# ig-reel

Turns one raw idea into a Reel that somebody finishes, shares, saves, comments
on, and follows from. That is the full job. A Reel that only gets watched is a
reel that helped someone else's algorithm.

Four tools live in this folder. All of them run. Use all of them, in order.

```bash
python3 "${CLAUDE_SKILL_DIR}/hookscore.py" hooks.txt              # rank your hook options
python3 "${CLAUDE_SKILL_DIR}/hookscore.py" --hook "one line"      # score a single hook
python3 "${CLAUDE_SKILL_DIR}/beats.py" script.txt --target 30     # timed beat sheet before you shoot
python3 "${CLAUDE_SKILL_DIR}/viralcheck.py" script.txt \
        --hook-score 86 --length 28.4 --niche "your niche"        # viral factor scores + posting window
```

The scripts sit in this skill's folder, normally `~/.claude/skills/ig-reel/`.
Input and output files stay in the user's working folder.

---

## The goal before you write a single word

Every Reel produced by this skill must be built to do five things at once:

| driver | target | what it moves |
| --- | --- | --- |
| **Watch Rate** | ≥ 70 | Instagram's distribution. Low finish rate = buried. |
| **Saves** | ≥ 55 | Reach. Saves are the highest-weight signal in the algo. |
| **Shares** | ≥ 55 | New followers. Every share is a cold introduction. |
| **Comments** | ≥ 40 | Engagement rate, which keeps the algo showing it. |
| **Follows** | ≥ 60 | Growth. The reel has to give someone a reason to want more. |
| **Viral Index** | ≥ 65 | The weighted composite. Under 50 = do not film it yet. |

`viralcheck.py` measures all of these. Run it after `beats.py`. If the Viral
Index is below 65, fix the weakest driver and re-run. Never show the user a
script with a Viral Index below 50 — the structure is working against them
before the camera turns on.

---

## Step 0: Trend research (before you write anything)

This step is not optional. A script written without knowing what is working in
the niche right now is a script written against evidence.

**Check the swipe file first.** If `~/.claude/instagram/swipe.md` exists and
was written in the last 14 days, read it. It already has the top formulas and
structures for this niche. Skip to Step 1.

**If swipe.md is missing or stale**, run a quick inline research pass — 10
minutes, 4 to 6 accounts, not a full `/ig-viral` audit:

1. Open the browser the user is logged into Instagram with.
2. Search for 3 to 5 accounts in the same niche, within roughly 10x of the
   user's own follower count. Direct competitors plus one adjacent niche.
3. For each account, scan the last 15 reels. Note the view counts.
4. Find the 3 highest outlier performers (views versus that account's typical
   count). Read the hook, the structure, and the length.
5. Record: which hook formula, what structure, what CTA, how long.

**What you are looking for:**
- Which 2 hook formulas appear most in the top-performing reels this month?
- What length is working (under 30s? 30–45s?)
- What CTA is converting (comment keyword, save it, follow for more)?
- What subject matter is over-performing?

Write a one-paragraph niche brief at the top of the script output:

```
NICHE BRIEF  (quick research, {date})
Top formula:    #3 Nobody Tells You  (appeared in 3 of 5 outliers)
Second formula: #5 Time Collapse
Length sweet spot: 20–30s
CTA working:    comment keyword
Hot topic:      [the specific thing blowing up right now]
```

If the browser is not available or the user is working offline, say so in one
line and proceed to Step 1 from defaults. Do not pretend to have researched.

---

## Music accounts

If `voice.md` says `Account type: music`, read `../ig-music/SKILL.md` first.
In short:
- Take hooks from `../ig-music/music-hooks.json` (#27 to #35) before the core 26.
- Write a `first_frame` line for each hook.
- Score with `hookscore.py --music`.
- Put the artist's own song under the reel, cued to its best two seconds.
- Talk-to-camera comedy gets a text card at frame 1 and ends on the song with its title on screen.
- If you edit the video, the UMB logo goes in the footer, bottom middle, on every frame: run `../ig-music/brand/add_logo.py` as the last step (see "The UMB logo on every video" in `../ig-music/SKILL.md`).

## Before you write

1. Read `~/.claude/instagram/voice.md` if it exists. That is the user's voice
   profile: how they talk on camera, what they never say, who they are talking
   to. If it does not exist, ask for **three of their own reels**, transcribe or
   read them, infer the voice, and write the file. A script in the wrong voice
   is unusable, because they have to say it out loud.
2. Read `hooks.json` in this folder. 26 formulas, each with a template, a filled
   example, the on-screen version, what it is for, and how it gets ruined.
   Prioritise the formulas that the niche brief identified as working right now.
3. If the idea is thin, do not pad it. Ask one batched question: what happened,
   to whom, and what did it cost or return. A Reel needs one specific true
   thing. Get it before writing.
4. If `~/.claude/instagram/swipe.md` exists, read it. `/ig-viral` writes that
   file, and it is the user's own evidence about which formulas are working in
   their niche right now. It beats the defaults in this file.

---

## The shape

A Reel is decided in the first two seconds and kept by the next five.

```
0:00 - 0:02   HOOK        the claim. Spoken line and on-screen line, written
                          separately. Motion in the first frame, not a static face.
0:02 - 0:07   THE STAKE   why this matters to the person watching. One line.
0:07 - ...    THE BODY    one idea per beat, and the frame changes every beat.
BY HALFWAY    THE PAYOFF  deliver what the hook promised before the halfway mark,
                          or the retention the hook bought gets handed back.
LAST 3s       THE ASK     one ask, and only one.
LAST LINE     THE LOOP    echo one word from the hook so the replay lands clean.
```

Length: 15 to 45 seconds is the working range. Under 30 seconds gives the
highest watch-through rate. Reels run to 3 minutes and almost nobody should
use it. Under 7 seconds the loop counts inflate and nothing else does.

---

## Viral factors to build into every script

Before you finalise the script, check that it contains at least one trigger per
driver. If a driver has nothing, add it — do not wait for the viralcheck to
flag it.

**Watch Rate** (finish the video)
- Length under 30 seconds
- Strong hook (scored ≥ 70)
- Payoff before the halfway mark
- Last line echoes a word from the hook (loop)

**Saves** (bookmark it, come back later)
- Numbered steps or a list (even a 3-item list)
- A template, cheat sheet, script, or formula someone can steal
- Specific, actionable information they cannot hold in their head
- A "steal this" or "save this" call-out anywhere in the script

**Shares** (send it to someone)
- One surprising stat or counterintuitive fact
- A relatable frustration ("you're not alone if...")
- A contrarian claim or negation ("stop doing X")
- Something that makes someone think "I need to send this to [person]"

**Comments** (react to it)
- At least one question, OR
- A keyword comment CTA ("comment TEMPLATE and I'll send it"), OR
- A debate frame (vs., "which one are you?", "unpopular opinion")
- The question does not have to be in the hook — it can be the last line

**Follows** (want more)
- A clear personal POV, not just information
- A credibility signal (years of experience, a result, a number)
- A series or continuation hook ("part 2 covers...", "follow for the next one")
- Niche-specific vocabulary that signals expertise without sounding like a CV

---

## The loop

**1. Apply the niche brief.** Use one of the top two formulas identified in
Step 0. If both fit the idea, pick the one with the higher recent outlier
multiple. If neither fits the idea, say why and use the best formula from
`hooks.json` instead.

**2. Pick three hooks, not one.** Write the spoken line plus the on-screen line
for each. Different formulas, not three rewrites of one.

**3. Score them.** Run `hookscore.py`. If the top score is under 50, you do
not have the hook yet.

**4. Write the script** on the winning hook. Plain spoken language, the way the
user actually talks. Contractions. Short lines. No sentence they would have to
rehearse.

**5. Time it.** Run `beats.py script.txt --target {length}`. Fix every flag: a
hook past 3 seconds, any beat over 4 seconds, a run of abstract beats, no
loop. Re-run until it is clean.

**6. Humanize it.** Run the script through `/ig-human` before showing it. A
written-sounding line is obvious the moment someone says it out loud.

**7. Run viralcheck.** Run `viralcheck.py script.txt --hook-score {score}
--length {seconds} --niche "{niche}"`. If the Viral Index is below 65:
- Read the weakest driver and the fix printed by the script.
- Revise the script to address it.
- Re-run viralcheck.
- Keep iterating until Viral Index ≥ 65.
If the index cannot reach 65 without changing the core idea, say so and explain
exactly which driver is the ceiling and what trade-off would fix it.

**8. Generate the caption and hashtags.** Run `/ig-caption` on the winning
script, or generate the caption inline here using the ig-caption rules. Do not
make the user ask for the caption separately — it comes with the script.
Five hashtags, specific to the niche and the topic of this reel, never generic.
(`#viral`, `#fyp`, `#explorepage` are dead weight — do not use them.)

**9. Trigger the edit plan.** After the script is locked, run `/ig-edit` to
produce the cut-by-cut edit plan, archetype selection, and filming notes. If
the user is working in a single session, produce the edit plan inline — do not
make them invoke it separately. The edit plan goes below the REEL READY block.
The script and the edit are one deliverable.

**10. Print the full block.** Everything the user needs to film and post, in
one place.

---

## On-screen text is a separate script

Write it separately, every time. It is read before it is heard.

- **Six words or fewer per card.** It is being read at arm's length by someone
  who is not listening yet.
- **The hook card is up at frame 1**, not after a beat of silence.
- **Keep it inside the safe zone.** On a 1080x1920 frame, nothing above y=230
  or below y=1440, and keep the right 230 pixels clear. The interface sits on
  top of everything outside that box.
- **Never put the hook where the caption sits.** That is the bottom of the
  frame and it is covered.
- **Burn in captions for the body.** Most people watch muted first.

---

## Rules that make the difference

- **One idea per Reel.** If the script has two, you have two Reels. Say so.
- **Numbers over adjectives.** "4,200 dollars" beats "a lot". If the user has
  not given a number, ask for one rather than writing around the hole.
- **Cut the intro.** No greeting, no "in this video", no name, no logo sting.
- **Change the frame every beat.** A static shot for 8 seconds is where people
  leave.
- **One ask at the end.** Comment a keyword, save it, or follow. One.
- **Never fabricate.** No invented metrics, clients, revenue or outcomes under
  the user's name. Leave `{{your number}}` and flag it.
- **Do not write a script around a trending audio the user cannot use.**

---

## The full output block

Print everything in one block, in this order. The user should be able to copy
it straight to their notes app and film without asking anything else.

```
NICHE BRIEF  (or "read from swipe.md, {date}")
  top formula: #3  ·  second: #5  ·  sweet spot: 22–28s  ·  hot CTA: keyword comment

HOOKS  (scored)
  86  STRONG  #3  Nobody Tells You   "..."   on screen: "..."
  71  STRONG  #5  Time Collapse      "..."   on screen: "..."
  54  OK      #9  The Steal          "..."   on screen: "..."

SCRIPT  (shooting hook #3)
  [fenced block, plain spoken language]

ON-SCREEN TEXT
  0:00  [card 1 — 6 words or fewer]
  0:02  [card 2]
  ...

BEAT SHEET
  [output of beats.py]

VIRAL CHECK
  watch rate   [score]  ([length]s, [loop status], hook [score])
  saves        [score]  ([what triggered it])
  shares       [score]  ([what triggered it])
  comments     [score]  ([what triggered it])
  follows      [score]  ([what triggered it])
  viral index  [score]  [tier emoji] [tier label]

BEST TIME TO POST
  [day 1]  [window]  ([reason])
  [day 2]  [window]  ([reason])
  [day 3]  [window]  ([reason])
  Avoid: [what to avoid]
  All times are your audience's local time.

CAPTION
  [full ready-to-paste caption, 125-character first line, body, single ask]

HASHTAGS
  #[niche-specific 1] #[niche-specific 2] #[niche-specific 3] #[topic 4] #[topic 5]

REEL READY
  hook:         #3 Nobody Tells You, scored 86 STRONG
  trend match:  top formula in niche this month (#3 × 3 outlier accounts)
  length:       28.4s across 9 beats at 165 wpm
  on-screen:    6 cards
  humanizer:    4 artefacts stripped, human score 81 PASS
  viral index:  74  🟢 HIGH PERFORMER
  post window:  Tuesday or Wednesday, 7:00pm–9:00pm (audience local time)
  caption:      ready above
  hashtags:     5 (niche-specific)

Reply "yes" to log it, or tell me what to change.
```

**7. Never publish.** This skill produces a script. The user shoots it and
posts it. On "yes", append to `~/.claude/instagram/log.md` with the date, the
hook formula used, the first line, and the Viral Index, so `/ig-audit` has a
history later.

---

## Example

```
/ig-reel we cut proposal time from 5 hours to 20 minutes with one template
```

```
NICHE BRIEF  (quick research, Dec 30)
  top formula: #5 Time Collapse (x3 in top outliers)  ·  second: #9 The Steal
  sweet spot: 22–30s  ·  hot CTA: keyword comment  ·  hot topic: AI proposal tools

HOOKS  (scored)
  86  STRONG  #5  Time Collapse   "Proposals used to take me five hours. Twenty minutes now."
                                  on screen: 5 HOURS → 20 MIN
  71  STRONG  #1  Cost Confession "I billed four hours a week for formatting. For two years."
                                  on screen: 2 YEARS WASTED
  54  OK      #9  The Steal       "Steal the proposal template that did it."
                                  on screen: STEAL THIS

SCRIPT  (shooting #5)
  "Proposals used to take me five hours.
  Twenty minutes now.
  Here is the one template that did it.
  First: the problem block. One paragraph, their words, not yours.
  Second: the scope block. Three bullet points, no more.
  Third: the number, on its own line, with nothing around it.
  Steal this template — link in bio.
  If you are still writing proposals from scratch, comment TEMPLATE below."

VIRAL CHECK
  watch rate   88   (26s ideal length, hook 86 STRONG, loop detected)
  saves        75   (save-trigger word, numbered steps, free resource offer)
  shares       45   (contrarian stance, no stat)
  comments     55   (keyword comment CTA)
  follows      50   (personal result, how-to signal)
  viral index  65   🟢 HIGH PERFORMER

BEST TIME TO POST
  Tuesday    7:00pm – 9:00pm   peak evening scroll, highest save rate of the week
  Wednesday  7:00pm – 9:00pm   mid-week engagement high
  Thursday   6:30pm – 8:30pm   pre-weekend browsing starts, share rate rises
  Avoid: Saturday before noon. Sunday all day.
  All times are your audience's local time.

CAPTION
  Stop writing proposals from scratch.
  
  One template cut my proposal time from 5 hours to 20 minutes.
  It has three blocks: a problem paragraph in the client's words, a three-line
  scope, and the number on its own line.
  
  That last one is the one everyone skips. The number buried in a paragraph
  reads differently from a number alone on a page. Test it once and you will
  never go back.
  
  Comment TEMPLATE below and I'll send it straight to your DMs.

HASHTAGS
  #proposalwriting #freelancetips #agencylife #clientproposals #businesstemplates

REEL READY
  hook:         #5 Time Collapse, scored 86 STRONG
  trend match:  top formula in niche this month (#5 × 3 outlier accounts)
  length:       26s across 8 beats at 165 wpm
  on-screen:    5 cards
  humanizer:    run before filming
  viral index:  65  🟢 HIGH PERFORMER
  post window:  Tuesday or Wednesday, 7:00pm–9:00pm (audience local time)
  caption:      ready above
  hashtags:     5 (niche-specific)
  edit plan:    run /ig-edit or see below for full cut-by-cut brief
```
