#!/usr/bin/env python3
"""
viralcheck.py  -  rate a Reel script on five viral drivers and produce a
posting-time window before you film it.

Five things that move Reels past your existing audience:
  WATCH RATE  finish-rate proxy. Length, loop, payoff timing.
  SAVES       instructional density. Steps, templates, resources.
  SHARES      surprise or identity. Stats, contrarians, relatability.
  COMMENTS    debate potential. Questions, callouts, keyword CTAs.
  FOLLOWS     authority signal. POV clarity, credibility, series hooks.

Viral Index is a weighted composite of those five. It is not a view-count
prediction. It is a checklist: properties that high-performing short-form
videos share and that this script can verify from text alone.

What it cannot see: your face, your audio, your edit, your existing audience
size, and whether Instagram decides to push it. Those move the needle more than
any score here, and no text analysis can reach them.

Target before you film: Viral Index >= 65 and Watch Rate >= 70.
If the script does not reach those, fix the weakest driver and re-run.
Never film a script with a Viral Index below 50 - the structure is working
against you before the camera turns on.

Pass --hook-score and --length from hookscore.py and beats.py for the most
accurate Watch Rate calculation.

Usage
  python3 viralcheck.py script.txt
  python3 viralcheck.py script.txt --hook-score 86 --length 28.4
  python3 viralcheck.py script.txt --niche "B2B freelance"
  python3 viralcheck.py script.txt --json
  pbpaste | python3 viralcheck.py -
"""

import argparse
import json
import re
import sys

WORD_RE = re.compile(r"[A-Za-z0-9$%''-]+")
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "of", "to", "in", "on",
    "for", "with", "that", "this", "it", "is", "are", "was", "were", "you",
    "your", "i", "my", "me", "we", "our", "they", "them", "he", "she", "so",
    "just", "not", "no", "do", "did", "does", "have", "has", "had", "will",
    "can", "at", "as", "by", "from", "out", "up", "off", "one", "all",
    "then", "now", "what", "how", "when", "where", "why", "its",
}

# ---------------------------------------------------------------------------
# Pattern banks  (each entry: compiled regex, points on match, label)
# ---------------------------------------------------------------------------

SAVE_PATTERNS = [
    (re.compile(
        r"\b(?:steal|save|screenshot|bookmark|template|checklist|cheat.?sheet|"
        r"guide|blueprint|framework|script|formula|swipe|copy)\b", re.I),
     20, "save-trigger word (steal / template / checklist / guide)"),
    (re.compile(r"\b(?:step|tip|hack|trick|rule|lesson|thing|reason|way|mistake|secret)\s+\d\b", re.I),
     15, "numbered step mentioned (e.g. step 3)"),
    (re.compile(r"\b\d+\s+(?:step|tip|hack|trick|rule|lesson|thing|reason|way|mistake|secret)s?\b", re.I),
     15, "numbered list structure (e.g. 5 tips)"),
    (re.compile(r"\b(?:how to|how i|the way to|the method|the process|the system|the formula)\b", re.I),
     10, "how-to / instructional structure"),
    (re.compile(r"\b(?:free|dm me|link in bio|access|download)\b", re.I),
     10, "free resource or offer"),
]

SHARE_PATTERNS = [
    (re.compile(
        r"\b(?:nobody tells you|nobody talks about|no one tells|what they don.?t tell|"
        r"the thing nobody|nobody ever says)\b", re.I),
     25, "revelation format (nobody-tells-you)"),
    (re.compile(r"\b\d[\d,.]*\s*%\b", re.I),
     20, "percentage stat — sends well"),
    (re.compile(r"\b(?:study|research|data|survey|found that|shows that|proves|according to)\b", re.I),
     15, "data or research reference"),
    (re.compile(
        r"\b(?:you.?re not alone|me too|relatable|every|most people|almost everyone|"
        r"we all|sound familiar|been there)\b", re.I),
     15, "universal relatability signal"),
    (re.compile(r"\b(?:wrong|stop|never|don.?t|quit|cut|avoid|ditch)\b", re.I),
     10, "negation / contrarian stance"),
    (re.compile(r"\b(?:tag|send this to|show this to|share this with)\b", re.I),
     20, "explicit share ask"),
]

