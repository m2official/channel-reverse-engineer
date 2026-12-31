---
name: channel-reverse-engineer
description: >-
  Reverse-engineers any competitor content channel (YouTube, Shorts, TikTok, Reels,
  podcast, LinkedIn/X) from screenshots, video transcripts (.srt/.vtt/.txt), channel
  or video links, or video metadata CSV/JSON files. Use this skill when the user
  asks to deeply analyze a competitor channel's DNA, content pillars, packaging,
  scripting, video production, growth strategy, monetization, or build a
  counter-strategy playbook.
---

# Channel Reverse Engineer (Orchestrator Skill)

Reverse-engineer any competitor channel into an **evidence-backed, reproducible system** — not vague observations.

## Core Grounding Rules (Mandatory)

1. **Evidence tagging on every non-trivial claim:**
   - `[OBSERVED]` — directly seen in a screenshot, transcript quote, fetched public page, or script output. Always cite the source (e.g., screenshot name, timestamp, URL, video title).
   - `[INFERRED]` — logical deduction grounded in 2+ `[OBSERVED]` signals. State the reasoning briefly.
   - `[HYPOTHESIS]` — plausible pattern requiring more data (e.g., private analytics, retention curves, CTR).
   - `[MISSING]` — data not provided; specify the exact input needed to fill it.
2. **Never fabricate metrics, transcripts, or visuals.** If a channel/video link cannot be accessed or returns blocked/JS-only content, report the gap explicitly and ask for a screenshot, pasted transcript, or exported CSV rather than guessing.
3. **Never bypass access controls, logins, CAPTCHAs, or anti-bot gates.** Use only user-supplied inputs, publicly readable pages, or authorized tools/APIs.
4. **Structural extraction over plagiarism.** Extract *mechanics, rhythms, formulas, and psychology* — never clone scripts, catchphrases, or brand identity verbatim.

## Input Ingestion Matrix

Route inputs before analyzing:

| User Input | How to Process | Sub-Skill / Tool |
| :--- | :--- | :--- |
| Channel page, banner, bio, thumbnail grid, comment, video-frame, or analytics **screenshots** | Inspect visually across composition, hierarchy, contrast, text-to-visual synergy, UI signals, and visible metrics | `channel-visual-packaging` |
| **Transcripts** (`.srt`, `.vtt`, `.txt`, `.md`, pasted text) | Run [analyze_corpus.py](./scripts/analyze_corpus.py) first for deterministic metrics, then perform qualitative hook/beat/loop forensics | `channel-script-forensics` + script |
| **Video metadata** (`.csv`, `.json`, pasted table) | Run [analyze_corpus.py](./scripts/analyze_corpus.py) to compute median views, outlier multipliers (2x/3x/5x), title syntax, cadence, duration buckets | Script + [pillars-and-strategy.md](./references/pillars-and-strategy.md) |
| **Channel or video links** (URLs) | Fetch publicly readable page metadata/descriptions when permitted (or delegate live browser rendering if needed); list any unaccessible videos as `[MISSING]` | This skill + user fallback |
| **Multiple competitor channels** (2+) | Complete individual channel snapshots first, then build the gap matrix and differentiation wedge | `channel-strategy-synthesizer` |

## Step-by-Step Workflow

### Step 1: Inventory Inputs & Declare Confidence
List what was provided (platform, handle, # of screenshots, # of transcripts, # of video rows, date range, accessible vs inaccessible links) and assign a **Confidence Rating** per dimension (`High` / `Medium` / `Low` / `Insufficient`).

### Step 2: Run Deterministic Script Analysis (Whenever Transcripts or Metadata Exist)
Run the zero-dependency analyzer before writing qualitative prose:

```bash
python3 ./scripts/analyze_corpus.py \
  --transcripts <files_or_dir> \
  --videos <videos.csv_or_json> \
  --format json \
  -o /tmp/channel_metrics.json
```

Also generate a quick Markdown table view with `--format md` if helpful. Verify exit code `0` and check that there are no `error` keys in the JSON output.

### Step 3: Deep Analysis Pass (Progressive Reference Loading)
Read only the reference files needed for the requested scope:
- **Channel DNA, positioning, ICP, voice, authority, monetization funnel:** read [channel-dna-framework.md](./references/channel-dna-framework.md).
- **Content pillars, repeatable series, outlier engines, title/packaging formulas, algorithm & growth strategy:** read [pillars-and-strategy.md](./references/pillars-and-strategy.md).
- **Scripting, hooks, pacing, open loops, CTAs:** invoke/read the `channel-script-forensics` skill.
- **Screenshots, thumbnails, visual identity, video production:** invoke/read the `channel-visual-packaging` skill.
- **Multi-channel comparison & counter-strategy:** invoke/read the `channel-strategy-synthesizer` skill.

### Step 4: Compile Standardized Output Dossier
Follow [output-dossier-schema.md](./references/output-dossier-schema.md) to deliver:
1. Executive Teardown Card (the "1-page DNA")
2. Channel DNA & Positioning Breakdown
3. Content Pillar Matrix & Outlier Engine
4. Packaging & Visual System (Titles + Thumbnails + Video Grammar)
5. Scripting & Retention Architecture (with quantitative script metrics)
6. Growth, Algorithm & Monetization Flywheel
7. **Steal-the-Mechanism vs. Avoid-Cloning** Table
8. Blind Spots, Gaps & Counter-Strategy Wedges
9. Actionable Replicable System (channel-specific title formulas, hook templates, 1-week/30-day test slate)
10. Structured JSON block (when the user wants automation/agent chaining)

### Step 5: Self-Audit Checklist Before Responding
- Did every metric match `analyze_corpus.py` output or a visible screenshot?
- Is every claim tagged `[OBSERVED]`, `[INFERRED]`, `[HYPOTHESIS]`, or `[MISSING]`?
- Are concrete examples (verbatim title, hook timestamp, thumbnail cue) cited for every major pattern?
- Did we state *what additional single input* would most raise analysis confidence?
