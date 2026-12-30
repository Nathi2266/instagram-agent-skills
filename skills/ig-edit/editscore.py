#!/usr/bin/env python3
"""
editscore.py  -  score a Reel edit plan on six dimensions and flag what to fix.

An edit plan is a structured description of every cut, text card, and audio
cue before you open the editor. This script reads that plan and scores it
against the patterns that high-performing Instagram Reels share.

--- Edit plan format ---

One entry per line:
  TIMESTAMP | TYPE | DESCRIPTION

  Timestamp:   M:SS or SS in seconds  (0:04 or 4)
  Type:        see TYPE LIST below
  Description: free text — what is on screen, what is said, what plays

Lines that start with # are comments. Blank lines are ignored.
Timestamp is optional; if omitted, entries are treated as sequential.

Type list (case-insensitive, partial match allowed):
  HOOK       The opening shot — must be first
  JUMP       Jump cut to same subject, different angle or crop
  BROLL      B-roll: screen recording, hands, product, props, environment
  FACECAM    Straight face-cam shot (no jump, no zoom)
  TEXT       Text card or text overlay
  SFX        Sound effect
  MUSIC      Background music cue
  CTA        The call to action section
  LOOP       The closing frame designed to loop back to HOOK
  PAUSE      A deliberate hold or freeze frame
  REACTION   Reaction face insert (Reaction Sandwich technique)
  SCREEN     Equivalent to BROLL — screen recording specifically

--- Example edit plan ---

  # Proposal template reel — 26s target
  0:00 | HOOK    | face cam zoom-in, text card "5 HOURS → 20 MIN" | hook line
  0:02 | BROLL   | screen recording — blank proposal template     |
  0:04 | JUMP    | same angle, tighter crop                       | here is block one
  0:07 | TEXT    | card "THE THREE BLOCKS"                        |
  0:09 | BROLL   | screen recording — filled problem block        | block one complete
  0:13 | JUMP    | face cam + text "SCOPE: 3 BULLETS"             | block two
  0:17 | BROLL   | screen recording — scope section               | three bullets only
  0:21 | CTA     | face cam, text "COMMENT TEMPLATE"              | comment TEMPLATE
  0:24 | LOOP    | freeze frame matching 0:00                     |

--- Usage ---
  python3 editscore.py editplan.txt
  python3 editscore.py editplan.txt --length 26
  python3 editscore.py editplan.txt --niche B2B
  python3 editscore.py editplan.txt --json
  pbpaste | python3 editscore.py -
"""

import argparse
import json
import re
import sys

# ---------------------------------------------------------------------------
# Constants and type registry
# ---------------------------------------------------------------------------

VISUAL_TYPES = {"HOOK", "JUMP", "BROLL", "FACECAM", "SCREEN", "REACTION", "CTA", "PAUSE"}
BROLL_TYPES  = {"BROLL", "SCREEN"}
TEXT_TYPES   = {"TEXT"}
AUDIO_TYPES  = {"SFX", "MUSIC"}
CTA_TYPES    = {"CTA"}
LOOP_TYPES   = {"LOOP"}

# Map partial input to canonical type
TYPE_MAP = {
    "HOOK":     "HOOK",
    "JUMP":     "JUMP",
    "BROL":     "BROLL",
    "BROLL":    "BROLL",
    "FACECAM":  "FACECAM",
    "FACE":     "FACECAM",
    "TEXT":     "TEXT",
    "SFX":      "SFX",
    "SOUND":    "SFX",
    "MUSIC":    "MUSIC",
    "AUDIO":    "MUSIC",
    "CTA":      "CTA",
    "LOOP":     "LOOP",
    "PAUSE":    "PAUSE",
    "FREEZE":   "PAUSE",
    "REACTION": "REACTION",
    "REACT":    "REACTION",
    "SCREEN":   "SCREEN",
}

MOTION_WORDS = re.compile(
    r"\b(?:zoom|pan|tilt|move|walk|type|typing|hands|kinetic|reveal|pull|push|"
    r"track|dolly|handheld|shake|drift|fly|spin|rotate)\b", re.I)

