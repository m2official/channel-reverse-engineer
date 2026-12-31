---
name: channel-launch-pipeline
description: >-
  End-to-end master workflow orchestrator that chains competitive channel analysis,
  outlier discovery & scoring, positioning & New Channel Blueprint creation,
  packaging-first script generation with pre-flight linting, and post-publish
  optimization loops into one closed-loop system. Use this skill when the user
  wants to go from competitor research all the way to a complete new channel
  blueprint, launch plan, scripted pilot videos, or run the full creator pipeline.
---

# Channel Launch Pipeline (End-to-End Orchestrator Skill)

Run the entire creator OS as a **closed-loop, stage-gated pipeline** — each stage produces a crisp artifact that feeds the next stage.

```text
[1. Competitor Teardown] → [2. Gap & Strategy] → [3. Outlier Mining & Scoring]
        ↓                                                    ↓
[6. Optimize & Loop Back] ← [5. Publish & Diagnose] ← [4. Blueprint + Script + Preflight]
```

## Stage-Gate Protocol
Read [stage-gates-and-handoffs.md](./references/stage-gates-and-handoffs.md) whenever orchestrating multiple stages, tracking pipeline state in JSON, or resuming mid-workflow.

### Stage 1 — Competitive Channel Intelligence
- Run `channel-reverse-engineer` (+ `channel-visual-packaging` for screenshots + `channel-script-forensics` for transcripts).
- Run `../channel-reverse-engineer/scripts/analyze_corpus.py` on any transcripts/CSV.
- **Gate 1 Pass:** At least 1 completed Channel Dossier with evidence coverage matrix & quantitative baseline (or explicit `[MISSING]` notes).

### Stage 2 — Multi-Competitor Synthesis & Positioning Wedge
- Run `channel-strategy-synthesizer` across 2+ teardowns (or 1 teardown + user's unique assets).
- **Gate 2 Pass:** 1 Primary + 1 Secondary Differentiation Wedge chosen, Table Stakes vs. Saturated Clichés vs. Whitespace mapped.

### Stage 3 — Outlier Mining & Backlog Validation
- Run `channel-outlier-engine` on top competitor outliers (≥2x median) + user ideas.
- **Gate 3 Pass:** At least **10 Greenlit concepts (score ≥ 22/30)** spanning TOFU / MOFU / BOFU + 2 repeatable named series.

### Stage 4 — New Channel Blueprint Assembly
- Populate the **Complete New Channel Blueprint** (from `templates/new-channel-blueprint.md` in kit root if available):
  1. Positioning Equation, ICP, Villain, Unfair Proof Engine
  2. Visual Brand Spec (colors, typography, 3 Thumbnail Templates, Header/Bio copy)
  3. Content Pillar Mix & 2 Repeatable Series Bibles
  4. Packaging Formula Bank (titles + thumb pairings)
  5. Scripting & Voice Bible (WPM, readability, `You:I`, hook rules, banned phrases)
  6. Lean 80/20 Production & Editing SOP
  7. Monetization Funnel (TOFU → MOFU → BOFU)
  8. 90-Day Launch Roadmap & KPI Targets

### Stage 5 — Pilot Scripts & Pre-Flight Lint
- For the first 1–3 Greenlit launch videos, run `channel-script-builder` packaging-first.
- Mandatory check: run [script_preflight.py](./scripts/script_preflight.py) on each draft and revise until `PASS` (score ≥ 85, zero `FAIL` flags).

### Stage 6 — Publish, Diagnose & Loop Back
- After publishing (first 5–10 videos or 30 days), run `channel-optimizer` + `../channel-optimizer/scripts/diagnose_metrics.py`.
- Feed `SCALE_SERIES` winners back into Stage 3 (`channel-outlier-engine`) and `FIX_HOOK`/`FIX_BODY` rules back into Stage 5 (`channel-script-builder`) and Stage 4 (Blueprint v2).

## Modes of Operation
- **Full Pipeline Mode:** Execute Stages 1 → 5 sequentially in one workspace folder (e.g., `./channels/<project-slug>/`), saving each stage's artifact as Markdown/JSON so context stays crisp.
- **Resume Mode:** Ask/inspect which stage artifacts already exist, verify the prior stage gate, and continue from the next incomplete stage without redoing finished work.
- **Sprint Mode (Lean):** When a user only has 1 competitor + 1 idea, produce a condensed 1-page Blueprint + 1 scored concept + 1 preflight-passed pilot script.
