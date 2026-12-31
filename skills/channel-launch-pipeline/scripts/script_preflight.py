#!/usr/bin/env python3
"""Pre-publish retention script linter & readiness checker (pure Python stdlib).

Strips inline stage cues like [VISUAL: ...] or [B-ROLL ...] before measuring spoken words,
while preserving line numbers so flagged edits point directly back to your draft.

Example:
  python3 script_preflight.py draft.md --runtime 600 --wpm 155 --target-grade 6 --format md
  python3 script_preflight.py draft.txt --runtime 60 --wpm 170 --format json
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
STAGE_CUE_RE = re.compile(r"\[[^\]]*\]")
MD_HEADER_RE = re.compile(r"^\s*#{1,6}\s+.*$")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

FLUFF_OPENERS = [
    r"\bhey (?:guys|everyone|everybody|y'all|there)\b",
    r"\bwhat'?s up (?:guys|everyone|everybody)\b",
    r"\bwelcome back to (?:my|the) channel\b",
    r"\bin today'?s video\b",
    r"\btoday (?:i'm|i am|we're|we are) going to (?:talk about|show you|be)\b",
    r"\bbefore we (?:get started|jump in|begin)\b",
    r"\bdon'?t forget to (?:like and )?subscribe\b",
    r"\bmy name is\b",
]

OUTRO_CLIFFS = [
    r"\bthanks (?:so much )?for watching\b",
    r"\bthank you (?:so much )?for watching\b",
    r"\bthat(?:'s| is) (?:it|all) for (?:today|this video)\b",
    r"\bin conclusion\b",
    r"\bto wrap (?:this|things) up\b",
    r"\bsee you (?:guys )?(?:in|next) (?:the next|time|week)\b",
    r"\bi'?ll see you (?:soon|later|in the next)\b",
]

TENSION_OR_RESET_RE = re.compile(
    r"(?:\?|\b(?:but|however|actually|instead|except|wrong|mistake|twist|catch|secret|problem|wait until|stick around|here's (?:why|what|the)|for example|look at|watch what|number \d+)\b|\$\d[\d,.]*|\b\d+(?:\.\d+)?%|\b\d+\s*(?:x|days?|weeks?|months?|years?|hours?|minutes?|seconds?|steps?)\b)",
    re.IGNORECASE,
)

FILLERS = ["basically", "literally", "actually", "honestly", "kind of", "sort of", "you know", "i mean", "just", "um", "uh"]


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def clean_spoken_lines(raw: str) -> list[tuple[int, str]]:
    """Returns (1-indexed line_no, spoken_text) removing markdown headers, fences, and [CUE] tags."""
    out: list[tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(raw.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped or MD_HEADER_RE.match(stripped) or stripped.startswith((">", "---", "|")):
            continue
        spoken = STAGE_CUE_RE.sub(" ", stripped)
        spoken = re.sub(r"\*\*|\*|__|_|`", "", spoken)
        spoken = re.sub(r"\s+", " ", spoken).strip()
        if WORD_RE.search(spoken):
            out.append((idx, spoken))
    return out


def lint_script(
    path: Path,
    target_runtime_sec: float | None,
    target_wpm: float,
    max_sentence_words: int,
    target_grade: float,
    dead_zone_words: int,
    min_you_to_i: float,
) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    spoken_lines = clean_spoken_lines(raw)
    full_spoken = " ".join(txt for _, txt in spoken_lines).strip()
    words = WORD_RE.findall(full_spoken)
    lower_words = [w.lower() for w in words]
    word_count = len(words)

    if word_count == 0:
        return {"file": path.name, "error": "no_spoken_words_found"}

    est_runtime_sec = round(word_count / target_wpm * 60.0, 1)
    runtime_delta_sec = round(est_runtime_sec - target_runtime_sec, 1) if target_runtime_sec else None

    # Sentences with line numbers
    long_sentences: list[dict[str, Any]] = []
    all_sent_lengths: list[int] = []
    for line_no, txt in spoken_lines:
        for sent in SENTENCE_SPLIT_RE.split(txt):
            wc = len(WORD_RE.findall(sent))
            if wc == 0:
                continue
            all_sent_lengths.append(wc)
            if wc > max_sentence_words:
                long_sentences.append({"line": line_no, "words": wc, "excerpt": sent[:140] + ("..." if len(sent) > 140 else "")})

    # Readability
    syllables = sum(count_syllables(w) for w in words)
    avg_wps = word_count / max(1, len(all_sent_lengths))
    avg_spw = syllables / max(1, word_count)
    fk_grade = round(max(0.0, 0.39 * avg_wps + 11.8 * avg_spw - 15.59), 1)

    # Pronouns
    you_cnt = sum(1 for w in lower_words if w in {"you", "your", "yours", "yourself"})
    i_cnt = sum(1 for w in lower_words if w in {"i", "me", "my", "mine", "myself"})
    we_cnt = sum(1 for w in lower_words if w in {"we", "us", "our", "ours", "ourselves"})
    you_to_i = round(you_cnt / i_cnt, 2) if i_cnt > 0 else (float(you_cnt) if you_cnt else 0.0)

    # Hook checks (first ~40 words ≈ 15s)
    hook_text = " ".join(words[:40])
    hook_raw_window = " ".join(txt for _, txt in spoken_lines[:4])[:320]
    first_sentence = SENTENCE_SPLIT_RE.split(spoken_lines[0][1])[0]
    first_sentence_words = len(WORD_RE.findall(first_sentence))
    fluff_hits = [m.group(0) for pat in FLUFF_OPENERS for m in re.finditer(pat, hook_raw_window, flags=re.IGNORECASE)]
    hook_has_signal = bool(TENSION_OR_RESET_RE.search(hook_raw_window))

    # Outro cliff check (last ~50 words)
    tail_text = " ".join(txt for _, txt in spoken_lines[-3:])
    outro_cliff_hits = [m.group(0) for pat in OUTRO_CLIFFS for m in re.finditer(pat, tail_text, flags=re.IGNORECASE)]

    # Dead-zone scan: track words since last tension/question/number/contrast cue
    dead_zones: list[dict[str, Any]] = []
    words_since_signal = 0
    zone_start_line: int | None = None
    for line_no, txt in spoken_lines:
        wc = len(WORD_RE.findall(txt))
        if TENSION_OR_RESET_RE.search(txt):
            if words_since_signal >= dead_zone_words and zone_start_line is not None:
                dead_zones.append({"start_line": zone_start_line, "end_line": line_no, "flat_words": words_since_signal})
            words_since_signal = 0
            zone_start_line = None
        else:
            if zone_start_line is None:
                zone_start_line = line_no
            words_since_signal += wc
    if words_since_signal >= dead_zone_words and zone_start_line is not None:
        dead_zones.append({"start_line": zone_start_line, "end_line": spoken_lines[-1][0], "flat_words": words_since_signal})

    # Filler audit
    full_lower = full_spoken.lower()
    filler_hits: dict[str, int] = {}
    for fp in FILLERS:
        cnt = len(re.findall(rf"\b{re.escape(fp)}\b", full_lower))
        if cnt:
            filler_hits[fp] = cnt
    fillers_per_100w = round(sum(filler_hits.values()) / word_count * 100, 2)

    # Inline stage-cue check
    visual_cues = len(re.findall(r"\[(?:VISUAL|B-ROLL|ON-SCREEN|TEXT|GFX|CUT|ZOOM)[^\]]*\]", raw, flags=re.IGNORECASE))
    loop_markers = len(re.findall(r"\[(?:OPEN LOOP|LOOP|PAYOFF|RE-HOOK|PATTERN INTERRUPT)[^\]]*\]", raw, flags=re.IGNORECASE))

    # Scoring & actionable findings
    score = 100
    issues: list[dict[str, str]] = []

    if fluff_hits:
        score -= 18
        issues.append({"severity": "FAIL", "area": "hook", "detail": f"Fluff opener detected: {sorted(set(fluff_hits))}. Cut directly to tension/proof."})
    if first_sentence_words > 18:
        score -= 8
        issues.append({"severity": "WARN", "area": "hook", "detail": f"First sentence is {first_sentence_words} words (aim <= 15 for instant punch)."})
    if not hook_has_signal:
        score -= 12
        issues.append({"severity": "FAIL", "area": "hook", "detail": "No question, number/proof, or contrast pivot found in opening lines."})
    if runtime_delta_sec is not None and abs(runtime_delta_sec) > max(15.0, target_runtime_sec * 0.12):
        score -= 10
        direction = "over" if runtime_delta_sec > 0 else "under"
        issues.append({"severity": "WARN", "area": "runtime", "detail": f"Script is {abs(runtime_delta_sec):.0f}s {direction} target runtime at {target_wpm:.0f} WPM."})
    if long_sentences:
        penalty = min(16, len(long_sentences) * 4)
        score -= penalty
        issues.append({"severity": "WARN", "area": "pacing", "detail": f"{len(long_sentences)} sentence(s) exceed {max_sentence_words} words."})
    if dead_zones:
        penalty = min(18, len(dead_zones) * 6)
        score -= penalty
        issues.append({"severity": "WARN", "area": "retention", "detail": f"{len(dead_zones)} potential flat dead-zone(s) >= {dead_zone_words} words without tension/question/number cue."})
    if outro_cliff_hits:
        score -= 14
        issues.append({"severity": "FAIL", "area": "outro", "detail": f"Outro cliff phrase detected: {sorted(set(outro_cliff_hits))}. Bridge straight into the next video/problem."})
    if fk_grade > target_grade + 1.5:
        score -= 8
        issues.append({"severity": "WARN", "area": "readability", "detail": f"FK grade {fk_grade} exceeds target {target_grade} (+1.5 tolerance). Simplify wording."})
    if i_cnt >= 3 and you_to_i < min_you_to_i:
        score -= 6
        issues.append({"severity": "WARN", "area": "voice", "detail": f"You:I ratio is {you_to_i} (below target {min_you_to_i}). Reframe self-statements into viewer stakes."})
    if fillers_per_100w > 2.0:
        score -= 6
        issues.append({"severity": "WARN", "area": "tightness", "detail": f"Filler/hedge rate {fillers_per_100w}/100w (>2.0). Trim hedging words."})

    score = max(0, score)
    status = "PASS" if score >= 85 and not any(i["severity"] == "FAIL" for i in issues) else ("REVISE" if score >= 65 else "BLOCKED")

    return {
        "file": path.name,
        "status": status,
        "readiness_score": score,
        "word_count": word_count,
        "estimated_runtime_sec": est_runtime_sec,
        "target_runtime_sec": target_runtime_sec,
        "runtime_delta_sec": runtime_delta_sec,
        "target_wpm": target_wpm,
        "first_sentence_words": first_sentence_words,
        "hook_preview": hook_text,
        "fluff_openers": fluff_hits,
        "outro_cliffs": outro_cliff_hits,
        "readability_fk_grade": fk_grade,
        "median_sentence_words": round(statistics.median(all_sent_lengths), 1) if all_sent_lengths else 0,
        "pronouns": {"you": you_cnt, "i": i_cnt, "we": we_cnt, "you_to_i_ratio": you_to_i},
        "filler_words": {"per_100w": fillers_per_100w, "breakdown": filler_hits},
        "production_cues": {"visual_cues": visual_cues, "retention_loop_cues": loop_markers},
        "long_sentences": long_sentences[:15],
        "dead_zones": dead_zones[:10],
        "issues": issues,
    }


def render_md(res: dict[str, Any]) -> str:
    if "error" in res:
        return f"# Script Preflight: `{res['file']}`\n\nError: `{res['error']}`\n"
    rt_str = f"`{res['estimated_runtime_sec']}s`"
    if res["target_runtime_sec"]:
        rt_str += f" vs target `{res['target_runtime_sec']}s` (delta `{res['runtime_delta_sec']:+.0f}s`)"
    lines = [
        f"# Script Pre-Flight Audit: `{res['file']}`",
        f"- **Status:** **{res['status']}** | **Readiness Score:** `{res['readiness_score']}/100`",
        f"- **Words:** `{res['word_count']}` | **Est. Runtime (@{res['target_wpm']:.0f} WPM):** {rt_str}",
        f"- **Readability:** FK Grade `{res['readability_fk_grade']}` | **Median Sentence:** `{res['median_sentence_words']}w` | **Opening Line:** `{res['first_sentence_words']}w`",
        f"- **Pronouns:** you `{res['pronouns']['you']}` | I `{res['pronouns']['i']}` | we `{res['pronouns']['we']}` | You:I `{res['pronouns']['you_to_i_ratio']}`",
        f"- **Fillers:** `{res['filler_words']['per_100w']}/100w` | **Inline cues:** `{res['production_cues']['visual_cues']}` visual, `{res['production_cues']['retention_loop_cues']}` loop/interrupt",
        "",
        "## Diagnostic Findings",
    ]
    if not res["issues"]:
        lines.append("- ✅ No retention or pacing issues flagged. Ready to record.")
    else:
        for iss in res["issues"]:
            lines.append(f"- **[{iss['severity']}]** `{iss['area']}` — {iss['detail']}")

    if res["long_sentences"]:
        lines += ["", "## Long Sentences to Tighten", "| Line | Words | Excerpt |", "| ---: | ---: | :--- |"]
        for s in res["long_sentences"]:
            lines.append(f"| {s['line']} | {s['words']} | {s['excerpt']} |")

    if res["dead_zones"]:
        lines += ["", "## Potential Retention Dead Zones", "| Lines | Flat Words | Recommended Fix |", "| :--- | ---: | :--- |"]
        for dz in res["dead_zones"]:
            lines.append(f"| L{dz['start_line']}–L{dz['end_line']} | {dz['flat_words']} | Insert question, proof drop, contrast pivot, or re-hook |")

    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint a draft video script for retention, pacing, hook fluff, and outro cliffs.")
    ap.add_argument("script", help="Path to draft script (.md or .txt).")
    ap.add_argument("--runtime", type=float, default=None, help="Target runtime in seconds (e.g., 60 for Short, 600 for 10m).")
    ap.add_argument("--wpm", type=float, default=155.0, help="Target speaking pace in WPM.")
    ap.add_argument("--max-sentence", type=int, default=22, help="Flag sentences longer than N words.")
    ap.add_argument("--target-grade", type=float, default=7.0, help="Target Flesch-Kincaid reading grade.")
    ap.add_argument("--dead-zone-words", type=int, default=180, help="Flag spans of N words lacking tension/proof/question cues.")
    ap.add_argument("--min-you-to-i", type=float, default=1.2, help="Minimum preferred You:I ratio when I>=3.")
    ap.add_argument("--format", "-f", choices=["md", "json"], default="md")
    ap.add_argument("--output", "-o", help="Optional output file.")
    args = ap.parse_args()

    p = Path(args.script)
    if not p.exists():
        print(f"Error: script not found: {p}", file=sys.stderr)
        return 2

    res = lint_script(p, args.runtime, args.wpm, args.max_sentence, args.target_grade, args.dead_zone_words, args.min_you_to_i)
    out = json.dumps(res, indent=2) if args.format == "json" else render_md(res)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