ANNOTATION_WORDS = re.compile(
    r"\b(?:text card|card|text|title|label|overlay|caption|annotation|"
    r"circle|arrow|underline|highlight|callout|badge)\b", re.I)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_timestamp(ts_str):
    """'0:04' -> 4.0, '1:30' -> 90.0, '4' or '4s' -> 4.0.  Returns None on failure."""
    ts_str = ts_str.strip().rstrip("s")
    if not ts_str:
        return None
    try:
        if ":" in ts_str:
            parts = ts_str.split(":", 1)
            return float(parts[0]) * 60 + float(parts[1])
        return float(ts_str)
    except ValueError:
        return None


def canonicalize_type(raw):
    """Return the canonical type string or None if unrecognised."""
    key = raw.upper().strip().rstrip("S")   # BROLLS -> BROLL
    if key in TYPE_MAP:
        return TYPE_MAP[key]
    for prefix, canon in TYPE_MAP.items():
        if key.startswith(prefix):
            return canon
    return None


def parse_plan(raw):
    """Parse an edit plan text. Returns list of dicts with keys: ts, type, desc."""
    entries = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # Try pipe-separated: TIMESTAMP | TYPE | DESCRIPTION
        if "|" in line:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 2:
                ts   = parse_timestamp(parts[0])
                ctype = canonicalize_type(parts[1]) if len(parts) > 1 else None
                desc  = parts[2] if len(parts) > 2 else ""
                # If first part is not a timestamp, maybe it is the type
                if ts is None and ctype is None:
                    ctype = canonicalize_type(parts[0])
                    desc  = parts[1] if len(parts) > 1 else ""
                if ctype:
                    entries.append({"ts": ts, "type": ctype, "desc": desc})
                    continue
        # Try space-separated: TYPE description
        tokens = line.split(None, 1)
        if tokens:
            ctype = canonicalize_type(tokens[0])
            if ctype:
                entries.append({"ts": None, "type": ctype, "desc": tokens[1] if len(tokens) > 1 else ""})
    return entries


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def clamp(n):
    return max(0, min(100, n))


def infer_duration(entries, length_arg):
    """Return best-guess total duration in seconds."""
    if length_arg:
        return float(length_arg)
    timestamps = [e["ts"] for e in entries if e["ts"] is not None]
    if timestamps:
        return max(timestamps) + 2.0   # +2s for the last clip
    # Fallback: estimate from visual cut count at ~2s each
    visual = [e for e in entries if e["type"] in VISUAL_TYPES]
    return max(10.0, len(visual) * 2.5)


def bar(score, width=20):
    filled = round(score / 100 * width)
    return "\u2588" * filled + "\u2591" * (width - filled)


# ---------------------------------------------------------------------------
# Scoring functions
# ---------------------------------------------------------------------------

def score_pacing(entries, duration):
    """
    Visual cuts per second vs. the benchmark of 1 cut every 1.5-3 seconds.
    Too slow = boring. Too fast = disorienting.
    """
    visual_cuts = [e for e in entries if e["type"] in VISUAL_TYPES]
    n = len(visual_cuts)
    if duration <= 0:
        return 50, ["cannot calculate — duration unknown"], n, duration

    cps = n / duration               # cuts per second
    spc = duration / n if n else 999  # seconds per cut

    if 1.5 <= spc <= 3.0:
        score = 100
        label = f"{spc:.1f}s per cut — ideal pacing window"
    elif 1.0 <= spc < 1.5:
        score = 85
        label = f"{spc:.1f}s per cut — slightly fast but energetic"
    elif 3.0 < spc <= 4.5:
        score = 75
        label = f"{spc:.1f}s per cut — slightly slow; add one BROLL or JUMP"
    elif 0.5 <= spc < 1.0:
        score = 55
        label = f"{spc:.1f}s per cut — very fast; viewer may lose orientation"
    elif 4.5 < spc <= 7.0:
        score = 50
        label = f"{spc:.1f}s per cut — slow; each beat needs motion or new text to hold attention"
    else:
        score = max(10, 50 - int(spc - 7) * 5)
        label = f"{spc:.1f}s per cut — static; most viewers will leave"

    return clamp(score), [label, f"{n} visual cuts across {duration:.0f}s"], n, duration


