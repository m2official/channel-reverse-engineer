# Channel Reverse-Engineering Dossier Schema

Use this standardized Markdown output format for every full teardown. Omit sections only when explicitly scoped out by the user, or mark them `[MISSING]` with the exact input needed.

## Markdown Template

```markdown
# Channel Reverse-Engineering Dossier: `<Channel Name>` (`<Platform>`)

## 0. Audit Metadata & Evidence Coverage
- **Sources analyzed:** `<list screenshots, transcripts, CSV/JSON rows, URLs>`
- **Script metrics file:** `<path if analyze_corpus.py was run>`
- **Coverage Matrix:** DNA (`High/Med/Low`) | Pillars (`High/Med/Low`) | Packaging/Visuals (`High/Med/Low`) | Scripting (`High/Med/Low`) | Production (`High/Med/Low`) | Strategy/Monetization (`High/Med/Low`)
- **Highest-leverage missing input:** `<single input that would raise confidence most>`

## 1. Executive DNA Card (30-Second Brief)
- **Positioning equation:** For `<avatar>` who `<pain>`, delivers `<outcome>` via `<mechanism>` vs `<alternative>`.
- **Growth engine:** `<Browse / Search / Suggested / Short-form>` `[TAG]`
- **Monetization engine:** `<primary + secondary revenue paths>` `[TAG]`
- **#1 Unfair Advantage / Moat:** `<what is hardest to copy>` `[TAG]`
- **#1 Vulnerability / Gap:** `<where a competitor can win>` `[TAG]`

## 2. Channel DNA & Positioning
- Audience Avatar (ICP), stage, emotional drivers, objections
- Authority / proof stack, villain/enemy, creator archetype
- Voice, tone, pronoun posture (`You:I`), readability, catchphrases

## 3. Content Pillar Matrix & Outlier Engine
| Pillar | Job (TOFU/MOFU/BOFU) | Upload Share | Outlier Share / Median x | Core Format | Shelf Life | Repeatable? |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- |

- Top Outlier Breakdown (≥2x median) vs. Underperformers (≤0.5x median)
- Repeatable Series & Session Loops

## 4. Packaging & Visual System
- **Title Formulas:** Fill-in-the-blank templates + psych triggers + observed examples
- **Thumbnail System:** Layout grammar, focal rules, text budget, color palette, title–thumbnail loop
- **Video Production Grammar:** Format, A-roll/B-roll, cut rhythm, captions, motion graphics, sound design

## 5. Scripting & Retention Architecture
- Quantitative Snapshot Table (WPM, hook WPM, FK grade, You:I, questions/min, open loops, fillers, CTAs)
- Hook Dissection (0–3s / 3–15s / 15–30s)
- Reusable Structural Beat Sheet (`0% → 100%`)
- Retention Mechanics (open loops, pattern interrupts, pivots, re-hooks, proof drops)
- Linguistic Fingerprint (shared bigrams/trigrams, transition habits, CTA phrasing)

## 6. Growth, Algorithm & Monetization Flywheel
- Cadence, duration sweet spot, traffic mix, community/comment triggers, funnel map

## 7. Steal-the-Mechanism vs. Avoid-Cloning
| Element | Structural Principle to Adopt | What NOT to Copy Verbatim |
| :--- | :--- | :--- |

## 8. Blind Spots & Counter-Strategy Wedges
- 3–5 concrete positioning, format, topic, or audience wedges

## 9. Ready-to-Use Blueprints (Adapted to User's Niche)
- 5 adapted Title Formulas + filled examples
- 3 adapted Hook Templates
- 1 full Video Beat Sheet outline
- 30-day Experiment Slate (hypothesis → format → KPI to watch)
```

## Machine-Readable JSON Mode
When chaining into another prompt, database, or code agent, emit JSON matching `schemas/channel-dossier.schema.json` (in the kit root) or copy the fields:
`channel_meta`, `evidence_coverage`, `dna`, `pillars[]`, `outliers[]`, `packaging`, `scripting_metrics`, `production_grammar`, `monetization_funnel`, `counter_strategy`, `blueprints`.
