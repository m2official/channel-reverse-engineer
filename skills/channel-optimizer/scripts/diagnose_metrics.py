#!/usr/bin/env python3
"""Post-publish channel analytics bottleneck diagnoser (pure Python stdlib).

Reads a CSV or JSON export of your published videos and classifies each video into
its exact optimization action bucket using channel-relative medians:
  - SCALE_SERIES          (>=2x views + strong CTR/retention -> turn into a series)
  - REPACKAGE_WINNER      (high retention/hold, low CTR -> change Title/Thumbnail!)
  - FIX_HOOK_OPENING      (high CTR, weak 30s hold -> tighten first 30s!)
  - FIX_BODY_PACING       (strong 30s hold, weak AVD% -> cut mid-video drag / add loops!)
  - IMPROVE_DISTRIBUTION  (strong CTR + strong retention, low impressions -> widen TAM/SEO!)
  - KILL_OR_PIVOT         (low CTR + low retention -> rethink premise or drop topic)
  - BASELINE_MONITOR      (mixed/healthy baseline)

Example:
  python3 diagnose_metrics.py my_channel_analytics.csv --format md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any, Iterable


def _parse_num(val: Any) -> float | None:
    if val is None or val == "":
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().lower().replace(",", "").replace("%", "").replace(" ", "")
    m = re.match(r"^([+-]?\d+(?:\.\d+)?)([kmb])?$", s)
    if not m:
        return None
    mult = {"k": 1e3, "m": 1e6, "b": 1e9}.get(m.group(2) or "", 1.0)
    return float(m.group(1)) * mult


def _pick(row: dict[str, Any], aliases: Iterable[str]) -> Any:
    lmap = {k.strip().lower(): v for k, v in row.items()}
    for a in aliases:
        if a in lmap and lmap[a] not in (None, ""):
            return lmap[a]
    return None


def _med(vals: list[float]) -> float | None:
    return round(statistics.median(vals), 2) if vals else None


ACTION_GUIDE = {
    "SCALE_SERIES": "Clone the winning structure into a named 3-part series; test adjacent topics.",
    "REPACKAGE_WINNER": "Retained viewers loved it — swap Thumbnail first, then Title (keep video intact).",
    "FIX_HOOK_OPENING": "Packaging worked, intro failed — trim fluff & confirm click in <3s on next videos (or edit intro).",
    "FIX_BODY_PACING": "Hook worked, middle sagged — inspect retention dip timestamp, add re-hooks/visual resets every 45-90s.",
    "IMPROVE_DISTRIBUTION": "Metrics beat baseline but reach is capped — broaden topic framing, test Browse angle or search terms.",
    "KILL_OR_PIVOT": "Weak click & weak hold — pause this sub-topic/angle unless radically reframed.",
    "BASELINE_MONITOR": "Within normal variance — mine comments for breakout sub-questions.",
}


def diagnose(path: Path) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(data, dict):
            data = data.get("videos") or data.get("items") or [data]
        rows = list(data)
    else:
        with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
            rows = list(csv.DictReader(f))

    items: list[dict[str, Any]] = []
    for r in rows:
        title = str(_pick(r, ["title", "video_title", "name"]) or "").strip()
        if not title:
            continue
        items.append(
            {
                "title": title,
                "views": _parse_num(_pick(r, ["views", "view_count", "plays"])),
                "impressions": _parse_num(_pick(r, ["impressions", "reach"])),
                "ctr_pct": _parse_num(_pick(r, ["ctr", "ctr_pct", "click_through_rate", "thumb_ctr"])),
                "hold_30s_pct": _parse_num(_pick(r, ["hold_30s", "hold_30s_pct", "intro_retention_pct", "retention_30s"])),
                "avd_pct": _parse_num(_pick(r, ["avg_view_pct", "avd_pct", "completion_pct", "retention_pct"])),
                "likes": _parse_num(_pick(r, ["likes", "like_count"])),
                "comments": _parse_num(_pick(r, ["comments", "comment_count"])),
                "saves": _parse_num(_pick(r, ["saves", "bookmarks"])),
                "shares": _parse_num(_pick(r, ["shares"])),
                "pillar": str(_pick(r, ["pillar", "category", "topic"]) or "").strip() or None,
                "published": str(_pick(r, ["published", "date", "upload_date"]) or "").strip() or None,
            }
        )

    if not items:
        return {"file": path.name, "error": "no_valid_rows"}

    med_views = _med([x["views"] for x in items if x["views"] is not None]) or 0.0
    med_imp = _med([x["impressions"] for x in items if x["impressions"] is not None])
    med_ctr = _med([x["ctr_pct"] for x in items if x["ctr_pct"] is not None])
    med_hold = _med([x["hold_30s_pct"] for x in items if x["hold_30s_pct"] is not None])
    med_avd = _med([x["avd_pct"] for x in items if x["avd_pct"] is not None])

    bucket_counts: dict[str, int] = {}
    for x in items:
        v_mult = round(x["views"] / med_views, 2) if (x["views"] is not None and med_views > 0) else None
        x["outlier_multiplier"] = v_mult
        eng = sum(k or 0 for k in (x["likes"], x["comments"], x["saves"], x["shares"]))
        x["engagement_rate_pct"] = round(eng / x["views"] * 100, 2) if (eng > 0 and x["views"]) else None

        ctr_hi = x["ctr_pct"] is not None and med_ctr is not None and x["ctr_pct"] >= med_ctr * 1.05
        ctr_lo = x["ctr_pct"] is not None and med_ctr is not None and x["ctr_pct"] <= med_ctr * 0.90
        hold_hi = x["hold_30s_pct"] is not None and med_hold is not None and x["hold_30s_pct"] >= med_hold * 1.02
        hold_lo = x["hold_30s_pct"] is not None and med_hold is not None and x["hold_30s_pct"] <= med_hold * 0.92
        avd_hi = x["avd_pct"] is not None and med_avd is not None and x["avd_pct"] >= med_avd * 1.03
        avd_lo = x["avd_pct"] is not None and med_avd is not None and x["avd_pct"] <= med_avd * 0.90
        imp_lo = x["impressions"] is not None and med_imp is not None and x["impressions"] <= med_imp * 0.70

        ret_hi = avd_hi or hold_hi
        ret_lo = avd_lo and (hold_lo or x["hold_30s_pct"] is None)

        if v_mult is not None and v_mult >= 2.0 and not ctr_lo and not avd_lo:
            diag, prio = "SCALE_SERIES", 1
        elif ret_hi and ctr_lo:
            diag, prio = "REPACKAGE_WINNER", 1
        elif ctr_hi and hold_lo:
            diag, prio = "FIX_HOOK_OPENING", 2
        elif (hold_hi or (x["hold_30s_pct"] is None and not ctr_lo)) and avd_lo:
            diag, prio = "FIX_BODY_PACING", 2
        elif (ctr_hi and ret_hi) and imp_lo:
            diag, prio = "IMPROVE_DISTRIBUTION", 2
        elif ctr_lo and ret_lo:
            diag, prio = "KILL_OR_PIVOT", 3
        elif v_mult is not None and v_mult >= 2.0:
            diag, prio = "SCALE_SERIES", 2
        elif v_mult is not None and v_mult <= 0.5 and x["ctr_pct"] is None and x["avd_pct"] is None:
            diag, prio = "KILL_OR_PIVOT", 3
        else:
            diag, prio = "BASELINE_MONITOR", 4

        x["diagnosis"] = diag
        x["priority"] = prio
        x["recommended_action"] = ACTION_GUIDE[diag]
        bucket_counts[diag] = bucket_counts.get(diag, 0) + 1

    items_sorted = sorted(items, key=lambda r: (r["priority"], -(r["outlier_multiplier"] or 0)))

    return {
        "file": path.name,
        "video_count": len(items),
        "channel_baselines": {
            "median_views": med_views,
            "median_impressions": med_imp,
            "median_ctr_pct": med_ctr,
            "median_hold_30s_pct": med_hold,
            "median_avd_pct": med_avd,
        },
        "diagnosis_summary": bucket_counts,
        "videos": items_sorted,
    }


def render_md(res: dict[str, Any]) -> str:
    if "error" in res:
        return f"# Optimization Diagnosis: `{res['file']}`\n\nError: `{res['error']}`\n"
    b = res["channel_baselines"]
    imp_s = f"{b['median_impressions']:,}" if b["median_impressions"] is not None else "n/a"
    ctr_s = f"{b['median_ctr_pct']}%" if b["median_ctr_pct"] is not None else "n/a"
    hold_s = f"{b['median_hold_30s_pct']}%" if b["median_hold_30s_pct"] is not None else "n/a"
    avd_s = f"{b['median_avd_pct']}%" if b["median_avd_pct"] is not None else "n/a"
    lines = [
        f"# Channel Performance & Bottleneck Diagnosis (`{res['file']}`)",
        f"- **Videos evaluated:** `{res['video_count']}`",
        f"- **Channel medians:** views `{b['median_views']:,}` | impressions `{imp_s}` | CTR `{ctr_s}` | 30s Hold `{hold_s}` | AVD `{avd_s}`",
        "",
        "## Diagnosis Bucket Summary",
    ]
    for k, v in sorted(res["diagnosis_summary"].items(), key=lambda kv: -kv[1]):
        lines.append(f"- **`{k}`:** {v} video(s) — {ACTION_GUIDE[k]}")

    lines += [
        "",
        "## Prioritized Optimization Queue",
        "| Prio | Diagnosis | Mult | Views | CTR% | 30s% | AVD% | Title | Next Action |",
        "| :---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- | :--- |",
    ]
    for r in res["videos"]:
        mult = f"{r['outlier_multiplier']}x" if r["outlier_multiplier"] is not None else "n/a"
        views = f"{int(r['views']):,}" if r["views"] is not None else "n/a"
        ctr = f"{r['ctr_pct']:.1f}" if r["ctr_pct"] is not None else "n/a"
        hold = f"{r['hold_30s_pct']:.1f}" if r["hold_30s_pct"] is not None else "n/a"
        avd = f"{r['avd_pct']:.1f}" if r["avd_pct"] is not None else "n/a"
        lines.append(f"| P{r['priority']} | `{r['diagnosis']}` | {mult} | {views} | {ctr} | {hold} | {avd} | {r['title']} | {r['recommended_action']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Diagnose post-publish video bottlenecks and output an optimization queue.")
    ap.add_argument("metrics_file", help="CSV or JSON export of your published videos.")
    ap.add_argument("--format", "-f", choices=["md", "json"], default="md")
    ap.add_argument("--output", "-o", help="Optional output path.")
    args = ap.parse_args()

    p = Path(args.metrics_file)
    if not p.exists():
        print(f"Error: file not found: {p}", file=sys.stderr)
        return 2

    res = diagnose(p)
    out = json.dumps(res, indent=2) if args.format == "json" else render_md(res)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