def score_hook_energy(entries):
    """
    How much attention does the first 5 seconds grab?
    """
    score = 0
    reasons = []

    if not entries:
        return 0, ["no entries parsed"]

    first = entries[0]

    # Is the first entry a HOOK type?
    if first["type"] == "HOOK":
        score += 30
        reasons.append("first entry is HOOK type (+30)")
    else:
        reasons.append(f"first entry is {first['type']}, not HOOK — open with HOOK for maximum attention")

    # Does the first description mention a text card?
    if ANNOTATION_WORDS.search(first["desc"]):
        score += 20
        reasons.append("text card or annotation in hook frame (+20)")
    else:
        reasons.append("no text card in hook frame — add one (zero-second text bomb)")

    # Does the first entry have motion?
    if MOTION_WORDS.search(first["desc"]):
        score += 20
        reasons.append("motion in first frame (+20)")
    else:
        reasons.append("no motion described in first frame — static hook loses the thumb")

    # Is there a BROLL or SCREEN entry within the first 3 entries?
    early = [e for e in entries[:4] if e["type"] in BROLL_TYPES | {"SCREEN"}]
    if early:
        score += 15
        reasons.append("B-roll or screen recording in first 4 entries — evidence early (+15)")
    else:
        reasons.append("no B-roll in first 4 entries — show evidence within 8 seconds")

    # Is there a TEXT entry in the first 3 entries?
    early_text = [e for e in entries[:3] if e["type"] in TEXT_TYPES]
    if early_text:
        score += 15
        reasons.append("text overlay in first 3 entries (+15)")

    return clamp(score), reasons


def score_visual_variety(entries):
    """
    Percentage of visual cuts that are NOT plain face cam.
    Face cam only = talking head. Variety = more shareable.
    """
    visual = [e for e in entries if e["type"] in VISUAL_TYPES]
    if not visual:
        return 20, ["no visual cuts found"]

    non_facecam = [e for e in visual
                   if e["type"] not in {"FACECAM"} and e["type"] not in {"PAUSE"}]
    pct = len(non_facecam) / len(visual) * 100

    if pct >= 50:
        score = 100
        label = f"{pct:.0f}% non-face-cam cuts — strong visual variety"
    elif pct >= 35:
        score = 80
        label = f"{pct:.0f}% non-face-cam cuts — good, aim for 50%+"
    elif pct >= 20:
        score = 55
        label = f"{pct:.0f}% non-face-cam cuts — heavy face cam; add BROLL or SCREEN entries"
    else:
        score = 25
        label = f"{pct:.0f}% non-face-cam cuts — almost all talking head; will not hold attention"

    broll_count = len([e for e in entries if e["type"] in BROLL_TYPES | {"SCREEN"}])
    return clamp(score), [label, f"{broll_count} B-roll/screen entries total"]


def score_text_density(entries, duration):
    """
    Text cards per 10 seconds. Target is 1.5–3 per 10s.
    Too few = no on-screen reading for silent viewers.
    """
    text_entries = [e for e in entries if e["type"] in TEXT_TYPES]
    n = len(text_entries)
    if duration <= 0:
        return 50, ["cannot calculate — duration unknown"]

    per10 = n / duration * 10

    if 1.5 <= per10 <= 3.5:
        score = 100
        label = f"{per10:.1f} text cards per 10s — ideal for silent viewers"
    elif 1.0 <= per10 < 1.5:
        score = 75
        label = f"{per10:.1f} text cards per 10s — slightly sparse; muted viewers may disengage"
    elif 3.5 < per10 <= 5.0:
        score = 75
        label = f"{per10:.1f} text cards per 10s — slightly dense; keep each card under 6 words"
    elif per10 < 1.0:
        score = 35
        label = f"{per10:.1f} text cards per 10s — too few; 85% of viewers watch muted first"
    else:
        score = 50
        label = f"{per10:.1f} text cards per 10s — too dense; competing with the audio"

    # Also check: is there a text entry in the HOOK section?
    hook_text = any(e["type"] in TEXT_TYPES | {"HOOK"}
                    and ANNOTATION_WORDS.search(e.get("desc", ""))
                    for e in entries[:2])
    reasons = [label, f"{n} TEXT entries in {duration:.0f}s total"]
    if not hook_text:
        reasons.append("no text in hook section — zero-second text bomb is the highest-ROI edit")
    return clamp(score), reasons


