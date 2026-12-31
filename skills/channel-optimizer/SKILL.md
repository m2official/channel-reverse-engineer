---
name: channel-optimizer
description: >-
  Diagnoses live published-channel performance from analytics screenshots, CSV/JSON
  exports, or retention graphs and turns metrics into prioritized optimization
  experiments (repackage winners, fix hook openings, cut mid-video drop-offs, widen
  distribution, scale breakout series, or kill weak pillars). Use this skill when
  the user shares their own video metrics, CTR, AVD, retention curves, or asks how
  to optimize, A/B test, or improve underperforming videos and channel growth.
---

# Channel Optimizer Skill

Close the feedback loop after publishing: isolate the **single tightest bottleneck** per video instead of rewriting everything at once.

## Mandatory Grounding
- Use channel-relative medians (`views/median`, `CTR vs channel median`, `30s hold vs median`, `AVD% vs median`) — never apply blind universal averages across niches or durations.
- Tag observed numbers `[OBSERVED]`, root-cause deductions `[INFERRED]`, and A/B test proposals `[HYPOTHESIS]`.
- Change **one major variable per test** (e.g., Thumbnail *or* Title, not five things simultaneously without noting it).

## Workflow

### Step 1: Run Deterministic Bottleneck Diagnoser (When CSV/JSON Exists)
```bash
python3 ./scripts/diagnose_metrics.py <my_channel_analytics.csv_or_json> --format md
```

Verify output has no `error` key and review bucket counts (`SCALE_SERIES`, `REPACKAGE_WINNER`, `FIX_HOOK_OPENING`, `FIX_BODY_PACING`, `IMPROVE_DISTRIBUTION`, `KILL_OR_PIVOT`).

### Step 2: Pair With Transcript / Screenshot Forensics (If Provided)
Read [optimization-decision-tree.md](./references/optimization-decision-tree.md) to connect retention-graph timestamps directly to transcript moments:
- **0:00–0:30 steep drop** → check `Title → First Sentence` mismatch, fluff intro, slow proof flash.
- **Sharp mid-video cliff** → check tangent, sponsor abruptness, premature answer reveal, flat visual span.
- **Spike / bump** → rewind-worthy visual, framework slide, or juicy receipt (replicate this mechanic!).
- **Final 15% cliff** → outro signal phrase ("in conclusion / thanks for watching").

### Step 3: Output Prioritized Optimization Sprint
Deliver:
1. **Channel Baselines & Diagnosis Summary** (from `diagnose_metrics.py` or visible analytics screenshot)
2. **P1 Repackage Queue** — for each `REPACKAGE_WINNER`, supply **2 new Title + Thumbnail hypotheses** (changing visual conflict/text angle, keeping core promise honest)
3. **Hook & Pacing Rules for Next 5 Scripts** — concrete edits fed back into `channel-script-builder`
4. **Scale vs. Kill Pillar Adjustment** — updated upload mix % based on live winners
5. **Experiment Log Row(s)** — `Video | Hypothesis | Variable Changed | Baseline Metric | Success Threshold | Review Date (+7d/+14d)`

Feed winning patterns back into `channel-outlier-engine` and update your Channel Blueprint!
