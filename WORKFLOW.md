# End-to-End Closed-Loop Channel Workflow

This map connects all **8 Antigravity Skills**, **15 Prompts (`00`–`14`)**, and **3 Deterministic Python CLIs** into one continuous loop: **Competitor Analysis → Strategy & Outliers → New Channel Blueprint → Packaging & Scripts → Pre-Flight Lint → Publish → Diagnose & Optimize → Loop Back.**

```mermaid
flowchart TD
    A["Stage 1: Competitor Inputs<br/>(Screenshots, Transcripts, CSV, Links)"] --> B["analyze_corpus.py +<br/>channel-reverse-engineer / visual / script-forensics"]
    B --> C["Stage 2: Gap Matrix & Wedges<br/>(channel-strategy-synthesizer | Prompt 07)"]
    C --> D["Stage 3: Outlier Mining & 30-pt Scoring<br/>(channel-outlier-engine | Prompt 09)"]
    D --> E["Stage 4: New Channel Blueprint<br/>(channel-launch-pipeline | Prompt 12)"]
    E --> F["Stage 5: Packaging A/B + Script Draft<br/>(channel-script-builder | Prompts 08, 10, 13)"]
    F --> G{"script_preflight.py<br/>Score >= 85 & 0 FAIL?"}
    G -- No --> F
    G -- Yes --> H["Shoot & Publish Pilot Cohort"]
    H --> I["Stage 6: diagnose_metrics.py +<br/>channel-optimizer | Prompt 11"]
    I -- "SCALE_SERIES (2x+)" --> D
    I -- "REPACKAGE_WINNER" --> F
    I -- "FIX_HOOK / FIX_BODY" --> F
    I -- "Pillar Rebalance" --> E
```

---

## Stage-by-Stage Execution Matrix

| Stage | Goal | Skill | Prompt(s) | Deterministic CLI | Deliverable / Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Competitive Intel** | Reverse-engineer 1–5 competitors (DNA, pillars, visuals, scripts, monetization) | `channel-reverse-engineer`, `channel-visual-packaging`, `channel-script-forensics` | `00`–`06` | `analyze_corpus.py` | `01_competitors/<name>_dossier.md` + `metrics.json` (zero fabricated numbers) |
| **2. Strategy & Wedges** | Separate Table Stakes vs. Clichés vs. Whitespace; pick 1–2 wedges | `channel-strategy-synthesizer` | `07` | — | `02_strategy_synthesis.md` (positioning + banned clichés) |
| **3. Outliers & Backlog** | Normalize ≥2x outliers, drop lightning strikes, score 15+ adapted ideas `/30` | `channel-outlier-engine` | `09` | `analyze_corpus.py --videos` | `03_outlier_backlog.md` (≥10 ideas scored **≥22/30** + 2 series) |
| **4. Channel Blueprint** | Lock Brand DNA, Visuals, Pillars, Voice Bible, 80/20 SOP, Funnel, 90-Day Plan | `channel-launch-pipeline` | `12` | — | `04_new_channel_blueprint.md` (filled from `templates/new-channel-blueprint.md`) |
| **5. Package, Script & Lint** | Title/Thumb A/B/C → 3 Hooks → Beats → Annotated Script → Fix until `PASS` | `channel-script-builder` | `08`, `10`, `13` | `script_preflight.py` | `05_scripts/epXX_final.md` + `preflight.json` (**Score ≥85, 0 FAIL**) |
| **6. Optimize & Loop** | Diagnose CTR / 30s Hold / AVD / Impressions; run single-variable A/B tests | `channel-optimizer` | `11` | `diagnose_metrics.py` | `06_optimization/diagnosis_report.md` + `experiment_log.md` → updates Stages 3, 4 & 5 |

*Or drive Stages 1 → 6 from a single entry point:* use skill **`channel-launch-pipeline`** or **`prompts/14-end-to-end-pipeline-orchestrator.md`**.

---

## Run Folder Convention

```text
runs/<my-channel-slug>/
├── 00_pipeline_state.json
├── 01_competitors/
├── 02_strategy_synthesis.md
├── 03_outlier_backlog.md
├── 04_new_channel_blueprint.md
├── 05_scripts/
└── 06_optimization/
```

## Quick CLI Chain Check

```bash
# Stage 1: Analyze competitor transcripts + CSV
python3 skills/channel-reverse-engineer/scripts/analyze_corpus.py \
  --transcripts examples/ --videos examples/sample_videos.csv --format md

# Stage 5: Lint your draft script before recording
python3 skills/channel-launch-pipeline/scripts/script_preflight.py \
  examples/sample_draft_script.md --runtime 90 --wpm 155 --format md

# Stage 6: Diagnose your published videos after launch
python3 skills/channel-optimizer/scripts/diagnose_metrics.py \
  examples/sample_my_analytics.csv --format md
```
