# Channel Reverse-Engineer Kit (Prompts + Skills + Analyzer)

A modular, closed-loop toolkit for **prompt engineers and code agents** to go end-to-end: **Competitor Analysis → Gap Strategy → Outlier Scoring → New Channel Blueprint → Packaging & Script Generation → Pre-Flight Lint → Post-Publish Optimization.**

See [`WORKFLOW.md`](WORKFLOW.md) for the full Mermaid diagram, stage gates, and run-folder convention.

---

## Architecture

```text
channel-reverse-engineer/
├── WORKFLOW.md                            # Visual 6-stage closed-loop map + stage gates
├── templates/
│   └── new-channel-blueprint.md           # Fillable Stage 4 launch blueprint template
├── skills/                                # 8 Antigravity skills (progressive disclosure)
│   ├── channel-reverse-engineer/          # Stage 1: Master teardown + analyze_corpus.py
│   ├── channel-script-forensics/          # Stage 1: Transcript hook/beat/loop forensics
│   ├── channel-visual-packaging/          # Stage 1: Multimodal screenshot/thumbnail teardown
│   ├── channel-strategy-synthesizer/      # Stage 2: Multi-competitor gap matrix & wedges
│   ├── channel-outlier-engine/            # Stage 3: Outlier mining & 30-pt idea scoring
│   ├── channel-launch-pipeline/           # Stage 4+Orchestrator: Blueprint + script_preflight.py
│   ├── channel-script-builder/            # Stage 5: Packaging-first script writer & linter
│   └── channel-optimizer/                 # Stage 6: Post-publish diagnosis + diagnose_metrics.py
├── prompts/                               # 15 standalone copy-paste prompts (any LLM)
│   ├── 00-master-system-prompt.md         # Full single-channel teardown
│   ├── 01-channel-dna-and-positioning.md
│   ├── 02-content-pillars-and-outliers.md
│   ├── 03-screenshot-and-packaging-teardown.md
│   ├── 04-script-and-retention-forensics.md
│   ├── 05-video-production-and-editing-dna.md
│   ├── 06-strategy-algorithm-and-monetization.md
│   ├── 07-multi-channel-gap-and-counter-strategy.md
│   ├── 08-blueprint-to-new-content-generator.md
│   ├── 09-outlier-mining-and-idea-scoring.md
│   ├── 10-script-retention-optimizer.md
│   ├── 11-post-publish-optimization-loop.md
│   ├── 12-new-channel-blueprint-builder.md
│   ├── 13-title-thumbnail-ab-test-lab.md
│   └── 14-end-to-end-pipeline-orchestrator.md
├── schemas/
│   └── channel-dossier.schema.json        # JSON Schema Draft 2020-12
└── examples/
    ├── sample_transcript_1.srt
    ├── sample_transcript_2.vtt            # Includes rolling auto-caption overlap
    ├── sample_videos.csv
    ├── sample_draft_script.md             # Test fixture for script_preflight.py
    └── sample_my_analytics.csv            # Test fixture for diagnose_metrics.py
```

---

## Core Design Principles

1. **Strict Evidence Tagging:** Every claim is marked `[OBSERVED]`, `[INFERRED]`, `[HYPOTHESIS]`, or `[MISSING]`. Zero invented views, CTRs, or inaccessible transcripts.
2. **Deterministic Math First, LLM Synthesis Second:** Run `analyze_corpus.py`, `script_preflight.py`, and `diagnose_metrics.py` so WPM, readability, outlier multipliers, dead zones, and CTR/retention bottlenecks are computed accurately.
3. **Progressive Disclosure:** Each skill keeps `SKILL.md` lean and links deeper rubrics inside `references/`, saving token context until needed.
4. **Structural Transfer, Never Plagiarism:** Extracts beat ratios, pacing curves, hook mechanics, and title syntax—never clones scripts, anecdotes, or catchphrases.

---

## Quick Start

### 1. Run the Deterministic CLIs (Zero Dependencies, Python 3.10+ Stdlib)