COMMENT_PATTERNS = [
    (re.compile(r"\?"),
     20, "question in script — people answer questions"),
    (re.compile(r"\b(?:vs\.?|versus|or the)\b", re.I),
     20, "comparison / debate frame"),
    (re.compile(
        r"\b(?:controversial|unpopular opinion|hot take|fight me|change my mind|"
        r"disagree|not everyone will like this)\b", re.I),
     20, "controversy signal"),
    (re.compile(
        r"\b(?:comment|drop|type|write)\b[^.!?]{0,30}"
        r"\b(?:below|a|b|c|d|yes|no|if|your|word|the|this|that)\b", re.I),
     15, "keyword comment CTA"),
    (re.compile(r"\b(?:which one|which are you|are you a|pick one|a or b|team a|team b)\b", re.I),
     15, "identity / choice hook"),
]

FOLLOW_PATTERNS = [
    (re.compile(r"\b(?:\d+\s+years?|spent \d+|after \d+|since \d{4}|for \d+ years?)\b", re.I),
     20, "experience or credibility signal (years, since year)"),
    (re.compile(
        r"\b(?:i believe|my take|my opinion|in my experience|from my|"
        r"what i.?ve learned|honest(?:ly)?|my view|i think)\b", re.I),
     15, "strong personal POV"),
    (re.compile(r"\b(?:part \d|series|next video|more on this|follow for|if you want more|stay tuned)\b", re.I),
     15, "series or follow hook"),
    (re.compile(r"\b(?:i made|i built|i grew|i hit|i earned|i lost|my results|my numbers)\b", re.I),
     10, "personal result or proof"),
    (re.compile(r"\b(?:the truth about|the real reason|the actual|what actually|behind the scenes)\b", re.I),
     10, "insider / truth signal"),
]

# ---------------------------------------------------------------------------
# Posting-time windows by niche type
# ---------------------------------------------------------------------------

POSTING_WINDOWS = {
    "consumer": {
        "label": "Consumer / Lifestyle",
        "windows": [
            ("Tuesday",   "7:00pm – 9:00pm", "peak evening scroll, highest save rate of the week"),
            ("Wednesday", "7:00pm – 9:00pm", "mid-week engagement high, algo rewards early saves"),
            ("Thursday",  "6:30pm – 8:30pm", "pre-weekend browsing starts, share rate rises"),
        ],
        "avoid": "Saturday before noon. Sunday all day — lowest reach day on Instagram.",
    },
    "b2b": {
        "label": "B2B / Professional / Freelance",
        "windows": [
            ("Tuesday",   "7:00am – 9:00am",  "checked before the first meeting of the day"),
            ("Wednesday", "12:00pm – 1:00pm", "highest B2B lunch-scroll and save window"),
            ("Thursday",  "7:00am – 9:00am",  "peak DM and profile-visit rate for professional content"),
        ],
        "avoid": "Friday after 2pm. All weekend — business audience is offline.",
    },
    "creator": {
        "label": "Creator / Content / Marketing",
        "windows": [
            ("Tuesday",   "6:00pm – 8:00pm",  "other creators active; comment threads start fast"),
            ("Wednesday", "6:00pm – 8:00pm",  "mid-week reel push; algo rewards early momentum"),
            ("Friday",    "9:00am – 11:00am", "discovery scrolling peaks before the lunch break"),
        ],
        "avoid": "Saturday mornings. Monday all day — lowest creator engagement window.",
    },
}


def classify_niche(niche_str):
    n = niche_str.lower()
    if any(w in n for w in ("b2b", "business", "agency", "freelan", "professional",
                             "saas", "corporate", "finance", "law", "legal")):
        return "b2b"
    if any(w in n for w in ("creator", "content", "influencer", "social media",
                             "marketing", "youtube", "tiktok")):
        return "creator"
    return "consumer"


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------

def clamp(n):
    return max(0, min(100, n))


def words(text):
    return WORD_RE.findall(re.sub(r"(?<=\d),(?=\d)", "", text))


def score_patterns(text, patterns, baseline=20, cap=100):
    hits, reasons = baseline, []
    for regex, weight, label in patterns:
        if regex.search(text):
            hits += weight
            reasons.append(label)
    return clamp(hits), reasons


