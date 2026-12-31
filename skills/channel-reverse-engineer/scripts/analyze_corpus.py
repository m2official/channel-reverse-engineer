#!/usr/bin/env python3
"""Deterministic transcript and channel-metadata analyzer for channel reverse engineering.

Pure Python 3.10+ stdlib only (no external packages required).
Supports:
  - Transcripts: .srt, .vtt (dedupes rolling auto-captions), .txt/.md (timestamped or plain)
  - Metadata: .csv or .json lists of channel videos (flexible column/key aliases)
  - Outputs: JSON (--format json) or Markdown (--format md)

Examples:
  python3 analyze_corpus.py --transcripts video1.srt video2.vtt --videos videos.csv --format md
  python3 analyze_corpus.py --transcripts ./transcripts/ --format json -o analysis.json
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
        "can", "could", "did", "do", "does", "doing", "done", "down", "for", "from",
        "get", "got", "had", "has", "have", "having", "he", "her", "here", "hers",
        "him", "his", "how", "i", "if", "in", "into", "is", "it", "its", "just",
        "like", "ll", "m", "me", "more", "most", "my", "no", "not", "now", "of",
        "on", "one", "only", "or", "other", "our", "out", "over", "re", "s", "same",
        "she", "should", "so", "some", "such", "t", "than", "that", "the", "their",
        "them", "then", "there", "these", "they", "this", "those", "to", "too", "up",
        "us", "ve", "very", "was", "we", "were", "what", "when", "where", "which",
        "who", "will", "with", "would", "you", "your", "yours", "don", "didn", "doesn",
        "isn", "aren", "wasn", "weren", "won", "wouldn", "couldn", "shouldn", "about",
        "all", "also", "because", "even", "going", "gonna", "know", "make", "much",
        "really", "right", "see", "something", "thing", "things", "think", "time",
        "want", "way", "well", "yeah", "yes", "ok", "okay", "hey", "hi", "um", "uh",
    }
)

OPEN_LOOP_PATTERNS = [
    r"\bwait (?:until|till|for)\b",
    r"\bstick around\b",
    r"\bstay (?:until|till|tuned|with me)\b",
    r"\bby the end of this\b",
    r"\bin a (?:second|minute|moment)\b",
    r"\blater in (?:this|the) (?:video|episode)\b",
    r"\bcoming up\b",
    r"\bhere'?s (?:the|why|what|where) (?:catch|twist|secret|thing|problem|crazy part|wild part)\b",
    r"\bbut first\b",
    r"\bbefore (?:we|i) (?:get|jump|dive|show)\b",
    r"\bmost people (?:don'?t|miss|get this wrong|think)\b",
    r"\bnobody talks about\b",
    r"\bnumber \d+\b",
    r"\bthe real reason\b",
    r"\bspoiler\b",
    r"\bplot twist\b",
    r"\band it gets (?:worse|better|crazier|weirder)\b",
]

CONTRAST_WORDS = frozenset(
    {
        "but", "however", "actually", "instead", "except", "although", "though",
        "yet", "wrong", "myth", "lie", "stop", "never", "mistake", "twist", "problem",
    }
)

FILLER_PHRASES = [
    "um", "uh", "like", "literally", "basically", "actually", "honestly",
    "kind of", "sort of", "you know", "i mean", "right?", "just", "really",
]

CTA_PATTERNS = {
    "subscribe_follow": r"\b(?:subscribe|follow|hit the bell|turn on notifications)\b",
    "like_engage": r"\b(?:hit (?:the )?like|smash (?:the )?like|leave a like|thumbs up|drop a like|save this|bookmark)\b",
    "comment": r"\b(?:comment|let me know (?:in the comments|below)|drop .{0,20}below|tell me below)\b",
    "link_offer": r"\b(?:link in (?:the )?(?:bio|description)|check out|pinned comment|grab (?:my|the|your)|free (?:guide|template|checklist|pdf|course)|newsletter|waitlist|sign up|join (?:my|the|our))\b",
    "binge_next": r"\b(?:watch this next|next video|click here|on screen right now|playlist|part (?:two|2))\b",
    "sponsor": r"\b(?:sponsored by|thanks to .{0,25} for sponsoring|promo code|use code|discount)\b",
}

POWER_TITLE_WORDS = frozenset(
    {
        "secret", "secrets", "truth", "mistake", "mistakes", "stop", "never", "always",
        "worst", "best", "ultimate", "complete", "insane", "crazy", "genius", "brutal",
        "exposed", "revealed", "hack", "hacks", "cheat", "free", "fast", "proven",
        "destroyed", "changed", "killed", "died", "quit", "banned", "warning", "urgent",
    }
)

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
NUMBER_CUE_RE = re.compile(r"(?:\$\d[\d,.]*|\b\d+(?:\.\d+)?%|\b\d{1,3}(?:,\d{3})+\b|\b\d+\s*(?:x|days?|weeks?|months?|years?|hours?|minutes?|mins?|seconds?|secs?|steps?|ways?|tips?|rules?|dollar|dollars|million|billion|k|m)\b)", re.IGNORECASE)
INLINE_TAG_RE = re.compile(r"<[^>]+>")
TIMESTAMP_LINE_RE = re.compile(
    r"^(?:\[)?(?:(\d{1,2}):)?(\d{2}):(\d{2})(?:[.,](\d{1,3}))?(?:\])?\s*(?:[-–—:]\s*)?(.*)$"
)
SRT_RANGE_RE = re.compile(
    r"(?:(\d{1,2}):)?(\d{2}):(\d{2})[.,](\d{1,3})\s*-->\s*(?:(\d{1,2}):)?(\d{2}):(\d{2})[.,](\d{1,3})"
)


@dataclass
class Segment:
    start_sec: float | None
    end_sec: float | None
    text: str


def _to_seconds(h: str | None, m: str, s: str, ms: str | None = None) -> float:
    hours = int(h) if h else 0
    millis = int(ms.ljust(3, "0")[:3]) if ms else 0
    return hours * 3600 + int(m) * 60 + int(s) + millis / 1000.0


def _clean_caption_text(raw: str) -> str:
    text = INLINE_TAG_RE.sub("", raw)
    text = re.sub(r"\[(?:music|applause|laughter|inaudible|silence)\]", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&#39;|&apos;", "'", text)
    text = re.sub(r"&quot;", '"', text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _dedupe_rolling_segments(segments: list[Segment]) -> list[Segment]:
    """Removes overlapping lines commonly found in YouTube auto-generated VTT/SRT captions."""
    if not segments:
        return []
    cleaned: list[Segment] = []
    for seg in segments:
        txt = seg.text.strip()
        if not txt:
            continue
        if cleaned:
            prev = cleaned[-1].text
            if txt == prev:
                if seg.end_sec is not None:
                    cleaned[-1].end_sec = seg.end_sec
                continue
            if txt.startswith(prev):
                diff = txt[len(prev):].strip()
                if diff:
                    cleaned.append(Segment(seg.start_sec, seg.end_sec, diff))
                else:
                    cleaned[-1].end_sec = seg.end_sec
                continue
            # Check suffix/prefix overlap of 2+ words
            pw = prev.split()
            cw = txt.split()
            max_ov = min(len(pw), len(cw), 12)
            overlap = 0
            for k in range(max_ov, 1, -1):
                if [w.lower() for w in pw[-k:]] == [w.lower() for w in cw[:k]]:
                    overlap = k
                    break
            if overlap:
                remainder = " ".join(cw[overlap:]).strip()
                if remainder:
                    cleaned.append(Segment(seg.start_sec, seg.end_sec, remainder))
                continue
        cleaned.append(Segment(seg.start_sec, seg.end_sec, txt))
    return cleaned


def parse_transcript(path: Path) -> tuple[list[Segment], bool]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    suffix = path.suffix.lower()
    lines = raw.splitlines()
    segments: list[Segment] = []
    has_timestamps = False

    if suffix in {".srt", ".vtt"} or any(SRT_RANGE_RE.search(l) for l in lines[:30]):
        has_timestamps = True
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line or line.upper().startswith(("WEBVTT", "KIND:", "LANGUAGE:", "NOTE", "STYLE")):
                i += 1
                continue
            m = SRT_RANGE_RE.search(line)
            if m:
                start = _to_seconds(m.group(1), m.group(2), m.group(3), m.group(4))
                end = _to_seconds(m.group(5), m.group(6), m.group(7), m.group(8))
                i += 1
                buf = []
                while i < len(lines) and lines[i].strip() and not SRT_RANGE_RE.search(lines[i]):
                    buf.append(lines[i].strip())
                    i += 1
                txt = _clean_caption_text(" ".join(buf))
                if txt:
                    segments.append(Segment(start, end, txt))
                continue
            i += 1
        segments = _dedupe_rolling_segments(segments)
    else:
        ts_hits = sum(1 for l in lines[:40] if TIMESTAMP_LINE_RE.match(l.strip()))
        if ts_hits >= 2:
            has_timestamps = True
            pending_start: float | None = None
            buf: list[str] = []
            for line in lines:
                s = line.strip()
                if not s:
                    continue
                m = TIMESTAMP_LINE_RE.match(s)
                if m and (m.group(1) is not None or int(m.group(2)) < 600):
                    if buf and pending_start is not None:
                        segments.append(Segment(pending_start, None, _clean_caption_text(" ".join(buf))))
                        buf = []
                    pending_start = _to_seconds(m.group(1), m.group(2), m.group(3), m.group(4))
                    rest = m.group(5).strip()
                    if rest:
                        buf.append(rest)
                else:
                    buf.append(s)
            if buf:
                segments.append(Segment(pending_start, None, _clean_caption_text(" ".join(buf))))
            for idx in range(len(segments) - 1):
                if segments[idx].end_sec is None and segments[idx + 1].start_sec is not None:
                    segments[idx].end_sec = segments[idx + 1].start_sec
        else:
            cleaned = _clean_caption_text(raw)
            if cleaned:
                segments.append(Segment(None, None, cleaned))

    return segments, has_timestamps


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def extract_ngrams(tokens: list[str], n: int, top_k: int = 12, filter_stops: bool = True) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    for i in range(len(tokens) - n + 1):
        gram = tokens[i : i + n]
        if n == 1:
            if filter_stops and (gram[0] in STOPWORDS or len(gram[0]) < 3 or gram[0].isdigit()):
                continue
        else:
            if all(t in STOPWORDS for t in gram):
                continue
            if gram[0] in STOPWORDS and gram[-1] in STOPWORDS and n == 2:
                continue
        counts[" ".join(gram)] += 1
    min_count = 2
    items = [(k, v) for k, v in counts.most_common(top_k * 3) if v >= min_count][:top_k]
    return [{"phrase": k, "count": v} for k, v in items]


def _fmt_ts(sec: float | None) -> str:
    if sec is None:
        return "n/a"
    total = max(0, int(round(sec)))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _words_in_window(segments: list[Segment], start: float, end: float) -> list[str]:
    out: list[str] = []
    for seg in segments:
        if seg.start_sec is None:
            continue
        seg_end = seg.end_sec if seg.end_sec is not None else seg.start_sec + 2.0
        midpoint = (seg.start_sec + seg_end) / 2.0
        if start <= midpoint < end:
            out.extend(WORD_RE.findall(seg.text))
    return out


def _text_in_window(segments: list[Segment], start: float, end: float) -> str:
    parts: list[str] = []
    for seg in segments:
        if seg.start_sec is None:
            continue
        if start <= seg.start_sec < end:
            parts.append(seg.text)
    return " ".join(parts).strip()


def analyze_transcript(path: Path, default_wpm: float = 155.0) -> dict[str, Any]:
    segments, has_ts = parse_transcript(path)
    full_text = " ".join(seg.text for seg in segments).strip()
    words = WORD_RE.findall(full_text)
    lower_words = [w.lower() for w in words]
    word_count = len(words)

    if word_count == 0:
        return {"file": str(path), "error": "empty_transcript"}

    if has_ts:
        starts = [s.start_sec for s in segments if s.start_sec is not None]
        ends = [s.end_sec for s in segments if s.end_sec is not None]
        first_ts = min(starts) if starts else 0.0
        last_ts = max(ends) if ends else (max(starts) + 3.0 if starts else word_count / default_wpm * 60.0)
        duration_sec = max(1.0, last_ts - first_ts)
        duration_source = "timestamps"
    else:
        first_ts = 0.0
        duration_sec = max(1.0, word_count / default_wpm * 60.0)
        duration_source = f"estimated_at_{int(default_wpm)}_wpm"

    duration_min = duration_sec / 60.0
    overall_wpm = round(word_count / duration_min, 1)

    # Sentences
    sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(full_text) if WORD_RE.search(s)]
    sent_lengths = [len(WORD_RE.findall(s)) for s in sentences] or [word_count]
    sent_lengths_sorted = sorted(sent_lengths)
    p90_idx = min(len(sent_lengths_sorted) - 1, int(math.floor(0.9 * len(sent_lengths_sorted))))

    # Readability
    syllables = sum(count_syllables(w) for w in words)
    avg_wps = word_count / max(1, len(sentences))
    avg_spw = syllables / max(1, word_count)
    flesch_ease = round(206.835 - 1.015 * avg_wps - 84.6 * avg_spw, 1)
    fk_grade = round(max(0.0, 0.39 * avg_wps + 11.8 * avg_spw - 15.59), 1)

    # Hook windows
    if has_ts:
        hook_3s_text = _text_in_window(segments, first_ts, first_ts + 4.0) or " ".join(words[:10])
        hook_15s_text = _text_in_window(segments, first_ts, first_ts + 15.0) or " ".join(words[:38])
        hook_30s_text = _text_in_window(segments, first_ts, first_ts + 30.0) or " ".join(words[:75])
        w_0_15 = len(_words_in_window(segments, first_ts, first_ts + 15.0))
        w_15_30 = len(_words_in_window(segments, first_ts + 15.0, first_ts + 30.0))
        w_30_60 = len(_words_in_window(segments, first_ts + 30.0, first_ts + 60.0))
        w_last_30 = len(_words_in_window(segments, max(first_ts, first_ts + duration_sec - 30.0), first_ts + duration_sec))
        pacing_windows = {
            "0_15s_wpm": round(w_0_15 / 0.25, 1) if duration_sec >= 15 else None,
            "15_30s_wpm": round(w_15_30 / 0.25, 1) if duration_sec >= 30 else None,
            "30_60s_wpm": round(w_30_60 / 0.5, 1) if duration_sec >= 60 else None,
            "last_30s_wpm": round(w_last_30 / 0.5, 1) if duration_sec >= 45 else None,
        }
    else:
        hook_3s_text = " ".join(words[:8])
        hook_15s_text = " ".join(words[:39])
        hook_30s_text = " ".join(words[:78])
        pacing_windows = {"note": "no_timestamps_available"}

    # Pronouns
    you_cnt = sum(1 for w in lower_words if w in {"you", "your", "yours", "yourself"})
    i_cnt = sum(1 for w in lower_words if w in {"i", "me", "my", "mine", "myself"})
    we_cnt = sum(1 for w in lower_words if w in {"we", "us", "our", "ours", "ourselves"})
    you_to_i = round(you_cnt / i_cnt, 2) if i_cnt > 0 else (float(you_cnt) if you_cnt else 0.0)

    # Questions & specificity
    q_count = full_text.count("?")
    hook_has_question = "?" in hook_30s_text
    number_cues = NUMBER_CUE_RE.findall(full_text)
    contrast_cnt = sum(1 for w in lower_words if w in CONTRAST_WORDS)

    # Open loops
    open_loop_hits: list[dict[str, Any]] = []
    for pat in OPEN_LOOP_PATTERNS:
        for m in re.finditer(pat, full_text, flags=re.IGNORECASE):
            start_idx = max(0, m.start() - 25)
            end_idx = min(len(full_text), m.end() + 45)
            snippet = full_text[start_idx:end_idx].strip()
            ts_label = "n/a"
            if has_ts:
                ratio = m.start() / max(1, len(full_text))
                ts_label = _fmt_ts(first_ts + ratio * duration_sec)
            open_loop_hits.append({"phrase": m.group(0), "approx_ts": ts_label, "context": snippet})

    # CTAs
    cta_hits: dict[str, list[dict[str, str]]] = {}
    for cta_type, pat in CTA_PATTERNS.items():
        matches = []
        for m in re.finditer(pat, full_text, flags=re.IGNORECASE):
            pct = round(m.start() / max(1, len(full_text)) * 100, 1)
            ts_label = _fmt_ts(first_ts + (m.start() / max(1, len(full_text))) * duration_sec) if has_ts else "n/a"
            matches.append({"match": m.group(0), "position_pct": f"{pct}%", "approx_ts": ts_label})
        if matches:
            cta_hits[cta_type] = matches[:8]

    # Fillers
    filler_counts: dict[str, int] = {}
    full_lower = full_text.lower()
    for fp in FILLER_PHRASES:
        if fp.endswith("?"):
            c = full_lower.count(fp)
        else:
            c = len(re.findall(rf"\b{re.escape(fp)}\b", full_lower))
        if c > 0:
            filler_counts[fp] = c

    # Lexical diversity
    unique_words = len(set(lower_words))
    ttr = round(unique_words / word_count, 3)
    root_ttr = round(unique_words / math.sqrt(word_count), 2)

    # Pacing timeline buckets (30s buckets when timestamped and >= 90s)
    pacing_spikes: list[dict[str, Any]] = []
    if has_ts and duration_sec >= 90:
        bucket_sec = 30.0
        bucket_wpms: list[tuple[float, float]] = []
        t = first_ts
        while t < first_ts + duration_sec:
            wc = len(_words_in_window(segments, t, t + bucket_sec))
            bwpm = wc * (60.0 / bucket_sec)
            if wc > 0:
                bucket_wpms.append((t, bwpm))
            t += bucket_sec
        if len(bucket_wpms) >= 3:
            med_b = statistics.median(v for _, v in bucket_wpms)
            for ts, bwpm in bucket_wpms:
                if med_b > 0 and (bwpm >= med_b * 1.3 or bwpm <= med_b * 0.65):
                    pacing_spikes.append(
                        {
                            "timestamp": _fmt_ts(ts),
                            "wpm": round(bwpm, 1),
                            "vs_median": round(bwpm / med_b, 2),
                            "signal": "energy_spike" if bwpm > med_b else "dramatic_pause_or_visual_beat",
                        }
                    )

    return {
        "file": path.name,
        "duration_sec": round(duration_sec, 1),
        "duration_formatted": _fmt_ts(duration_sec),
        "duration_source": duration_source,
        "word_count": word_count,
        "sentence_count": len(sentences),
        "overall_wpm": overall_wpm,
        "pacing_windows": pacing_windows,
        "pacing_spikes": pacing_spikes[:10],
        "hook_forensics": {
            "first_3s_excerpt": hook_3s_text,
            "first_15s_excerpt": hook_15s_text,
            "first_30s_excerpt": hook_30s_text,
            "hook_has_question": hook_has_question,
            "hook_has_number": bool(NUMBER_CUE_RE.search(hook_30s_text)),
        },
        "sentence_rhythm": {
            "mean_words": round(statistics.mean(sent_lengths), 1),
            "median_words": round(statistics.median(sent_lengths), 1),
            "p90_words": sent_lengths_sorted[p90_idx],
            "short_punchy_pct": round(sum(1 for l in sent_lengths if l <= 6) / len(sent_lengths) * 100, 1),
            "long_complex_pct": round(sum(1 for l in sent_lengths if l >= 22) / len(sent_lengths) * 100, 1),
        },
        "readability": {
            "flesch_reading_ease": flesch_ease,
            "flesch_kincaid_grade": fk_grade,
        },
        "pronoun_fingerprint": {
            "you_per_100w": round(you_cnt / word_count * 100, 2),
            "i_per_100w": round(i_cnt / word_count * 100, 2),
            "we_per_100w": round(we_cnt / word_count * 100, 2),
            "you_to_i_ratio": you_to_i,
        },
        "rhetorical_signals": {
            "question_count": q_count,
            "questions_per_min": round(q_count / duration_min, 2),
            "contrast_words_per_100w": round(contrast_cnt / word_count * 100, 2),
            "number_specificity_count": len(number_cues),
            "number_specificity_per_min": round(len(number_cues) / duration_min, 2),
            "open_loop_count": len(open_loop_hits),
            "open_loops_sample": open_loop_hits[:10],
        },
        "cta_forensics": cta_hits,
        "filler_words": {
            "total": sum(filler_counts.values()),
            "per_100w": round(sum(filler_counts.values()) / word_count * 100, 2),
            "breakdown": dict(sorted(filler_counts.items(), key=lambda x: x[1], reverse=True)[:10]),
        },
        "lexical_diversity": {"ttr": ttr, "root_ttr": root_ttr, "unique_words": unique_words},
        "top_unigrams": extract_ngrams(lower_words, 1, 12, filter_stops=True),
        "top_bigrams": extract_ngrams(lower_words, 2, 10),
        "top_trigrams": extract_ngrams(lower_words, 3, 8),
        "top_fourgrams": extract_ngrams(lower_words, 4, 6),
        "_lower_words": lower_words,
    }


def _parse_number(val: Any) -> float | None:
    if val is None or val == "":
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().lower().replace(",", "").replace(" ", "")
    s = re.sub(r"(views|likes|comments|plays)$", "", s)
    m = re.match(r"^([+-]?\d+(?:\.\d+)?)([kmb])?$", s)
    if not m:
        return None
    num = float(m.group(1))
    mult = {"k": 1e3, "m": 1e6, "b": 1e9}.get(m.group(2) or "", 1.0)
    return num * mult


def _parse_duration(val: Any) -> float | None:
    if val is None or val == "":
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if re.match(r"^\d+(?:\.\d+)?$", s):
        return float(s)
    # ISO 8601 PT1H2M3S
    m_iso = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", s, flags=re.IGNORECASE)
    if m_iso and any(m_iso.groups()):
        return int(m_iso.group(1) or 0) * 3600 + int(m_iso.group(2) or 0) * 60 + int(m_iso.group(3) or 0)
    # HH:MM:SS or MM:SS
    m_clk = re.match(r"^(?:(\d+):)?(\d{1,2}):(\d{2})$", s)
    if m_clk:
        return int(m_clk.group(1) or 0) * 3600 + int(m_clk.group(2)) * 60 + int(m_clk.group(3))
    # 1h2m3s
    m_hms = re.match(r"^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$", s.lower())
    if m_hms and any(m_hms.groups()):
        return int(m_hms.group(1) or 0) * 3600 + int(m_hms.group(2) or 0) * 60 + int(m_hms.group(3) or 0)
    return None


def _parse_date(val: Any) -> dt.date | None:
    if not val:
        return None
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S"):
        try:
            return dt.datetime.strptime(s[:19], fmt).date()
        except ValueError:
            continue
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def _pick_key(row: dict[str, Any], aliases: Iterable[str]) -> Any:
    lower_map = {k.strip().lower(): v for k, v in row.items()}
    for a in aliases:
        if a in lower_map and lower_map[a] not in (None, ""):
            return lower_map[a]
    return None


def analyze_videos(path: Path) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(data, dict):
            data = data.get("videos") or data.get("items") or [data]
        rows = list(data)
    else:
        with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
            rows = list(csv.DictReader(f))

    records: list[dict[str, Any]] = []
    for r in rows:
        title = str(_pick_key(r, ["title", "name", "video_title", "hook"]) or "").strip()
        if not title:
            continue
        views = _parse_number(_pick_key(r, ["views", "view_count", "plays", "play_count"]))
        likes = _parse_number(_pick_key(r, ["likes", "like_count"]))
        comments = _parse_number(_pick_key(r, ["comments", "comment_count"]))
        dur = _parse_duration(_pick_key(r, ["duration", "duration_sec", "duration_seconds", "length"]))
        pub = _parse_date(_pick_key(r, ["published", "upload_date", "date", "published_at"]))
        url = str(_pick_key(r, ["url", "link", "video_url"]) or "").strip()
        pillar = str(_pick_key(r, ["pillar", "category", "topic", "format"]) or "").strip()
        records.append(
            {
                "title": title,
                "views": views,
                "likes": likes,
                "comments": comments,
                "duration_sec": dur,
                "date": pub,
                "url": url,
                "pillar": pillar,
            }
        )

    if not records:
        return {"file": str(path), "error": "no_valid_video_rows"}

    view_vals = sorted(r["views"] for r in records if r["views"] is not None)
    median_views = statistics.median(view_vals) if view_vals else 0.0
    mean_views = statistics.mean(view_vals) if view_vals else 0.0
    trimmed_views = (
        statistics.mean(view_vals[1:-1]) if len(view_vals) >= 5 else mean_views
    )

    for r in records:
        if r["views"] is not None and median_views > 0:
            mult = round(r["views"] / median_views, 2)
            r["outlier_multiplier"] = mult
            if mult >= 5.0:
                r["tier"] = "viral_5x+"
            elif mult >= 3.0:
                r["tier"] = "breakout_3x+"
            elif mult >= 2.0:
                r["tier"] = "notable_2x+"
            elif mult <= 0.5:
                r["tier"] = "underperformer_<=0.5x"
            else:
                r["tier"] = "baseline"
        else:
            r["outlier_multiplier"] = None
            r["tier"] = "unknown"
        r["like_rate_pct"] = round(r["likes"] / r["views"] * 100, 2) if (r["likes"] and r["views"]) else None
        r["comment_rate_pct"] = round(r["comments"] / r["views"] * 100, 3) if (r["comments"] and r["views"]) else None

    # Title forensics
    titles = [r["title"] for r in records]
    t_chars = [len(t) for t in titles]
    t_words = [len(WORD_RE.findall(t)) for t in titles]
    pct = lambda cond: round(sum(1 for t in titles if cond(t)) / len(titles) * 100, 1)
    starter_bigrams = Counter(
        " ".join(w.lower() for w in WORD_RE.findall(t)[:2]) for t in titles if len(WORD_RE.findall(t)) >= 2
    )

    # Keyword lift (outlier vs non-outlier)
    high_kw: Counter[str] = Counter()
    low_kw: Counter[str] = Counter()
    for r in records:
        toks = set(w.lower() for w in WORD_RE.findall(r["title"]) if w.lower() not in STOPWORDS and len(w) > 2)
        if r["outlier_multiplier"] and r["outlier_multiplier"] >= 1.8:
            high_kw.update(toks)
        elif r["outlier_multiplier"] and r["outlier_multiplier"] <= 0.8:
            low_kw.update(toks)

    # Upload cadence
    dates = sorted(r["date"] for r in records if r["date"] is not None)
    cadence: dict[str, Any] = {}
    if len(dates) >= 2:
        gaps = [(dates[i] - dates[i - 1]).days for i in range(1, len(dates)) if (dates[i] - dates[i - 1]).days >= 0]
        total_days = max(1, (dates[-1] - dates[0]).days)
        cadence = {
            "date_range": f"{dates[0].isoformat()} to {dates[-1].isoformat()}",
            "median_days_between_uploads": round(statistics.median(gaps), 1) if gaps else None,
            "mean_days_between_uploads": round(statistics.mean(gaps), 1) if gaps else None,
            "uploads_per_week": round(len(dates) / (total_days / 7.0), 2),
        }

    # Duration buckets
    dur_buckets: dict[str, list[float]] = {}
    for r in records:
        d = r["duration_sec"]
        m = r["outlier_multiplier"]
        if d is None or m is None:
            continue
        if d < 60:
            b = "<60s (short)"
        elif d < 300:
            b = "1-5m"
        elif d < 720:
            b = "5-12m"
        elif d < 1500:
            b = "12-25m"
        else:
            b = "25m+"
        dur_buckets.setdefault(b, []).append(m)
    duration_perf = {
        k: {"count": len(v), "median_outlier_x": round(statistics.median(v), 2)}
        for k, v in dur_buckets.items()
    }

    # Pillar breakdown if annotated
    pillar_perf: dict[str, dict[str, Any]] = {}
    for r in records:
        if r["pillar"]:
            entry = pillar_perf.setdefault(r["pillar"], {"count": 0, "multipliers": []})
            entry["count"] += 1
            if r["outlier_multiplier"] is not None:
                entry["multipliers"].append(r["outlier_multiplier"])
    pillar_summary = {
        k: {
            "count": v["count"],
            "share_pct": round(v["count"] / len(records) * 100, 1),
            "median_outlier_x": round(statistics.median(v["multipliers"]), 2) if v["multipliers"] else None,
        }
        for k, v in pillar_perf.items()
    }

    def _serialize(r: dict[str, Any]) -> dict[str, Any]:
        return {
            "title": r["title"],
            "views": int(r["views"]) if r["views"] is not None else None,
            "outlier_multiplier": r["outlier_multiplier"],
            "tier": r["tier"],
            "duration": _fmt_ts(r["duration_sec"]) if r["duration_sec"] is not None else None,
            "date": r["date"].isoformat() if r["date"] else None,
            "like_rate_pct": r["like_rate_pct"],
            "comment_rate_pct": r["comment_rate_pct"],
            "pillar": r["pillar"] or None,
            "url": r["url"] or None,
        }

    ranked = sorted(
        [r for r in records if r["outlier_multiplier"] is not None],
        key=lambda x: x["outlier_multiplier"],
        reverse=True,
    )

    return {
        "file": path.name,
        "video_count": len(records),
        "view_stats": {
            "median_views": round(median_views, 1),
            "mean_views": round(mean_views, 1),
            "trimmed_mean_views": round(trimmed_views, 1),
            "min_views": int(view_vals[0]) if view_vals else None,
            "max_views": int(view_vals[-1]) if view_vals else None,
            "outlier_2x_plus_count": sum(1 for r in records if (r["outlier_multiplier"] or 0) >= 2.0),
            "breakout_3x_plus_count": sum(1 for r in records if (r["outlier_multiplier"] or 0) >= 3.0),
        },
        "cadence": cadence,
        "title_forensics": {
            "avg_chars": round(statistics.mean(t_chars), 1),
            "median_chars": round(statistics.median(t_chars), 1),
            "avg_words": round(statistics.mean(t_words), 1),
            "pct_with_numbers": pct(lambda t: bool(re.search(r"\d", t))),
            "pct_with_questions": pct(lambda t: "?" in t),
            "pct_with_brackets_or_parens": pct(lambda t: bool(re.search(r"[\[\]()]", t))),
            "pct_with_allcaps_word": pct(lambda t: bool(re.search(r"\b[A-Z]{3,}\b", t))),
            "pct_with_power_words": pct(
                lambda t: any(w.lower() in POWER_TITLE_WORDS for w in WORD_RE.findall(t))
            ),
            "top_starter_bigrams": [{"starter": k, "count": v} for k, v in starter_bigrams.most_common(8) if v >= 2],
            "high_outlier_keywords": [{"word": k, "count": v} for k, v in high_kw.most_common(10)],
            "low_outlier_keywords": [{"word": k, "count": v} for k, v in low_kw.most_common(10)],
        },
        "duration_performance": duration_perf,
        "pillar_summary": pillar_summary,
        "top_outliers": [_serialize(r) for r in ranked[:10]],
        "bottom_underperformers": [_serialize(r) for r in ranked[-5:]],
    }


def aggregate_corpus(transcript_results: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [r for r in transcript_results if "error" not in r]
    if not valid:
        return {}
    wpms = [r["overall_wpm"] for r in valid]
    grades = [r["readability"]["flesch_kincaid_grade"] for r in valid]
    y2i = [r["pronoun_fingerprint"]["you_to_i_ratio"] for r in valid]
    open_l = [r["rhetorical_signals"]["open_loop_count"] for r in valid]

    # Shared bigrams/trigrams across videos (signature catchphrases)
    doc_freq_bi: Counter[str] = Counter()
    doc_freq_tri: Counter[str] = Counter()
    all_words: list[str] = []
    for r in valid:
        lw = r.pop("_lower_words", [])
        all_words.extend(lw)
        bi_set = {" ".join(lw[i : i + 2]) for i in range(len(lw) - 1) if not (lw[i] in STOPWORDS and lw[i + 1] in STOPWORDS)}
        tri_set = {" ".join(lw[i : i + 3]) for i in range(len(lw) - 2) if not all(w in STOPWORDS for w in lw[i : i + 3])}
        doc_freq_bi.update(bi_set)
        doc_freq_tri.update(tri_set)

    shared_bi = [{"phrase": k, "video_count": v} for k, v in doc_freq_bi.most_common(15) if v >= min(2, len(valid))]
    shared_tri = [{"phrase": k, "video_count": v} for k, v in doc_freq_tri.most_common(12) if v >= min(2, len(valid))]

    return {
        "transcript_count": len(valid),
        "median_wpm": round(statistics.median(wpms), 1),
        "wpm_range": [min(wpms), max(wpms)],
        "median_fk_grade": round(statistics.median(grades), 1),
        "median_you_to_i_ratio": round(statistics.median(y2i), 2),
        "avg_open_loops_per_video": round(statistics.mean(open_l), 1),
        "shared_bigrams_across_videos": shared_bi if len(valid) > 1 else [],
        "shared_trigrams_across_videos": shared_tri if len(valid) > 1 else [],
        "corpus_top_unigrams": extract_ngrams(all_words, 1, 15, filter_stops=True),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = ["# Quantitative Channel Corpus Analysis", ""]
    if report.get("videos"):
        v = report["videos"]
        if "error" not in v:
            vs = v["view_stats"]
            view_range = (
                f"`{vs['min_views']:,}` – `{vs['max_views']:,}`"
                if vs["min_views"] is not None and vs["max_views"] is not None
                else "n/a"
            )
            lines += [
                f"## Video Metadata & Outlier Forensics (`{v['file']}`)",
                f"- **Videos analyzed:** {v['video_count']}",
                f"- **Views:** median `{vs['median_views']:,}` | mean `{vs['mean_views']:,}` | trimmed mean `{vs['trimmed_mean_views']:,}` | range {view_range}",
                f"- **Outliers:** `{vs['outlier_2x_plus_count']}` videos ≥2x median | `{vs['breakout_3x_plus_count']}` videos ≥3x median",
            ]
            if v.get("cadence"):
                c = v["cadence"]
                lines.append(
                    f"- **Cadence:** `{c['uploads_per_week']}` uploads/week | median gap `{c['median_days_between_uploads']}` days (`{c['date_range']}`)"
                )
            tf = v["title_forensics"]
            lines += [
                "",
                "### Title Forensics",
                f"- Avg length: `{tf['avg_chars']}` chars (`{tf['avg_words']}` words) | Numbers: `{tf['pct_with_numbers']}%` | Questions: `{tf['pct_with_questions']}%` | Brackets: `{tf['pct_with_brackets_or_parens']}%` | ALL-CAPS word: `{tf['pct_with_allcaps_word']}%` | Power words: `{tf['pct_with_power_words']}%`",
            ]
            if tf["top_starter_bigrams"]:
                lines.append("- Repeated title starters: " + ", ".join(f"`{x['starter']}` ({x['count']})" for x in tf["top_starter_bigrams"]))
            if tf["high_outlier_keywords"]:
                lines.append("- High-outlier title keywords: " + ", ".join(f"`{x['word']}` ({x['count']})" for x in tf["high_outlier_keywords"]))
            if v["duration_performance"]:
                lines += ["", "### Duration vs. Median Outlier Multiplier", "| Bucket | Videos | Median Multiplier |", "| :--- | ---: | ---: |"]
                for b, st in v["duration_performance"].items():
                    lines.append(f"| {b} | {st['count']} | {st['median_outlier_x']}x |")
            if v["pillar_summary"]:
                lines += ["", "### Annotated Pillar Performance", "| Pillar | Videos | Share | Median Multiplier |", "| :--- | ---: | ---: | ---: |"]
                for p, st in v["pillar_summary"].items():
                    lines.append(f"| {p} | {st['count']} | {st['share_pct']}% | {st['median_outlier_x']}x |")
            lines += ["", "### Top Outliers", "| Multiplier | Views | Duration | Title |", "| ---: | ---: | :--- | :--- |"]
            for o in v["top_outliers"]:
                v_fmt = f"{o['views']:,}" if o["views"] is not None else "n/a"
                lines.append(f"| **{o['outlier_multiplier']}x** | {v_fmt} | {o['duration'] or 'n/a'} | {o['title']} |")
            lines.append("")

    if report.get("corpus_summary"):
        cs = report["corpus_summary"]
        lines += [
            "## Transcript Corpus Fingerprint",
            f"- **Transcripts analyzed:** {cs['transcript_count']}",
            f"- **Median pacing:** `{cs['median_wpm']}` WPM (range `{cs['wpm_range'][0]}`–`{cs['wpm_range'][1]}`)",
            f"- **Median reading level:** Grade `{cs['median_fk_grade']}` | **You:I ratio:** `{cs['median_you_to_i_ratio']}` | **Avg open loops/video:** `{cs['avg_open_loops_per_video']}`",
        ]
        if cs["shared_bigrams_across_videos"]:
            lines.append("- **Shared bigrams across videos:** " + ", ".join(f"`{x['phrase']}` ({x['video_count']} vids)" for x in cs["shared_bigrams_across_videos"][:10]))
        if cs["shared_trigrams_across_videos"]:
            lines.append("- **Shared trigrams across videos:** " + ", ".join(f"`{x['phrase']}` ({x['video_count']} vids)" for x in cs["shared_trigrams_across_videos"][:8]))
        lines.append("")

    for t in report.get("transcripts", []):
        if "error" in t:
            lines.append(f"### `{t['file']}` — Error: {t['error']}")
            continue
        lines += [
            f"## Transcript Teardown: `{t['file']}`",
            f"- **Duration:** `{t['duration_formatted']}` ({t['duration_source']}) | **Words:** `{t['word_count']}` | **WPM:** `{t['overall_wpm']}`",
            f"- **Readability:** Flesch Ease `{t['readability']['flesch_reading_ease']}` | Grade `{t['readability']['flesch_kincaid_grade']}` | **Lexical TTR:** `{t['lexical_diversity']['ttr']}` (Root `{t['lexical_diversity']['root_ttr']}`)",
            f"- **Sentence rhythm:** mean `{t['sentence_rhythm']['mean_words']}`w | median `{t['sentence_rhythm']['median_words']}`w | p90 `{t['sentence_rhythm']['p90_words']}`w | short (≤6w) `{t['sentence_rhythm']['short_punchy_pct']}%` | long (≥22w) `{t['sentence_rhythm']['long_complex_pct']}%`",
            f"- **Pronouns/100w:** you `{t['pronoun_fingerprint']['you_per_100w']}` | I `{t['pronoun_fingerprint']['i_per_100w']}` | we `{t['pronoun_fingerprint']['we_per_100w']}` | You:I `{t['pronoun_fingerprint']['you_to_i_ratio']}`",
            f"- **Rhetorical signals:** `{t['rhetorical_signals']['question_count']}` questions (`{t['rhetorical_signals']['questions_per_min']}/min`) | contrast `{t['rhetorical_signals']['contrast_words_per_100w']}/100w` | numbers/proof `{t['rhetorical_signals']['number_specificity_count']}` (`{t['rhetorical_signals']['number_specificity_per_min']}/min`) | open loops `{t['rhetorical_signals']['open_loop_count']}`",
            f"- **Hook (0–3s):** \"{t['hook_forensics']['first_3s_excerpt']}\"",
            f"- **Hook (0–15s):** \"{t['hook_forensics']['first_15s_excerpt']}\"",
            f"- **Hook flags:** question=`{t['hook_forensics']['hook_has_question']}`, number/specificity=`{t['hook_forensics']['hook_has_number']}`",
        ]
        if t["pacing_windows"] and "note" not in t["pacing_windows"]:
            pw = t["pacing_windows"]
            lines.append(
                f"- **Pacing windows (WPM):** 0–15s `{pw['0_15s_wpm']}` | 15–30s `{pw['15_30s_wpm']}` | 30–60s `{pw['30_60s_wpm']}` | last 30s `{pw['last_30s_wpm']}`"
            )
        if t["cta_forensics"]:
            cta_str = "; ".join(
                f"{k} ({', '.join(x['approx_ts'] if x['approx_ts'] != 'n/a' else x['position_pct'] for x in v)})"
                for k, v in t["cta_forensics"].items()
            )
            lines.append(f"- **CTAs detected:** {cta_str}")
        if t["top_bigrams"]:
            lines.append("- **Top bigrams:** " + ", ".join(f"`{x['phrase']}` ({x['count']})" for x in t["top_bigrams"][:8]))
        if t["top_trigrams"]:
            lines.append("- **Top trigrams:** " + ", ".join(f"`{x['phrase']}` ({x['count']})" for x in t["top_trigrams"][:6]))
        if t["filler_words"]["breakdown"]:
            lines.append("- **Fillers/hedges:** " + ", ".join(f"`{k}` ({v})" for k, v in list(t["filler_words"]["breakdown"].items())[:6]))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _collect_transcript_paths(inputs: list[str]) -> list[Path]:
    paths: list[Path] = []
    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            for ext in ("*.srt", "*.vtt", "*.txt", "*.md"):
                paths.extend(sorted(p.glob(ext)))
        elif p.exists():
            paths.append(p)
        else:
            print(f"Warning: transcript path not found: {raw}", file=sys.stderr)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze competitor transcripts and video metadata deterministically.")
    parser.add_argument("--transcripts", "-t", nargs="*", default=[], help="Transcript files (.srt, .vtt, .txt, .md) or directories.")
    parser.add_argument("--videos", "-v", help="Video metadata file (.csv or .json) for outlier and title analysis.")
    parser.add_argument("--default-wpm", type=float, default=155.0, help="Fallback WPM for estimating duration on untimestamped text.")
    parser.add_argument("--format", "-f", choices=["json", "md"], default="md", help="Output format.")
    parser.add_argument("--output", "-o", help="Optional output file path (defaults to stdout).")
    args = parser.parse_args()

    if not args.transcripts and not args.videos:
        parser.error("Provide at least one of --transcripts or --videos.")

    report: dict[str, Any] = {}
    if args.videos:
        vpath = Path(args.videos)
        if not vpath.exists():
            print(f"Error: videos file not found: {vpath}", file=sys.stderr)
            return 2
        report["videos"] = analyze_videos(vpath)

    tpaths = _collect_transcript_paths(args.transcripts)
    if tpaths:
        t_results = [analyze_transcript(p, default_wpm=args.default_wpm) for p in tpaths]
        report["corpus_summary"] = aggregate_corpus(t_results)
        # Ensure _lower_words removed even if partial error occurred
        for r in t_results:
            r.pop("_lower_words", None)
        report["transcripts"] = t_results

    rendered = json.dumps(report, indent=2) if args.format == "json" else render_markdown(report)
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
