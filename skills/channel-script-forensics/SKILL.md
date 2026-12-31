---
name: channel-script-forensics
description: >-
  Performs deep forensic analysis of video or podcast transcripts (.srt, .vtt, .txt,
  or pasted text) to reverse-engineer hooks (0-3s, 3-15s, 15-30s), beat sheets,
  open loops, re-hooks, pacing/WPM, pattern interrupts, proof mechanics, CTAs, and
  linguistic DNA. Use this skill when the user shares transcripts or asks to
  analyze, dissect, or replicate the scripting style and retention mechanics of a
  channel or video.
---

# Channel Script Forensics Skill

Dissect *why* viewers keep watching a video second by second, using both deterministic metrics and structural copywriting forensics.

## Mandatory Grounding
- Tag every observation `[OBSERVED]` (with verbatim quote / timestamp), `[INFERRED]`, or `[MISSING]`.
- Note limitations: audio delivery, vocal inflection, B-roll cuts, music hits, and on-screen graphics are invisible in plain transcripts unless the user also supplies video frames or screenshots.
- Extract **structural rhythm and psychology**, never copy-paste another creator's script or signature catchphrases.

## Workflow

### Step 1: Run Deterministic Script Metrics (If File Input Is Available)
Use the shared analyzer script (if installed alongside `channel-reverse-engineer`):

```bash
python3 ../channel-reverse-engineer/scripts/analyze_corpus.py \
  --transcripts <transcript_files_or_dir> \
  --format md
```

Extract: overall WPM, hook-window WPM (`0–15s`, `15–30s`, `30–60s`, `last 30s`), readability grade, sentence rhythm (`<=6w` punchy share), `You:I:We` ratio, questions/min, open-loop cues, numeric proof density, fillers, CTAs with position %, and cross-video shared n-grams.

### Step 2: Load the Detailed Taxonomy
Read [hook-and-retention-rubric.md](./references/hook-and-retention-rubric.md) to classify:
1. Hook archetype (and **Title → First Sentence** confirmation check)
2. Beat-by-beat retention map (`0% → 100%`)
3. Open-loop ledger (timestamp opened → timestamp closed → unclosed?)
4. Pattern interrupts, contrast pivots, and re-hooks
5. Proof & credibility placement
6. CTA architecture (position, integration style, friction, payoff bridge)

### Step 3: Deliver Output
Include all 6 sections:
1. **Quantitative Scripting Fingerprint** (table from `analyze_corpus.py` or clearly labeled manual estimates)
2. **Hook Autopsy (`0–3s` / `3–15s` / `15–30s`)** — verbatim excerpt, click-confirmation speed, curiosity gap created, stakes, credibility flash, fluff cut score (`0–10`)
3. **Beat Sheet Timeline Table** — `Timestamp / % | Section | Job | Retention Mechanism | Summary`
4. **Open-Loop & Re-Hook Ledger** — track every promise made and when it pays off
5. **Voice & Syntax Rules** — sentence cadence rule, pronoun stance, reading level, banned/rare phrases, transition connectors
6. **Reusable Script Skeleton (Mad-Libs Template)** — fill-in-the-blank blueprint preserving pacing and beat ratios without plagiarizing content; plus offer to generate an original draft on the user's topic.

## Verification
- Confirm every timestamped quote matches the source transcript verbatim.
- Flag any unclosed open loops (potential retention leak / clickbait frustration risk).
- If analyzing 2+ transcripts, highlight **invariant habits** (present in every video) vs. **one-off experiments**.
