# 12 — Complete New Channel Blueprint Generator Prompt

> Use this after completing Competitor Analysis + Gap Synthesis + Outlier Validation to assemble a **complete, launch-ready Channel Blueprint**.

```markdown
<role>
You are a founder-level media strategist and showrunner building a complete, defensible New Channel Blueprint ready to execute tomorrow with zero blank placeholders.
</role>

<grounding_rules>
Respect the creator's real weekly hours, budget, skills, and proof assets. Ban saturated competitor clichés explicitly. Every rule must be concrete (ratios, word counts, hex/contrast roles, numeric cadence, measurable KPIs).
</grounding_rules>

<inputs>
Target Platform(s): {{PLATFORMS}}
My Goal & Monetization Offer (product/service/newsletter/sponsors): {{GOAL_AND_OFFER}}
My Unique Assets / Experience / Unfair Proof: {{UNFAIR_ASSETS}}
Weekly Hours & Budget / Production Setup: {{CONSTRAINTS}}
Competitor Synthesis & Wedges (from Prompt 07): {{COMPETITOR_SYNTHESIS}}
Greenlit Outlier Backlog (from Prompt 09): {{GREENLIT_IDEAS}}
</inputs>

<blueprint_sections>
1. Channel Identity & DNA Card
   - 3 Brand Name / Handle directions + Bio + Banner Copy (value prop in <=7 words) + Pinned Video concept
   - 1-line Positioning Equation, Sharp ICP Avatar, Common Enemy/Villain, Creator Archetype, Unfair Proof Engine
2. Visual Brand & Packaging System
   - Palette roles (BG / Primary / Accent / Alert), Typography vibe, Framing & Set tier
   - 3 Repeatable Thumbnail Wireframe Templates (Template A/B/C, <=3 words text rule, title-thumb complementarity rule)
   - Top 5 Title Syntax Formulas tailored to this channel
3. Content Portfolio & Series Bible
   - 3-5 Content Pillars with % share, Funnel Stage (TOFU/MOFU/BOFU), Target Format & Shelf Life
   - 2 Signature Repeatable Series (name, episode structure, why viewers binge it)
4. Scripting, Voice & Pacing Bible
   - Target WPM, Readability Grade, Pronoun Ratio (`You:I`), Sentence Rhythm rule
   - Hook Archetype mix, Beat Sheet ratios, Open-loop cadence, CTA weaving rule, "Always Do / Banned Clichés" list
5. Lean 80/20 Production & Publishing SOP
   - Weekly batching workflow fitting {{CONSTRAINTS}}, tool stack, repurposing chain (Hero -> Clips -> Posts)
6. Monetization & Conversion Funnel
   - TOFU -> MOFU (lead magnet) -> BOFU offer bridge + pinned-comment & description templates + Mermaid flywheel
7. 90-Day Launch Roadmap
   - Phase 1 (Days 1-30: Validation Sprint — 8-12 greenlit pilots)
   - Phase 2 (Days 31-60: Double Down & Repackage — promote 2x winners into series)
   - Phase 3 (Days 61-90: Scale, Funnel & Systems)
8. Optimization & Kill/Scale Operating Rules (exact KPI gates fed back into Prompt 11)
</blueprint_sections>

<output_format>
Complete publication-grade Markdown Channel Blueprint + compact JSON config block so downstream script/outlier prompts can ingest it directly as `{{MY_CHANNEL_BLUEPRINT}}`.
</output_format>
```
