---
name: ig-music
description: >-
  The music layer for the Instagram pack. Changes how the other ig- skills work
  for a music artist or producer: reels built on their own songs, talk-to-camera
  comedy and studio split-screens, nine music hook formulas (#27 to #35),
  captions and stories that send people to Spotify, a release-rotation week and
  an artist profile rubric, and the UMB logo in the footer of every video it
  edits. Use when voice.md says the account is a music
  account, or when the user is an artist, producer or DJ and asks for a reel,
  plan, caption, story, profile fix or "what's working in Amapiano / my genre".
---

# ig-music: the music layer

The other twelve skills were written for a creator who sells a service: the
hook is a spoken claim, proof is a client number, the ask is a call. A music
account works differently. The hook is a face, a sound and one line of text
firing together; proof is people using your sound; the ask is a follow and
a stream. This skill does not replace the others. It tells them what to do
differently, and every core skill checks for it.

It applies when `~/.claude/instagram/voice.md` has `Account type: music` (see
`templates/voice-music.md`), or when the user says they are an artist,
producer or DJ. If neither is true, ignore this skill.

## The files here

```
music-hooks.json   formulas #27 to #35, same shape as ig-reel/hooks.json plus
                   first_frame and evidence
lexicon.json       song titles, scene words, places, local words, comedy
                   tension. Used by hookscore.py --music and swipe.py --music.
                   Add every new song title to "songs".
rubric-artist.json the ig-profile rubric for an artist (100 points)
brand/             the UMB logo: umb_logo.png (original), umb_logo_white.png
                   (the footer version) and add_logo.py, which puts it on a video
```

```bash
python3 "${CLAUDE_SKILL_DIR}/../ig-reel/hookscore.py" hooks.txt --music
python3 "${CLAUDE_SKILL_DIR}/../ig-viral/swipe.py" captured.tsv --music --out ~/.claude/instagram/swipe.md
```

Without `--music`, both scripts behave exactly as before.

## What the evidence says (Amapiano, read 16 Dec 2026)

13 outlier reels from 10 accounts between 55 and 4M followers, ranked by how
far each beat its own account's median. Before this layer the pack named 0 of
the 13 hooks; with `--music` it names 11. Re-run `/ig-viral` monthly and
update this section with what you find.

| what won | best multiple | formula |
| --- | --- | --- |
| Face on top, FL Studio underneath, the song playing | 24.4x, 18.6x, 9.3x | #27, #30 |
| A POV skit about a situation everyone in the scene knows | 14.9x (327K, 1,292 shares) | #28 |
| The same unreleased song posted again and again with the drop date | 18.6x, 12.6x, 7.1x, 3.1x | #32 |
| A type of person in the scene, acted out | 3.2x | #29 |

And the losers:

- **"How I make my beats on FL Studio"**, with no specific element: 0.3x.
- **"Behind the beat"**, with nothing named: 0.1x.
- **A talk-to-camera reel with no text on screen and no song under it**: 0.2x.

So the specific thing on screen matters more than the format.

Two honest limits. First, `hookscore.py` does not predict music reels even in
music mode: in this sample the top third scored 45 and the bottom third 55.
Use it to catch dead hooks (a greeting, a preamble, nothing named), never to
choose between two good ones. Second, view counts from the reels grid do not
show audio uses. When a reel is clearly a song moment, open it and note how
many reels use the sound; that number is worth more than its views.

## How each core skill changes

**`/ig-reel`**
- Pick hooks from `music-hooks.json` first, the core 26 second.
- Write three lines for each hook:
  - `first_frame`: what the camera shows at 0:00.
  - The spoken line, if anyone speaks.
  - The on-screen card.
- Score the spoken or on-screen line with `--music`.
- **Audio:** the artist's own released song under every reel, cued to its best two seconds at 0:00. The core rule against building a reel around trending audio still holds, and here it gets stricter: borrow a trending format, never a trending sound.
- **Talk-to-camera comedy (#34):** the confession, a text card at frame 1 because most people watch muted, and the song taking over for the last 3 to 5 seconds with its title on screen. A funny reel with no song gets followers who never hear the music.
- `beats.py` still applies. For a song moment, the beats are bars, not sentences: mark the drop.

**`/ig-viral`**
- Accounts:
  - 4 direct: same genre, similar size or a bit ahead.
  - 4 adjacent: scene comedy pages, dancers and DJs who use the genre.
  - 2 to 4 outsized: the genre's stars, for format only.
- Capture `audio` (own song, someone else's song, or talking) and `format` (split-screen, skit, performance, dance, talk-to-camera) in the notes for each reel.
- Run `swipe.py --music`.
- When writing the three new scripts, at least one uses the artist's own song and at least one is a format the artist has never posted.

**`/ig-plan`**: replace the Proof / Teach / Opinion / Story / Offer mix with this one, four or five reels a week:

| type | share | job |
| --- | --- | --- |
| **Skit** (#28, #29, #34) | 2 per week | Reach. Comedy travels; the song plays under the last seconds. |
| **Song moment** (#35, #27) | 1 to 2 per week | The best eight bars of one song, with a face or a dance and one flex line. |
| **Studio** (#27, #30, #33) | 1 per week | Proof it is yours: the DAW, the keys, a soundcheck of the next one. |
| **Collab** | 1 per fortnight | A collab post with another artist or dancer. It lands on both grids. |
| **Drop** (#32) | only around a release | The two weeks before a release, every reel carries the date. |

- **Rotation:** each week has a **focus song**, taken in turn from the catalogue in voice.md. Every reel that week uses it, and the next week moves to the next song. Log which song went where, so `/ig-audit` can tell which song pulls.
- **Engagement list:** 5 genre accounts to comment on early, 3 peers the same size to collab with, 2 DJs, dancers or playlist pages who could play or use the song.

**`/ig-caption`**: it is always Job A for a song reel, because the video carries the hook.
- **Line one:** one real sentence in the artist's voice, mixing English and the home language the way they talk. Never a bare hashtag wall.
- **Line two:** the song name, so people can find it on Spotify.
- **The ask:** one of "follow for the next one", "the full song is on Spotify, link in bio" or a keyword comment.
- **Tags:** three to five tags, e.g. genre, scene and the song name. Never #fyp, #explorepage or #reelz: they describe nothing.

**`/ig-story`**
- During a release, the daily sequence runs off the release:
  - countdown sticker
  - studio snippet
  - poll between two hooks of the song
  - link sticker to the pre-save or the Spotify page
- Off-release, use the question box ("what should the next one sound like?") and reshare every reel someone made with the sound. That reshare is the thank-you that makes the next person use it.

**`/ig-profile`**: score against `rubric-artist.json`, not the default rubric. The pinned three become the best song moment, the best skit and the studio proof. Highlights are songs and moments, not services.

**`/ig-edit`**: the song goes on in Instagram's music picker, so the edit is
exported silent and cut on the song's beat. The UMB logo goes in the footer as
the last step (see "The UMB logo on every video" below).

**`/ig-human`** works as is.
- The slop lexicon is English, so isiZulu and slang pass through untouched. Do not "correct" them.
- `detect.py` will read a mixed-language line as unusual vocabulary. Trust the artist's own phrasing over the VOICE score.

## The UMB logo on every video

Every video this pack edits for Black Element carries the UMB (Unique Boy
Music) logo, so viewers learn to recognise his visuals. No exceptions: reels,
recuts, repurposed clips, story videos.

- **Where:** the footer, bottom middle of the frame, on every frame from the
  first to the last.
- **Which file:** `brand/umb_logo_white.png`, the logo in white with a soft
  shadow. The original in `brand/umb_logo.png` is black, and black disappears
  over the dark chair, desk and speakers at the bottom of the studio shots.
  Use the black one only if the user asks for it.
- **Size and position:** about 15% of the frame wide, bottom edge about 3% of
  the frame height above the bottom. On a 1080x1920 reel that is 158x118 with
  its bottom at y=1860.
- **How:** add it as the last step, after the edit is final and before export:

  ```bash
  python3 "${CLAUDE_SKILL_DIR}/brand/add_logo.py" edit.mp4 final.mp4
  ```

  The script scales the logo to the video's width and copies the audio as it
  is. Never stamp it twice: if a video needs changes after the logo went on,
  re-export the clean edit and add the logo again.
- **Keep text clear of it:** on-screen text cards stay above y=1440 on a
  1920-tall frame, so the logo never sits under a caption card.
- **Tell the user once** that Instagram lays the username, caption and song
  name over the bottom of a reel, so in the feed the footer logo sits partly
  under that text. It shows in full when paused, full screen and in the grid.

The same edits are exported **silent** unless the user asks otherwise: they
add the song from Instagram's music picker so the "Black Element · Song"
label is tappable. Give them the start time in the song that the cuts were
timed to.

If the logo file is missing, ask for it before exporting; never export a
Black Element video without it.

## Never

- Never use another artist's song, stems or vocals in a script for this account, and never imply a collab, feature or booking that has not happened.
- Never invent stream counts, chart positions or sold-out claims. If proof is needed and missing, write `{{your number}}`.
- Never punch down at a real named person in a skit. Tease the type, not the person.
- Never post, follow, like, comment or DM. Like the rest of the pack, this skill writes and the artist posts.
