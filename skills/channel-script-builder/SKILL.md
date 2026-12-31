---
name: channel-script-builder
description: >-
  Builds high-retention, shoot-ready video scripts packaging-first from Channel DNA
  and a validated outlier concept: generates Title+Thumbnail pairs, 3 hook options,
  timed beat sheets, fully annotated scripts with visual/loop cues, and runs
  script_preflight.py to lint pacing, fluff openers, long sentences, dead zones,
  and outro cliffs. Use this skill when the user wants to write, outline, rewrite,
  or polish a video script from reverse-engineered DNA or a validated topic idea.
---

# Channel Script Builder Skill

Write scripts **packaging-first** (`Title/Thumb → Hook → Beats → Full Script → Pre-Flight Lint`), preserving proven structural mechanics while sounding unmistakably original.

## Originality Guardrail
- Use extracted Channel DNA only for **beat proportions, hook speed, pacing targets, open-loop density, and sentence cadence**.
- Never reuse competitor catchphrases, anecdotes, exact titles, or brand mannerisms.

## Workflow

### Step 1: Lock the Packaging First
Never draft body text until you have:
- Target Platform & Runtime (`e.g., 60s Short`, `10m YouTube`, `5m tutorial`)
- Target WPM (from competitor corpus or default: `165–185` short-form, `145–160` long-form)
- **Winning Title + Thumbnail Pair** (≤ 3–4 thumb words, complementary — zero repetition) + 2 A/B backup titles
- Single core **Viewer Takeaway** + **Proof Asset** (screenshot, live demo, test result, real example)

### Step 2: Load Production Rules & Beat Templates
Read [script-production-rules.md](./references/script-production-rules.md) to select the right runtime template (`Short 45–60s`, `Tutorial 6–12m`, `Deep Dive / Case Study 12–20m`, `Listicle / Breakdown 8–15m`).

### Step 3: Draft in 3 Passes
1. **3 Hook Options** (Click-Confirmation Twist, Contrarian Callout, Proof-First Cold Open) — pick the tightest one.
2. **Timed Beat Sheet** mapping word budgets, open loops (`[OPEN LOOP #N]` → `[PAYOFF #N]`), re-hooks, and pattern interrupts.
3. **Full Annotated Script** with inline production cues:
   `[VISUAL / B-ROLL]`, `[ON-SCREEN TEXT]`, `[OPEN LOOP #N]`, `[PAYOFF #N]`, `[PATTERN INTERRUPT]`, `[CTA]`.
   Zero fluff openers ("Hey guys, welcome back...") and zero outro cliffs ("Thanks for watching...").

### Step 4: Run Deterministic Pre-Flight Lint (Mandatory)
Save the draft (or write to `/tmp/draft_script.md`) and run:

```bash
python3 ../channel-launch-pipeline/scripts/script_preflight.py \
  /tmp/draft_script.md \
  --runtime <seconds> \
  --wpm <target_wpm> \
  --target-grade <grade> \
  --format md
```

### Step 5: Auto-Revise Until `PASS` (Score ≥ 85, Zero `FAIL` Flags)
Fix every flagged fluff opener, outro cliff, long sentence (`>22w`), runtime drift, filler spike, or retention dead zone — then re-run `script_preflight.py` and include the final pre-flight summary with the script.
