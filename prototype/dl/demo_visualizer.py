"""CI-safe interactive HTML5/SVG Demo Showcase generator for LMGC cue sheets.

Reads one or more ``*_cue_sheet.json`` files (with ``cues`` and optional
``predictive_envelope_5hz``) and emits a self-contained HTML5/SVG dashboard
visualizing:
  - Conformal ``[q10_low, q50_mid, q90_high]`` experience envelopes
  - ``u_policy`` haptic control output
  - ``climax_prob_3s`` anticipation curves
  - Clip novelty scores
  - Governor-capped ``1..5`` pulse timelines across OW2 and Fortnite clips

Dependencies: Python stdlib + numpy only (no cv2, torch, or matplotlib).
"""

from __future__ import annotations

import argparse
import glob
import html
import json
import math
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np


DEFAULT_OUTPUT_PATH = Path(r"C:\Users\zone\Downloads\ow2-public-gameplay\demo_showcase.html")


def infer_game_from_name(name: str) -> str:
    """Infer game title from a cue sheet filename or source label."""
    lower = name.lower()
    if lower.startswith("ow2") or "overwatch" in lower or "_ow2_" in lower:
        return "Overwatch 2"
    if lower.startswith("fn_") or "fortnite" in lower or "_fn_" in lower:
        return "Fortnite"
    return "Other"


def governor_cap_pulse(intensity_0_20: float, max_cap: int = 5) -> int:
    """Map raw 0..20 cue intensity to a Governor-capped 1..5 pulse level."""
    val = float(intensity_0_20)
    if not math.isfinite(val) or val <= 0.0:
        return 0
    scaled = math.ceil(val / 4.0)
    return int(np.clip(scaled, 1, max_cap))