def score_audio_design(entries):
    """
    Presence of SFX and MUSIC entries, and variety.
    """
    sfx    = [e for e in entries if e["type"] == "SFX"]
    music  = [e for e in entries if e["type"] == "MUSIC"]
    n_sfx  = len(sfx)
    has_music = bool(music)
    has_silence = any(
        re.search(r"\b(?:silence|drop|mute|quiet|pause audio)\b", e["desc"], re.I)
        for e in sfx + music
    )

    score = 20   # baseline
    reasons = []

    if n_sfx >= 3:
        score += 35
        reasons.append(f"{n_sfx} SFX entries — good rhythmic audio design (+35)")
    elif n_sfx >= 1:
        score += 20
        reasons.append(f"{n_sfx} SFX entry/entries — start; add SFX on every hard cut")
    else:
        reasons.append("no SFX entries — add a snap or whoosh on each jump cut")

    if has_music:
        score += 25
        reasons.append("MUSIC entry present — background music adds energy (+25)")
    else:
        reasons.append("no MUSIC entry — background music (even at 15% volume) lifts the edit")

    if has_silence:
        score += 20
        reasons.append("silence / audio drop noted — the most underused technique (+20)")

    return clamp(score), reasons


def score_loop_quality(entries, duration):
    """
    Does the edit end with a LOOP entry near the last 20% of the video?
    """
    loop_entries = [e for e in entries if e["type"] in LOOP_TYPES]
    has_loop = bool(loop_entries)

    if not has_loop:
        # Weak check: does the CTA or last entry reference the hook word?
        last_desc = entries[-1]["desc"].lower() if entries else ""
        first_desc = entries[0]["desc"].lower() if entries else ""
        common = set(re.findall(r"\b\w{4,}\b", last_desc)) & set(re.findall(r"\b\w{4,}\b", first_desc))
        if common:
            return 50, [
                f"no LOOP entry, but last line shares words with hook ({', '.join(list(common)[:3])}) — partial loop",
                "add an explicit LOOP entry for full replay benefit"
            ]
        return 10, [
            "no LOOP entry and no shared words between first and last entry",
            "add LOOP: freeze the last frame to match the first shot — replays are free reach"
        ]

    # Is the loop in the last 20% of the video?
    loop = loop_entries[-1]
    if loop["ts"] is not None and duration > 0:
        pct = loop["ts"] / duration
        if pct >= 0.75:
            return 100, [
                f"LOOP entry at {loop['ts']:.0f}s ({pct*100:.0f}% of duration) — optimal position",
                "every replay plays the full reel"
            ]
        else:
            return 65, [
                f"LOOP entry at {loop['ts']:.0f}s — earlier than ideal; move to last 20% of video"
            ]

    return 80, ["LOOP entry present — confirm it matches the opening shot visually"]


# ---------------------------------------------------------------------------
# Tier and driver fix hints
# ---------------------------------------------------------------------------

TIER_LABELS = {
    (80, 101): ("🎬 CINEMATIC",   "Professional-grade edit structure. Film it."),
    (65,  80): ("🟢 SHARP",       "Strong edit with minor gaps. Address the weakest dimension before filming."),
    (45,  65): ("🟡 BASIC",       "Will get watched but not saved or shared. The edit is not adding to the script's work."),
    (0,   45): ("🔴 FLAT",        "The edit structure is working against you. Rethink before filming."),
}

DRIVER_FIXES = {
    "PACING":         "Add JUMP or BROLL entries so there is a visual change every 1.5–3 seconds.",
    "HOOK ENERGY":    "Open with HOOK type, add a text card to the description, and describe motion (zoom, pan, mid-action).",
    "VISUAL VARIETY": "Replace FACECAM entries with BROLL or SCREEN. Aim for at least 50% non-face-cam cuts.",
    "TEXT DENSITY":   "Add TEXT entries throughout. 1.5–3 cards per 10 seconds for silent viewers.",
    "AUDIO DESIGN":   "Add SFX on every jump cut. Add at least one MUSIC entry. Mark one PAUSE or silence moment.",
    "LOOP QUALITY":   "Add a LOOP entry near the end (last 20%). Describe it echoing the HOOK frame.",
}


def tier(score):
    for (lo, hi), (label, advice) in TIER_LABELS.items():
        if lo <= score < hi:
            return label, advice
    return "🔴 FLAT", "Rethink the edit structure."


# ---------------------------------------------------------------------------
# Main run
# ---------------------------------------------------------------------------