```bash
# Stage 1: Competitor transcript + metadata outlier analysis
python3 skills/channel-reverse-engineer/scripts/analyze_corpus.py \
  --transcripts examples/ \
  --videos examples/sample_videos.csv \
  --format md

# Stage 5: Pre-shoot script linter (fluff openers, dead zones, pacing, outro cliffs)
python3 skills/channel-launch-pipeline/scripts/script_preflight.py \
  examples/sample_draft_script.md \
  --runtime 60 --wpm 155 --target-grade 6 --format md

# Stage 6: Post-publish bottleneck diagnoser (CTR, 30s Hold, AVD%, action queue)
python3 skills/channel-optimizer/scripts/diagnose_metrics.py \
  examples/sample_my_analytics.csv --format md
```

Each script also supports `--format json -o <file.json>` for piping into agents or pipelines.

### 2. Use the 8 Skills in Antigravity (or Any `.agents/skills/` Repo)

Copy the skills into any project's `.agents/skills/` directory (or register them globally via `save_skill`):

```bash
cp -r skills/* /path/to/your-repo/.agents/skills/
```

Drop screenshots, transcripts, CSV exports, or links into chat and ask:
- *"Reverse-engineer this competitor channel from these screenshots and transcripts."* → `channel-reverse-engineer`
- *"Dissect the hooks, pacing, and retention loops in these SRT files."* → `channel-script-forensics`
- *"Tear down this thumbnail grid and channel header screenshot."* → `channel-visual-packaging`
- *"Compare these 3 competitor teardowns and build my counter-strategy."* → `channel-strategy-synthesizer`
- *"Find repeatable outliers and build a scored 30-point video backlog."* → `channel-outlier-engine`
- *"Write and lint a high-retention script from this outlier and Channel DNA."* → `channel-script-builder`
- *"Diagnose my analytics CSV and give me a prioritized A/B repackage queue."* → `channel-optimizer`
- *"Run the full end-to-end pipeline and build my New Channel Blueprint."* → `channel-launch-pipeline`

### 3. Use the 15 Standalone Prompts Anywhere

Open any file in `prompts/` (`00` through `14`), replace `{{PLACEHOLDERS}}`, and paste into Claude, ChatGPT, Gemini, or your own agent system prompt:
1. Run `00` for an all-in-one single-channel teardown, **or** `01` → `06` for modular deep dives.
2. Run `07` (gap matrix & wedges) → `09` (outlier scoring) → `12` (New Channel Blueprint).
3. Run `08` / `13` (packaging A/B & script drafts) → `10` (retention doctor pass).
4. Run `11` after publishing to diagnose metrics and loop winners back into Stage 3.
5. Or start directly from **`14-end-to-end-pipeline-orchestrator.md`** to drive Stages 1 → 6 in one resumable session.

---

## Input Best Practices (What Gives the Sharpest Teardown)

| Input Type | Best Practice |
| :--- | :--- |
| **Screenshots** | Include (1) channel header + bio, (2) "Popular" thumbnail grid, (3) "Latest" thumbnail grid, (4) 3–6 frames inside a top outlier video, (5) top comments. |
| **Transcripts** | Pull 3–5 **top outliers (≥2x median)** + 2 **median/underperforming** videos so the analyzer can isolate what actually drives lift. |
| **Links** | Provide channel URL + specific video URLs. If a platform blocks automated fetching or requires login, supply a screenshot or CSV/transcript export instead (never bypass bot gates). |
| **Metadata CSV** | Include columns `title,views,likes,comments,duration,published,pillar,url` (aliases like `view_count`, `length`, `upload_date` work automatically). |

---

## Extending the Kit

- Add platform-specific lexicons or custom CTA/open-loop regexes at the top of `skills/channel-reverse-engineer/scripts/analyze_corpus.py`.
- Validate machine-readable outputs against `schemas/channel-dossier.schema.json`.
- Pair `08-blueprint-to-new-content-generator.md` with your own brand voice guide so generated scripts inherit structural mechanics while sounding unmistakably like you.