def detect_loop(text):
    """True if the last non-empty line shares a non-stopword with the first."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) < 2:
        return False
    first_set = {w.lower() for w in WORD_RE.findall(lines[0]) if w.lower() not in STOPWORDS}
    last_set  = {w.lower() for w in WORD_RE.findall(lines[-1]) if w.lower() not in STOPWORDS}
    return bool(first_set & last_set)


def watch_rate_score(text, length_s, hook_score):
    """Finish-rate proxy: length sweet spot + hook strength + loop bonus."""
    wc = len(words(text))
    if length_s is None:
        length_s = wc / (165 / 60)   # estimate at 165 wpm

    reasons = []

    # --- Length ---
    if length_s <= 15:
        ls = 70
        reasons.append(f"{length_s:.0f}s — very short; loop count inflates but limited time for hook and payoff")
    elif length_s <= 30:
        ls = 100
        reasons.append(f"{length_s:.0f}s — ideal length window, highest watch-through rate")
    elif length_s <= 45:
        ls = 80
        reasons.append(f"{length_s:.0f}s — solid; payoff must land before the halfway mark")
    elif length_s <= 60:
        ls = 60
        reasons.append(f"{length_s:.0f}s — getting long; hook must be very strong to keep them")
    else:
        ls = max(20, 60 - int((length_s - 60) / 10) * 10)
        reasons.append(f"{length_s:.0f}s — long form; expect low finish rate unless subject is hyper-specific")

    # --- Hook score adjustment ---
    if hook_score is not None:
        if hook_score >= 70:
            ls = min(100, ls + 10)
            reasons.append(f"hook score {hook_score:.0f} STRONG  (+10 bonus)")
        elif hook_score >= 50:
            reasons.append(f"hook score {hook_score:.0f} OK — no bonus, no penalty")
        else:
            ls = max(0, ls - 20)
            reasons.append(f"hook score {hook_score:.0f} WEAK  (-20)  — fix this before filming")

    # --- Loop bonus ---
    if detect_loop(text):
        ls = min(100, ls + 10)
        reasons.append("loop detected — last line echoes hook word(s), replays are free reach")
    else:
        reasons.append("no loop — echo one hook word on the last line to earn free replays")

    return clamp(ls), reasons


# ---------------------------------------------------------------------------
# Tier labels
# ---------------------------------------------------------------------------

def tier(vi):
    if vi >= 80:
        return "🚀 VIRAL POTENTIAL", "Top structural setup. Shoot it today."
    elif vi >= 65:
        return "🟢 HIGH PERFORMER",  "Strong setup. Watch the first 30 min after posting and reply to every comment immediately."
    elif vi >= 45:
        return "🟡 MID RANGE",        "Will reach your existing audience. Fix the weakest driver below and re-run before filming."
    else:
        return "🔴 LOW",              "Structural issues will limit reach. Do not film until Viral Index reaches 50+."


# ---------------------------------------------------------------------------
# Prescriptive fix hints per driver
# ---------------------------------------------------------------------------

DRIVER_FIXES = {
    "WATCH RATE": (
        "Shorten to under 30s, add a loop (echo a hook word on the last beat), "
        "or improve the hook score above 70."
    ),
    "SAVES": (
        "Add numbered steps, a template reference, 'steal this', a checklist, "
        "or a how-to structure. Give people something worth coming back for."
    ),
    "SHARES": (
        "Add a surprising stat, a relatable frustration ('you're not alone'), "
        "or a contrarian claim. Give people something worth sending."
    ),
    "COMMENTS": (
        "Add a question, a keyword CTA ('comment X below'), a vs./debate frame, "
        "or an identity choice ('which one are you?')."
    ),
    "FOLLOWS": (
        "Add a strong POV ('my take is...'), an experience signal (years, results), "
        "or a series hook ('part 2 coming'). Give them a reason to want more from you."
    ),
}


# ---------------------------------------------------------------------------
# Main run
# ---------------------------------------------------------------------------

def run(text, hook_score=None, length_s=None, niche="consumer"):
    wr, wr_r = watch_rate_score(text, length_s, hook_score)
    sv, sv_r = score_patterns(text, SAVE_PATTERNS)
    sh, sh_r = score_patterns(text, SHARE_PATTERNS)
    cm, cm_r = score_patterns(text, COMMENT_PATTERNS)
    fw, fw_r = score_patterns(text, FOLLOW_PATTERNS)

    # Weighted composite: watch rate and saves drive the initial distribution push
    vi = round(wr * 0.30 + sv * 0.20 + sh * 0.20 + cm * 0.15 + fw * 0.15)
    tier_label, tier_advice = tier(vi)

    niche_key  = classify_niche(niche)
    niche_data = POSTING_WINDOWS[niche_key]

    drivers = {
        "WATCH RATE": wr,
        "SAVES":      sv,
        "SHARES":     sh,
        "COMMENTS":   cm,
        "FOLLOWS":    fw,
    }
    weakest_name = min(drivers, key=drivers.get)

    return {
        "scores": {
            "WATCH_RATE":  wr,
            "SAVES":       sv,
            "SHARES":      sh,
            "COMMENTS":    cm,
            "FOLLOWS":     fw,
            "VIRAL_INDEX": vi,
        },
        "reasons": {
            "WATCH_RATE": wr_r,
            "SAVES":      sv_r,
            "SHARES":     sh_r,
            "COMMENTS":   cm_r,
            "FOLLOWS":    fw_r,
        },
        "tier":         tier_label,
        "advice":       tier_advice,
        "weakest":      weakest_name,
        "weakest_fix":  DRIVER_FIXES[weakest_name],
        "niche_key":    niche_key,
        "niche_label":  niche_data["label"],
        "post_windows": niche_data["windows"],
        "post_avoid":   niche_data["avoid"],
        "has_loop":     detect_loop(text),
    }


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def bar(score, width=20):
    filled = round(score / 100 * width)
    return "\u2588" * filled + "\u2591" * (width - filled)


def render(result, out=sys.stdout):
    s = result["scores"]

    print("\nVIRAL CHECK", file=out)
    print("=" * 68, file=out)

    for key, label in [
        ("WATCH_RATE", "WATCH RATE"),
        ("SAVES",      "SAVES     "),
        ("SHARES",     "SHARES    "),
        ("COMMENTS",   "COMMENTS  "),
        ("FOLLOWS",    "FOLLOWS   "),
    ]:
        score   = s[key]
        reasons = result["reasons"][key]
        flag    = "  !" if score < 40 else ""
        print(f"  {label}  {bar(score)}  {score:>3}{flag}", file=out)
        for r in reasons[:2]:
            print(f"             {r}", file=out)

    print("-" * 68, file=out)
    print(f"  VIRAL INDEX  {bar(s['VIRAL_INDEX'])}  {s['VIRAL_INDEX']:>3}   {result['tier']}", file=out)
    print(f"\n  {result['advice']}", file=out)
    print(f"\n  Weakest driver: {result['weakest']}", file=out)
    print(f"  Fix:  {result['weakest_fix']}\n", file=out)

    print("BEST TIME TO POST", file=out)
    print(f"  Niche type: {result['niche_label']}", file=out)
    print(f"  All times are your audience's LOCAL time. Adjust if you post across timezones.\n",
          file=out)
    for day, window, reason in result["post_windows"]:
        print(f"  {day:<13}  {window:<22}  {reason}", file=out)
    print(f"\n  Avoid: {result['post_avoid']}\n", file=out)


def main():
    ap = argparse.ArgumentParser(
        description="Rate a Reel script on five viral drivers and get a posting window.")
    ap.add_argument("input", nargs="?", default="-",
                    help="script file, or - for stdin")
    ap.add_argument("--hook-score", type=float, default=None, metavar="N",
                    help="hook score from hookscore.py (0-100)")
    ap.add_argument("--length",     type=float, default=None, metavar="SECONDS",
                    help="length in seconds from beats.py output")
    ap.add_argument("--niche",      default="consumer",
                    help="niche description: consumer / B2B / freelance / creator / etc.")
    ap.add_argument("--json",       action="store_true",
                    help="emit JSON instead of the text report")
    args = ap.parse_args()

    src  = sys.stdin if args.input == "-" else open(args.input, encoding="utf-8")
    text = src.read()
    if not text.strip():
        print("empty input", file=sys.stderr)
        sys.exit(2)

    result = run(text, hook_score=args.hook_score, length_s=args.length, niche=args.niche)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        render(result)

    # Exit 1 if below the target threshold, so callers can test it
    sys.exit(0 if result["scores"]["VIRAL_INDEX"] >= 65 else 1)


if __name__ == "__main__":
    main()