def load_cue_sheet(path: str | Path) -> dict[str, Any]:
    """Load and normalize a single ``*_cue_sheet.json`` file."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)

    clip_name = file_path.stem
    if clip_name.endswith("_cue_sheet"):
        clip_name = clip_name[: -len("_cue_sheet")]

    game = str(raw.get("game") or infer_game_from_name(file_path.name))
    duration_sec = float(raw.get("clip_duration_sec") or 0.0)
    primary_event = str(raw.get("primary_event") or "unknown")
    novelty_score = float(raw.get("novelty_score") or 0.0)

    raw_cues = raw.get("cues") or []
    cues: list[dict[str, Any]] = []
    for cue in raw_cues:
        offset_sec = float(cue.get("offset_sec", 0.0))
        raw_int = float(cue.get("recommended_intensity_0_20", 0.0))
        gov_level = governor_cap_pulse(raw_int, max_cap=5)
        cues.append(
            {
                "offset_sec": round(offset_sec, 4),
                "event_type": str(cue.get("event_type", "event")),
                "source": str(cue.get("source", "unknown")),
                "confidence": round(float(cue.get("confidence", 0.0)), 4),
                "recommended_intensity_0_20": round(raw_int, 2),
                "recommended_duration_sec": float(cue.get("recommended_duration_sec", 1.0)),
                "governor_level_1_5": gov_level,
            }
        )
    cues.sort(key=lambda c: c["offset_sec"])

    raw_env = raw.get("predictive_envelope_5hz") or []
    envelope: list[dict[str, float]] = []
    for pt in raw_env:
        envelope.append(
            {
                "t_sec": round(float(pt.get("t_sec", 0.0)), 4),
                "q10_low": round(float(pt.get("q10_low", 0.0)), 5),
                "q50_mid": round(float(pt.get("q50_mid", 0.0)), 5),
                "q90_high": round(float(pt.get("q90_high", 0.0)), 5),
                "u_policy": round(float(pt.get("u_policy", 0.0)), 5),
                "climax_prob_3s": round(float(pt.get("climax_prob_3s", 0.0)), 5),
            }
        )
    envelope.sort(key=lambda p: p["t_sec"])

    if duration_sec <= 0.0:
        max_t = 0.0
        if envelope:
            max_t = max(max_t, envelope[-1]["t_sec"])
        if cues:
            max_t = max(max_t, cues[-1]["offset_sec"] + 1.0)
        duration_sec = max(max_t, 1.0)

    if envelope:
        u_arr = np.array([p["u_policy"] for p in envelope], dtype=np.float64)
        climax_arr = np.array([p["climax_prob_3s"] for p in envelope], dtype=np.float64)
        band_arr = np.array(
            [max(0.0, p["q90_high"] - p["q10_low"]) for p in envelope],
            dtype=np.float64,
        )
        peak_u_policy = float(np.max(u_arr))
        peak_climax_prob = float(np.max(climax_arr))
        mean_band_width = float(np.mean(band_arr))
    else:
        peak_u_policy = 0.0
        peak_climax_prob = 0.0
        mean_band_width = 0.0

    max_gov_level = max((c["governor_level_1_5"] for c in cues), default=0)

    return {
        "clip_name": clip_name,
        "filename": file_path.name,
        "game": game,
        "schema": str(raw.get("schema") or "lmgc.haptic_cue_sheet.v1"),
        "clip_duration_sec": round(duration_sec, 3),
        "primary_event": primary_event,
        "novelty_score": round(novelty_score, 4),
        "cue_count": len(cues),
        "has_envelope": len(envelope) > 0,
        "envelope_points": len(envelope),
        "peak_u_policy": round(peak_u_policy, 4),
        "peak_climax_prob": round(peak_climax_prob, 4),
        "mean_band_width": round(mean_band_width, 4),
        "max_governor_level": int(max_gov_level),
        "cues": cues,
        "predictive_envelope_5hz": envelope,
    }


def resolve_cue_sheet_paths(inputs: Sequence[str | Path]) -> list[Path]:
    """Expand file paths, directories, and glob patterns into sorted unique Paths."""
    found: list[Path] = []
    seen: set[Path] = set()
    for item in inputs:
        raw_str = str(item)
        p = Path(raw_str)
        candidates: list[Path] = []
        if p.is_dir():
            candidates = sorted(p.glob("*_cue_sheet.json"))
        elif p.is_file():
            candidates = [p]
        else:
            candidates = [Path(m) for m in sorted(glob.glob(raw_str)) if Path(m).is_file()]
        for cand in candidates:
            resolved = cand.resolve()
            if resolved not in seen:
                seen.add(resolved)
                found.append(resolved)
    return found


def load_cue_sheets(inputs: Sequence[str | Path]) -> list[dict[str, Any]]:
    """Load all cue sheets from the given files, directories, or globs."""
    paths = resolve_cue_sheet_paths(inputs)
    clips = [load_cue_sheet(p) for p in paths]
    # Sort: envelope-equipped first, then by game, then novelty descending
    clips.sort(key=lambda c: (not c["has_envelope"], c["game"], -c["novelty_score"], c["clip_name"]))
    return clips


def compute_summary_metrics(clips: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Compute aggregate KPIs across loaded clips."""
    total_clips = len(clips)
    ow2_count = sum(1 for c in clips if c["game"] == "Overwatch 2")
    fn_count = sum(1 for c in clips if c["game"] == "Fortnite")
    env_count = sum(1 for c in clips if c["has_envelope"])
    total_cues = sum(int(c["cue_count"]) for c in clips)
    max_novelty = max((float(c["novelty_score"]) for c in clips), default=0.0)
    peak_climax = max((float(c["peak_climax_prob"]) for c in clips), default=0.0)
    peak_u = max((float(c["peak_u_policy"]) for c in clips), default=0.0)
    return {
        "total_clips": total_clips,
        "ow2_count": ow2_count,
        "fn_count": fn_count,
        "envelope_clips": env_count,
        "total_cues": total_cues,
        "max_novelty": round(max_novelty, 2),
        "peak_climax_prob": round(peak_climax, 3),
        "peak_u_policy": round(peak_u, 3),
    }


def render_showcase_html(
    clips: Sequence[dict[str, Any]],
    title: str = "LMGC Predictive Haptic Envelope Showcase",
) -> str:
    """Render a self-contained interactive HTML5/SVG dashboard for the given clips."""
    metrics = compute_summary_metrics(clips)
    safe_title = html.escape(title)
    # Escape </script> safely inside embedded JSON
    clips_json = json.dumps(list(clips), ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title}</title>