def run(raw, length=None, niche="consumer"):
    entries = parse_plan(raw)
    if not entries:
        return None

    duration = infer_duration(entries, length)

    pacing_s,   pacing_r,   cut_count, dur = score_pacing(entries, duration)
    hook_s,     hook_r                      = score_hook_energy(entries)
    variety_s,  variety_r                   = score_visual_variety(entries)
    text_s,     text_r                      = score_text_density(entries, duration)
    audio_s,    audio_r                     = score_audio_design(entries)
    loop_s,     loop_r                      = score_loop_quality(entries, duration)

    # Weighted composite
    ei = round(
        pacing_s   * 0.25 +
        hook_s     * 0.30 +
        variety_s  * 0.20 +
        text_s     * 0.10 +
        audio_s    * 0.10 +
        loop_s     * 0.05
    )
    tier_label, tier_advice = tier(ei)

    drivers = {
        "PACING":         pacing_s,
        "HOOK ENERGY":    hook_s,
        "VISUAL VARIETY": variety_s,
        "TEXT DENSITY":   text_s,
        "AUDIO DESIGN":   audio_s,
        "LOOP QUALITY":   loop_s,
    }
    weakest = min(drivers, key=drivers.get)

    return {
        "entries_parsed":  len(entries),
        "duration_s":      round(duration, 1),
        "cut_count":       cut_count,
        "scores": {
            "PACING":         pacing_s,
            "HOOK_ENERGY":    hook_s,
            "VISUAL_VARIETY": variety_s,
            "TEXT_DENSITY":   text_s,
            "AUDIO_DESIGN":   audio_s,
            "LOOP_QUALITY":   loop_s,
            "EDIT_INDEX":     ei,
        },
        "reasons": {
            "PACING":         pacing_r,
            "HOOK_ENERGY":    hook_r,
            "VISUAL_VARIETY": variety_r,
            "TEXT_DENSITY":   text_r,
            "AUDIO_DESIGN":   audio_r,
            "LOOP_QUALITY":   loop_r,
        },
        "tier":        tier_label,
        "advice":      tier_advice,
        "weakest":     weakest,
        "weakest_fix": DRIVER_FIXES[weakest],
    }


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def render(result, out=sys.stdout):
    s = result["scores"]

    print(f"\nEDIT SCORE  ·  {result['entries_parsed']} entries  ·  "
          f"{result['cut_count']} visual cuts  ·  ~{result['duration_s']:.0f}s", file=out)
    print("=" * 70, file=out)

    for key, label in [
        ("PACING",         "PACING       "),
        ("HOOK_ENERGY",    "HOOK ENERGY  "),
        ("VISUAL_VARIETY", "VISUAL VARIETY"),
        ("TEXT_DENSITY",   "TEXT DENSITY "),
        ("AUDIO_DESIGN",   "AUDIO DESIGN "),
        ("LOOP_QUALITY",   "LOOP QUALITY "),
    ]:
        score   = s[key]
        reasons = result["reasons"][key.replace("_", " ").strip().upper().replace(" ", "_")]
        flag    = "  !" if score < 45 else ""
        print(f"  {label:<15}  {bar(score)}  {score:>3}{flag}", file=out)
        for r in (reasons or [])[:2]:
            print(f"  {'':<15}  {r}", file=out)

    print("-" * 70, file=out)
    print(f"  {'EDIT INDEX':<15}  {bar(s['EDIT_INDEX'])}  {s['EDIT_INDEX']:>3}   {result['tier']}", file=out)
    print(f"\n  {result['advice']}", file=out)
    print(f"\n  Weakest dimension: {result['weakest']}", file=out)
    print(f"  Fix:  {result['weakest_fix']}\n", file=out)


def main():
    ap = argparse.ArgumentParser(
        description="Score a Reel edit plan on six dimensions.")
    ap.add_argument("input",   nargs="?", default="-",
                    help="edit plan file, or - for stdin")
    ap.add_argument("--length", type=float, default=None, metavar="SECONDS",
                    help="target length in seconds (overrides inferred duration)")
    ap.add_argument("--niche",  default="consumer",
                    help="niche description (not used in scoring, reserved for future use)")
    ap.add_argument("--json",   action="store_true",
                    help="emit JSON instead of the text report")
    args = ap.parse_args()

    src  = sys.stdin if args.input == "-" else open(args.input, encoding="utf-8")
    text = src.read()
    if not text.strip():
        print("empty input", file=sys.stderr)
        sys.exit(2)

    result = run(text, length=args.length, niche=args.niche)
    if not result:
        print("could not parse any entries — check the edit plan format", file=sys.stderr)
        sys.exit(2)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        render(result)

    sys.exit(0 if result["scores"]["EDIT_INDEX"] >= 65 else 1)


if __name__ == "__main__":
    main()
