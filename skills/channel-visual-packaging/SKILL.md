---
name: channel-visual-packaging
description: >-
  Multimodal teardown skill for competitor channel screenshots, banner/bio pages,
  thumbnail grids, individual thumbnails, comment screenshots, analytics screenshots,
  and video frames. Reverse-engineers visual brand DNA, click psychology, title-thumbnail
  synergy, layout rules, typography, color contrast, editing rhythm, captions, and
  production grammar. Use this skill whenever the user uploads or shares screenshots
  or images of a channel, videos, thumbnails, or dashboards.
---

# Channel Visual & Packaging Teardown Skill

Extract the **visual system, click psychology, and production grammar** from screenshots and video frames.

## Mandatory Grounding
- Describe only what is *visibly legible* in the supplied image(s) (`[OBSERVED]`). If text, view counts, or timestamps are blurry or cropped, mark them `[MISSING]` or `[ILLEGIBLE]` — never invent exact numbers.
- Separate **consistent system rules** (seen across 3+ thumbnails/frames) from **one-off exceptions**.
- Note what cannot be inferred from static screenshots alone (e.g., audio mixing, SFX timing, exact cut cadence per second).

## Workflow

### Step 1: Classify Screenshot Type(s)
Before analyzing, inventory each image as one or more of:
- `Channel Header / Profile` (avatar, banner, bio, links, featured video, tabs)
- `Thumbnail Grid` (multiple videos side by side — best for visual consistency & outlier contrast)
- `Single Thumbnail + Title Pair` (micro-composition & click loop)
- `Video Frame / Sequence` (set, lighting, A-roll/B-roll, graphics, captions, HUD)
- `Comments / Community` (audience language, objections, pinned comment funnel)
- `Analytics / Metrics Dashboard` (visible CTR, AVD, retention graph dips, traffic sources)

### Step 2: Load Visual Inspection Rubric
Read [visual-teardown-rubric.md](./references/visual-teardown-rubric.md) and systematically score every relevant surface.

### Step 3: Perform Title–Thumbnail Synergy Check
For every visible title + thumbnail pair:
1. Does the thumbnail **complement** the title (adds new visual tension/info) or **repeat** it (wasted real estate)?
2. **Word count budget:** Thumbnail text words (optimal `0–4` words).
3. **1.5-second glance test:** At tiny mobile size, what is the *single dominant subject*, *emotion/state*, and *curiosity gap*?
4. **Outlier visual delta:** If view counts are visible on the grid, compare the top-viewed thumbnails directly against the lowest-viewed thumbnails.

### Step 4: Deliver Visual Brand Spec & Packaging Playbook
Output:
1. **Visual System Sheet** — dominant color palette (approximate roles: bg/primary/accent/alert), typography style, framing rules, face/emotion usage, UI/graphic motifs, repeatable layout templates (named `Template A`, `Template B`, etc.).
2. **Title + Thumbnail Teardown Table** — `Title | Thumb Visual | Thumb Text | Synergy (Complement/Repeat) | Psych Trigger | Visible Metric`.
3. **Channel Profile Conversion Audit** — banner promise clarity, avatar legibility, bio/link funnel, pinned content alignment.
4. **Production & Editing Grammar** (from frames) — lighting/set tier, camera angle/distance, caption styling, B-roll/motion graphics density, visual identity differentiators.
5. **Replicable Thumbnail Brief Templates** — 3 wireframed text-based briefs (subject, background, focal accent, max-3-word text, paired title formula) ready for a designer or image-gen prompt.