<style>
  :root {{
    --bg: #0b1020;
    --panel: #121a30;
    --panel-2: #182342;
    --border: #26355f;
    --text: #e6edf7;
    --muted: #93a4c7;
    --accent: #6366f1;
    --cyan: #22d3ee;
    --amber: #f59e0b;
    --rose: #f43f5e;
    --emerald: #10b981;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    background: radial-gradient(circle at top right, #162142 0%, var(--bg) 55%);
    color: var(--text);
    line-height: 1.45;
  }}
  header {{
    padding: 20px 28px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  h1 {{ margin: 0; font-size: 1.35rem; letter-spacing: 0.2px; }}
  .subtitle {{ color: var(--muted); font-size: 0.85rem; margin-top: 3px; }}
  .badge {{
    display: inline-block;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.3px;
  }}
  .badge-ow2 {{ background: rgba(245, 158, 11, 0.18); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
  .badge-fn {{ background: rgba(34, 211, 238, 0.16); color: #67e8f9; border: 1px solid rgba(34, 211, 238, 0.4); }}
  .badge-other {{ background: rgba(148, 163, 184, 0.18); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.35); }}
  .badge-env {{ background: rgba(16, 185, 129, 0.16); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }}
  .badge-safe {{ background: rgba(99, 102, 241, 0.18); color: #a5b4fc; border: 1px solid rgba(99, 102, 241, 0.4); }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 12px;
    padding: 16px 28px;
  }}
  .kpi {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
  }}
  .kpi-label {{ color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; }}
  .kpi-val {{ font-size: 1.35rem; font-weight: 700; margin-top: 4px; }}
  .layout {{
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: 18px;
    padding: 0 28px 28px;
  }}
  @media (max-width: 960px) {{
    .layout {{ grid-template-columns: 1fr; }}
  }}
  .panel {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
  }}
  .filter-bar {{
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }}
  .btn {{
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 0.8rem;
    cursor: pointer;
    transition: background 0.15s, border-color 0.15s;
  }}
  .btn:hover {{ border-color: var(--cyan); }}
  .btn.active {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
  .clip-list {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    max-height: 680px;
    overflow-y: auto;
    padding-right: 4px;
  }}
  .clip-card {{
    background: var(--panel-2);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 10px 12px;
    cursor: pointer;
    transition: border-color 0.15s, transform 0.1s;
  }}
  .clip-card:hover {{ border-color: var(--cyan); }}
  .clip-card.selected {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
  .clip-title {{ font-weight: 600; font-size: 0.84rem; word-break: break-word; }}
  .clip-meta {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-top: 6px; font-size: 0.74rem; color: var(--muted); }}
  .novelty-bar {{
    height: 4px;
    background: #233056;
    border-radius: 4px;
    margin-top: 7px;
    overflow: hidden;
  }}
  .novelty-fill {{ height: 100%; background: linear-gradient(90deg, var(--cyan), var(--amber)); }}
  .chart-header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
  }}
  .controls-row {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin: 10px 0 14px;
    padding: 10px 12px;
    background: var(--panel-2);
    border-radius: 9px;
    border: 1px solid var(--border);
  }}
  .controls-row label {{ font-size: 0.78rem; color: var(--muted); display: inline-flex; align-items: center; gap: 5px; cursor: pointer; }}
  .scrub-wrap {{ flex: 1; min-width: 180px; display: flex; align-items: center; gap: 8px; }}
  input[type="range"] {{ flex: 1; accent-color: var(--cyan); }}
  .readout-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(115px, 1fr));
    gap: 8px;
    margin-bottom: 14px;
  }}
  .readout {{
    background: var(--panel-2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
  }}
  .readout .k {{ font-size: 0.7rem; color: var(--muted); }}
  .readout .v {{ font-size: 1rem; font-weight: 700; margin-top: 2px; }}
  .svg-box {{
    width: 100%;
    background: #0d1428;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 8px;
    margin-bottom: 14px;
  }}
  svg {{ width: 100%; height: auto; display: block; }}
  .legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    font-size: 0.76rem;
    color: var(--muted);
    margin: 4px 0 8px;
  }}
  .legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
  .swatch {{ width: 12px; height: 4px; border-radius: 2px; display: inline-block; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; margin-top: 8px; }}
  th, td {{ text-align: left; padding: 7px 9px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-weight: 600; font-size: 0.74rem; text-transform: uppercase; }}
  tr.clickable:hover {{ background: rgba(99, 102, 241, 0.12); cursor: pointer; }}
  .empty-note {{ color: var(--muted); font-size: 0.85rem; padding: 18px; text-align: center; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>{safe_title}</h1>
    <div class="subtitle">Conformal [q10, q50, q90] Experience Envelopes &bull; Climax Anticipation (3s) &bull; Governor-Capped 1..5 Haptic Pulses</div>
  </div>
  <div>
    <span class="badge badge-safe">Governor Cap: 1..5</span>
    <span class="badge badge-env">ONNX 5Hz Policy Ready</span>
  </div>
</header>

<section class="kpi-grid">
  <div class="kpi"><div class="kpi-label">Total Clips</div><div class="kpi-val">{metrics["total_clips"]}</div></div>
  <div class="kpi"><div class="kpi-label">Overwatch 2</div><div class="kpi-val">{metrics["ow2_count"]}</div></div>
  <div class="kpi"><div class="kpi-label">Fortnite</div><div class="kpi-val">{metrics["fn_count"]}</div></div>
  <div class="kpi"><div class="kpi-label">5Hz Envelopes</div><div class="kpi-val">{metrics["envelope_clips"]}</div></div>
  <div class="kpi"><div class="kpi-label">Total Cues</div><div class="kpi-val">{metrics["total_cues"]}</div></div>
  <div class="kpi"><div class="kpi-label">Max Novelty</div><div class="kpi-val">{metrics["max_novelty"]}</div></div>
  <div class="kpi"><div class="kpi-label">Peak Climax Prob</div><div class="kpi-val">{metrics["peak_climax_prob"]}</div></div>
</section>

<main class="layout">
  <aside class="panel">
    <div class="filter-bar" id="filterBar">
      <button class="btn active" data-game="ALL">All ({metrics["total_clips"]})</button>
      <button class="btn" data-game="Overwatch 2">OW2 ({metrics["ow2_count"]})</button>
      <button class="btn" data-game="Fortnite">Fortnite ({metrics["fn_count"]})</button>
    </div>
    <div class="clip-list" id="clipList"></div>
  </aside>

  <section class="panel">
    <div class="chart-header">
      <div>
        <div id="activeTitle" style="font-size:1.05rem;font-weight:700;">Select a clip</div>
        <div id="activeSub" class="subtitle"></div>
      </div>
      <div id="activeBadges"></div>
    </div>

    <div class="controls-row">
      <button class="btn" id="playBtn">Play 5Hz</button>
      <div class="scrub-wrap">
        <span style="font-size:0.76rem;color:var(--muted);">t = <strong id="scrubTime">0.0s</strong></span>
        <input type="range" id="scrubSlider" min="0" max="10" step="0.2" value="0">
      </div>
      <label><input type="checkbox" id="togBand" checked> [q10, q90]</label>
      <label><input type="checkbox" id="togQ50" checked> q50_mid</label>
      <label><input type="checkbox" id="togU" checked> u_policy</label>
      <label><input type="checkbox" id="togClimax" checked> climax_prob_3s</label>
      <label><input type="checkbox" id="togCues" checked> Cues</label>
    </div>

    <div class="readout-grid">
      <div class="readout"><div class="k">q10_low</div><div class="v" id="roQ10">-</div></div>
      <div class="readout"><div class="k">q50_mid</div><div class="v" id="roQ50">-</div></div>
      <div class="readout"><div class="k">q90_high</div><div class="v" id="roQ90">-</div></div>
      <div class="readout"><div class="k">u_policy</div><div class="v" id="roU" style="color:#a5b4fc;">-</div></div>
      <div class="readout"><div class="k">climax_prob_3s</div><div class="v" id="roClimax" style="color:#fbbf24;">-</div></div>
      <div class="readout"><div class="k">Governor Pulse</div><div class="v" id="roGov" style="color:#34d399;">-</div></div>
    </div>

    <div class="legend">
      <span><i class="swatch" style="background:rgba(34,211,238,0.45);height:10px;"></i>Conformal Band [q10_low, q90_high]</span>
      <span><i class="swatch" style="background:#67e8f9;"></i>q50_mid</span>
      <span><i class="swatch" style="background:#818cf8;"></i>u_policy</span>
      <span><i class="swatch" style="background:#f59e0b;"></i>climax_prob_3s</span>
      <span><i class="swatch" style="background:#f43f5e;"></i>Event Cue</span>
    </div>

    <div class="svg-box">
      <svg id="envelopeSvg" viewBox="0 0 860 270" aria-label="Predictive Experience Envelope Chart"></svg>
    </div>

    <div style="font-size:0.82rem;font-weight:600;margin-bottom:6px;color:var(--muted);">Governor-Capped 1..5 Pulse Timeline</div>
    <div class="svg-box">
      <svg id="pulseSvg" viewBox="0 0 860 130" aria-label="Governor Capped Pulse Timeline"></svg>
    </div>

    <div style="font-size:0.82rem;font-weight:600;margin:10px 0 4px;color:var(--muted);">Cross-Clip Novelty &amp; Envelope Summary</div>
    <div style="overflow-x:auto;">
      <table>
        <thead>
          <tr>
            <th>Clip</th>
            <th>Game</th>
            <th>Primary Event</th>
            <th>Novelty</th>
            <th>Cues</th>
            <th>Peak u_policy</th>
            <th>Peak Climax 3s</th>
            <th>Max Gov</th>
          </tr>
        </thead>
        <tbody id="summaryBody"></tbody>
      </table>
    </div>
  </section>
</main>

<script>
const CLIPS = {clips_json};
let currentFilter = "ALL";
let selectedIdx = 0;
let playTimer = null;

const maxNoveltyAll = Math.max(1, ...CLIPS.map(c => c.novelty_score || 0));

function gameBadgeClass(game) {{
  if (game === "Overwatch 2") return "badge badge-ow2";
  if (game === "Fortnite") return "badge badge-fn";
  return "badge badge-other";
}}

function filteredClips() {{
  return CLIPS.map((c, idx) => ({{ c, idx }})).filter(x => currentFilter === "ALL" || x.c.game === currentFilter);
}}

function renderClipList() {{
  const list = document.getElementById("clipList");
  const items = filteredClips();
  if (!items.length) {{
    list.innerHTML = '<div class="empty-note">No clips match this filter.</div>';
    return;
  }}
  list.innerHTML = items.map(({{ c, idx }}) => {{
    const pct = Math.min(100, (c.novelty_score / maxNoveltyAll) * 100).toFixed(1);
    const sel = idx === selectedIdx ? "selected" : "";
    const envTag = c.has_envelope ? '<span class="badge badge-env">5Hz</span>' : '<span class="badge badge-other">Cues only</span>';
    return `
      <div class="clip-card ${{sel}}" data-idx="${{idx}}">
        <div class="clip-title">${{c.clip_name}}</div>
        <div class="clip-meta">
          <span class="${{gameBadgeClass(c.game)}}">${{c.game}}</span>
          ${{envTag}}
          <span>${{c.primary_event}}</span>
          <span>&bull; ${{c.clip_duration_sec}}s</span>
          <span>&bull; nov ${{c.novelty_score}}</span>
        </div>
        <div class="novelty-bar"><div class="novelty-fill" style="width:${{pct}}%"></div></div>
      </div>`;
  }}).join("");

  list.querySelectorAll(".clip-card").forEach(el => {{
    el.addEventListener("click", () => selectClip(Number(el.dataset.idx)));
  }});
}}

function renderSummaryTable() {{
  const body = document.getElementById("summaryBody");
  body.innerHTML = CLIPS.map((c, idx) => `
    <tr class="clickable" data-idx="${{idx}}">
      <td>${{c.clip_name}}</td>
      <td><span class="${{gameBadgeClass(c.game)}}">${{c.game}}</span></td>
      <td>${{c.primary_event}}</td>
      <td>${{c.novelty_score}}</td>
      <td>${{c.cue_count}}</td>
      <td>${{c.has_envelope ? c.peak_u_policy : "—"}}</td>
      <td>${{c.has_envelope ? c.peak_climax_prob : "—"}}</td>
      <td>${{c.max_governor_level}}/5</td>
    </tr>`).join("");
  body.querySelectorAll("tr").forEach(tr => {{
    tr.addEventListener("click", () => selectClip(Number(tr.dataset.idx)));
  }});
}}

function selectClip(idx) {{
  stopPlayback();
  selectedIdx = idx;
  const clip = CLIPS[selectedIdx];
  if (!clip) return;
  const slider = document.getElementById("scrubSlider");
  slider.min = 0;
  slider.max = Math.max(0.2, clip.clip_duration_sec);
  slider.value = 0;
  document.getElementById("activeTitle").textContent = clip.clip_name;
  document.getElementById("activeSub").textContent =
    `${{clip.game}} • Primary: ${{clip.primary_event}} • Duration: ${{clip.clip_duration_sec}}s • Novelty: ${{clip.novelty_score}} • Cues: ${{clip.cue_count}}`;
  document.getElementById("activeBadges").innerHTML =
    `<span class="${{gameBadgeClass(clip.game)}}">${{clip.game}}</span> ` +
    (clip.has_envelope ? `<span class="badge badge-env">${{clip.envelope_points}} pts @ 5Hz</span>` : `<span class="badge badge-other">No 5Hz Envelope</span>`);
  renderClipList();
  renderCharts(0);
}}

function nearestEnvelopePoint(env, t) {{
  if (!env || !env.length) return null;
  let best = env[0];
  let bestDist = Math.abs(env[0].t_sec - t);
  for (let i = 1; i < env.length; i++) {{
    const d = Math.abs(env[i].t_sec - t);
    if (d < bestDist) {{ bestDist = d; best = env[i]; }}
  }}
  return best;
}}

function activeGovernorPulseAt(cues, t) {{
  let level = 0;
  for (const c of cues) {{
    if (t >= c.offset_sec && t <= c.offset_sec + Math.max(0.4, c.recommended_duration_sec * 0.5)) {{
      level = Math.max(level, c.governor_level_1_5);
    }}
  }}
  return level;
}}

function renderCharts(tSec) {{
  const clip = CLIPS[selectedIdx];
  if (!clip) return;

  document.getElementById("scrubTime").textContent = `${{Number(tSec).toFixed(1)}}s`;
  const env = clip.predictive_envelope_5hz || [];
  const cues = clip.cues || [];
  const dur = Math.max(1.0, clip.clip_duration_sec);

  const pt = nearestEnvelopePoint(env, tSec);
  const govNow = activeGovernorPulseAt(cues, tSec);
  document.getElementById("roQ10").textContent = pt ? pt.q10_low.toFixed(4) : "—";
  document.getElementById("roQ50").textContent = pt ? pt.q50_mid.toFixed(4) : "—";
  document.getElementById("roQ90").textContent = pt ? pt.q90_high.toFixed(4) : "—";
  document.getElementById("roU").textContent = pt ? pt.u_policy.toFixed(4) : "—";
  document.getElementById("roClimax").textContent = pt ? pt.climax_prob_3s.toFixed(4) : "—";
  document.getElementById("roGov").textContent = `${{govNow}} / 5`;

  const W = 860, H = 270, padL = 46, padR = 18, padT = 18, padB = 30;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const xOf = t => padL + (Math.min(dur, Math.max(0, t)) / dur) * plotW;
  const yOf = v => padT + (1 - Math.min(1, Math.max(0, v))) * plotH;

  let svg = "";
  for (let i = 0; i <= 4; i++) {{
    const v = i * 0.25;
    const y = yOf(v).toFixed(1);
    svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#1e2b4d" stroke-width="1"/>`;
    svg += `<text x="${{padL - 8}}" y="${{Number(y) + 4}}" fill="#8395b8" font-size="10" text-anchor="end">${{v.toFixed(2)}}</text>`;
  }}
  for (let i = 0; i <= 5; i++) {{
    const t = (dur * i) / 5;
    const x = xOf(t).toFixed(1);
    svg += `<text x="${{x}}" y="${{H - 8}}" fill="#8395b8" font-size="10" text-anchor="middle">${{t.toFixed(1)}}s</text>`;
  }}

  if (env.length > 1) {{
    if (document.getElementById("togBand").checked) {{
      const upper = env.map(p => `${{xOf(p.t_sec).toFixed(1)}},${{yOf(p.q90_high).toFixed(1)}}`).join(" ");
      const lower = env.slice().reverse().map(p => `${{xOf(p.t_sec).toFixed(1)}},${{yOf(p.q10_low).toFixed(1)}}`).join(" ");
      svg += `<polygon points="${{upper}} ${{lower}}" fill="rgba(34,211,238,0.22)" stroke="none"/>`;
    }}
    if (document.getElementById("togQ50").checked) {{
      const pts = env.map(p => `${{xOf(p.t_sec).toFixed(1)}},${{yOf(p.q50_mid).toFixed(1)}}`).join(" ");
      svg += `<polyline points="${{pts}}" fill="none" stroke="#67e8f9" stroke-width="1.6" stroke-dasharray="4 3"/>`;
    }}
    if (document.getElementById("togU").checked) {{
      const pts = env.map(p => `${{xOf(p.t_sec).toFixed(1)}},${{yOf(p.u_policy).toFixed(1)}}`).join(" ");
      svg += `<polyline points="${{pts}}" fill="none" stroke="#818cf8" stroke-width="2.4"/>`;
    }}
    if (document.getElementById("togClimax").checked) {{
      const pts = env.map(p => `${{xOf(p.t_sec).toFixed(1)}},${{yOf(p.climax_prob_3s).toFixed(1)}}`).join(" ");
      svg += `<polyline points="${{pts}}" fill="none" stroke="#f59e0b" stroke-width="2"/>`;
    }}
  }} else {{
    svg += `<text x="${{W / 2}}" y="${{H / 2}}" fill="#93a4c7" font-size="13" text-anchor="middle">No 5Hz predictive_envelope_5hz recorded for this clip (cue-only timeline)</text>`;
  }}

  if (document.getElementById("togCues").checked) {{
    for (const c of cues) {{
      const cx = xOf(c.offset_sec).toFixed(1);
      svg += `<line x1="${{cx}}" y1="${{padT}}" x2="${{cx}}" y2="${{H - padB}}" stroke="rgba(244,63,94,0.45)" stroke-width="1.2" stroke-dasharray="2 2"/>`;
      svg += `<circle cx="${{cx}}" cy="${{padT + 8}}" r="4" fill="#f43f5e"><title>${{c.event_type}} @ ${{c.offset_sec}}s (conf ${{c.confidence}}, Gov ${{c.governor_level_1_5}}/5)</title></circle>`;
    }}
  }}

  const px = xOf(tSec).toFixed(1);
  svg += `<line x1="${{px}}" y1="${{padT}}" x2="${{px}}" y2="${{H - padB}}" stroke="#e2e8f0" stroke-width="1.5"/>`;
  document.getElementById("envelopeSvg").innerHTML = svg;

  // Governor-capped 1..5 pulse timeline
  const PH = 130, pPadT = 16, pPadB = 26;
  const pPlotH = PH - pPadT - pPadB;
  const pyOf = lvl => pPadT + (1 - lvl / 5) * pPlotH;
  const colors = ["#334155", "#38bdf8", "#34d399", "#fbbf24", "#fb923c", "#f43f5e"];

  let psvg = "";
  for (let lvl = 1; lvl <= 5; lvl++) {{
    const y = pyOf(lvl).toFixed(1);
    psvg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#1e2b4d" stroke-width="1"/>`;
    psvg += `<text x="${{padL - 8}}" y="${{Number(y) + 4}}" fill="#8395b8" font-size="10" text-anchor="end">${{lvl}}</text>`;
  }}
  for (const c of cues) {{
    const x1 = xOf(c.offset_sec);
    const barW = Math.max(6, (Math.min(1.0, c.recommended_duration_sec * 0.35) / dur) * plotW);
    const y = pyOf(c.governor_level_1_5);
    const h = (PH - pPadB) - y;
    const col = colors[c.governor_level_1_5] || "#38bdf8";
    psvg += `<rect x="${{x1.toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{h.toFixed(1)}}" rx="2" fill="${{col}}" opacity="0.88"><title>${{c.event_type}} @ ${{c.offset_sec}}s • Raw ${{c.recommended_intensity_0_20}}/20 -> Governor ${{c.governor_level_1_5}}/5</title></rect>`;
  }}
  psvg += `<line x1="${{px}}" y1="${{pPadT}}" x2="${{px}}" y2="${{PH - pPadB}}" stroke="#e2e8f0" stroke-width="1.5"/>`;
  document.getElementById("pulseSvg").innerHTML = psvg;
}}

function stopPlayback() {{
  if (playTimer) {{
    clearInterval(playTimer);
    playTimer = null;
  }}
  document.getElementById("playBtn").textContent = "Play 5Hz";
}}

document.getElementById("playBtn").addEventListener("click", () => {{
  if (playTimer) {{ stopPlayback(); return; }}
  const slider = document.getElementById("scrubSlider");
  document.getElementById("playBtn").textContent = "Pause";
  playTimer = setInterval(() => {{
    let next = Number(slider.value) + 0.2;
    if (next > Number(slider.max)) next = 0;
    slider.value = next.toFixed(1);
    renderCharts(next);
  }}, 200);
}});

document.getElementById("scrubSlider").addEventListener("input", e => {{
  renderCharts(Number(e.target.value));
}});

["togBand", "togQ50", "togU", "togClimax", "togCues"].forEach(id => {{
  document.getElementById(id).addEventListener("change", () => {{
    renderCharts(Number(document.getElementById("scrubSlider").value));
  }});
}});

document.getElementById("filterBar").querySelectorAll("button").forEach(btn => {{
  btn.addEventListener("click", () => {{
    currentFilter = btn.dataset.game;
    document.getElementById("filterBar").querySelectorAll("button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    const items = filteredClips();
    if (items.length) selectClip(items[0].idx);
    else renderClipList();
  }});
}});

renderSummaryTable();
if (CLIPS.length) selectClip(0);
else renderClipList();
</script>
</body>
</html>
"""


def build_showcase(
    inputs: Sequence[str | Path],
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    title: str = "LMGC Predictive Haptic Envelope Showcase",
) -> Path:
    """Load cue sheets from ``inputs`` and write the HTML showcase to ``output_path``."""
    clips = load_cue_sheets(inputs)
    if not clips:
        raise FileNotFoundError(f"No *_cue_sheet.json files found for inputs: {list(inputs)}")
    html_text = render_showcase_html(clips, title=title)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_text, encoding="utf-8")
    return out


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate an interactive HTML5/SVG Demo Showcase from LMGC *_cue_sheet.json files."
    )
    parser.add_argument(
        "--input",
        "-i",
        nargs="+",
        default=[r"C:\Users\zone\Downloads\ow2-public-gameplay\clips"],
        help="Cue sheet JSON files, directories, or glob patterns.",
    )
    parser.add_argument(
        "--output",
        "-o",
        default=str(DEFAULT_OUTPUT_PATH),
        help="Output HTML file path.",
    )
    parser.add_argument(
        "--title",
        default="LMGC Predictive Haptic Envelope Showcase",
        help="Dashboard title.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    out = build_showcase(args.input, output_path=args.output, title=args.title)
    print(f"Wrote demo showcase: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
