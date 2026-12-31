---
name: channel-outlier-engine
description: >-
  Mines, normalizes, scores, and validates breakout outlier topics and packaging
  concepts across competitor channels (2x/3x/5x median views) and converts them
  into original, ranked video ideas with Title + Thumbnail pairs. Use this skill
  when the user asks to find outlier ideas, brainstorm high-performing topics from
  competitors, score/rank video concepts, or build a validated content backlog.
---

# Channel Outlier Engine Skill

Turn competitor outlier data into a **scored, original idea pipeline** — never blindly chase one-off viral luck.

## Mandatory Grounding
- Normalize performance by **channel median** (`views / median_views`), never raw view counts alone.
- Separate *repeatable outlier engines* (format/angle can run 10x) from *lightning strikes* (celebrity drama, one-time news, giveaway).
- Tag source claims `[OBSERVED]`, `[INFERRED]`, or `[HYPOTHESIS]`. Never fabricate view counts or multipliers.

## Workflow

### Step 1: Compute Outliers Quantitatively (When Metadata Exists)
Run the shared analyzer script (if installed alongside `channel-reverse-engineer`):

```bash
python3 ../channel-reverse-engineer/scripts/analyze_corpus.py \
  --videos <videos.csv_or_json> \
  --format json \
  -o /tmp/outliers.json
```

### Step 2: Score & Filter Using the Validation Rubric
Read [outlier-scoring-rubric.md](./references/outlier-scoring-rubric.md). For every competitor outlier (`>= 2.0x` median) or proposed user idea, score across **6 weighted dimensions (`0–5` each, max `30`)**:
1. Topic TAM (Breadth of urgent demand)
2. Stakes / Magnitude (Time, money, risk, status delta)
3. Novelty / Contrarian Tension
4. Packaging Clarity (`< 1.5s` mobile Title + Thumb concept)
5. Proof / Unfair Right-to-Win (Can *this* creator show receipts?)
6. Repeatability & Series Potential

Gate threshold: **≥ 22/30 = Greenlight** | **17–21 = Repackage / Narrow Angle** | **≤ 16 = Reject / Park**.

### Step 3: Cross-Pollinate Outliers Into Original Concepts
For each Greenlit outlier mechanic:
- Extract the *underlying psychological job* (not the title words)
- Transfer it to the user's **Channel DNA + Differentiation Wedge** (or ask if not yet supplied)
- Generate **3 distinct angles** (*Contrarian Flip*, *Proof/Experiment*, *Time-Compressed Blueprint*)

### Step 4: Deliver Ranked Backlog
Output:
1. **Validated Competitor Outlier Patterns Table** (`Source | Mult | Repeatable? | Underlying Job | Formula`)
2. **Scored Original Idea Matrix** (10–20 ranked concepts with `Total /30`, Funnel Job, Working Title, ≤3-word Thumb Concept, Hook Line 1, Unfair Proof Needed, Decision Gate)
3. **Top 3 Shoot-Next Recommendations** with packaging-first briefs ready to hand off to `channel-script-builder`.
