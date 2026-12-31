# Pipeline Stage Gates, File Handoffs & State Schema

## Recommended Per-Channel Project Layout
Store every run cleanly in its own folder so prompts, scripts, and agents can chain deterministically:

```text
runs/<my-channel-slug>/
├── 00_pipeline_state.json
├── 01_competitors/
│   ├── <comp_a>_metrics.json       # output of analyze_corpus.py
│   ├── <comp_a>_dossier.md         # output of channel-reverse-engineer
│   └── <comp_b>_dossier.md
├── 02_strategy_synthesis.md        # output of channel-strategy-synthesizer
├── 03_outlier_backlog.md           # output of channel-outlier-engine (>=22/30 scored)
├── 04_new_channel_blueprint.md     # complete launch blueprint
├── 05_scripts/
│   ├── ep01_draft.md
│   └── ep01_preflight.json         # output of script_preflight.py (must PASS)
└── 06_optimization/
    ├── analytics_export.csv
    ├── diagnosis_report.md         # output of diagnose_metrics.py
    └── experiment_log.md
```

## Stage-Gate Checklist (Do Not Advance on Red)
| Gate | Condition to Pass | Fallback If Blocked |
| :--- | :--- | :--- |
| **G1: Inputs → Teardown** | Coverage Matrix populated; zero fabricated metrics; `analyze_corpus.py` run if text/CSV provided | Mark gaps `[MISSING]` & request screenshots/CSV/transcripts |
| **G2: Teardown → Wedge** | 1 primary + 1 secondary differentiation wedge named; clichés explicitly banned | Narrow ICP or pick proof/format inversion |
| **G3: Outliers → Backlog** | ≥10 ideas scored ≥22/30; lightning-strike ideas filtered out; 2 series defined | Repackage 17–21/30 ideas before scoring again |
| **G4: Backlog → Blueprint** | All 8 Blueprint sections filled (no TBD fluff); realistic weekly cadence | Cut cadence until sustainable for 12 weeks |
| **G5: Draft → Shoot** | `script_preflight.py` status = `PASS` (score ≥85, 0 `FAIL` flags); Title+Thumb locked | Revise hook, long lines, dead zones, or outro cliff |
| **G6: Live → Loop v2** | Every published video assigned 1 diagnosis bucket + max 1 variable change | Wait for 48–72h/min impressions before changing |

## `00_pipeline_state.json` Template
```json
{
  "project_slug": "",
  "platform": "",
  "current_stage": 1,
  "completed_stages": [],
  "gates_passed": [],
  "competitors": [],
  "selected_wedges": [],
  "greenlit_ideas_count": 0,
  "blueprint_version": "0.1",
  "scripts_passed_preflight": [],
  "last_optimization_run": null,
  "next_action": ""
}
```
