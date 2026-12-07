#!/usr/bin/env python3
"""
render_html.py — Render validated `story.json` into a self-contained, mobile-first (9:16)
"Editorial Darkroom × Cartographic Precision" interactive HTML webpage with:
  - Sticky Spatio-Temporal HUD (timeline spine + live city coordinates)
  - Smooth scroll-choreographed ambient cartographic vector map (offline, zero API keys)
  - City-jump flight arc indicators + full interactive Finale footprint map
  - Gallery photo plates + tap lightbox + muted highlight video loop support
  - Interactive 365-day SVG heartbeat heatmap & 3D flip cultural cards
  - Native High-DPI 1080x1920 <canvas> Share Studio (5 WeChat Moments PNG cards, zero CORS issues)

Pure Python 3.9+ stdlib.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Simplified accurate lon/lat polylines for offline editorial world + China/East Asia silhouette
WORLD_POLYLINES = [
    # Eurasia + China / East Asia main coastline silhouette
    [
        [-9, 38], [-5, 43], [2, 51], [10, 54], [20, 55], [28, 60], [32, 70], [60, 70],
        [95, 73], [135, 71], [170, 66], [162, 60], [156, 51], [142, 54], [140, 46],
        [135, 43], [131, 42], [129, 35], [126, 35], [126, 38], [124, 40], [121, 39],
        [119, 40], [118, 39], [120, 37], [122, 37], [120, 35], [122, 31], [121, 29],
        [120, 26], [118, 24], [114, 22], [110, 20], [108, 21], [106, 20], [109, 13],
        [105, 9], [100, 13], [103, 1], [98, 8], [96, 17], [90, 22], [80, 13],
        [77, 8], [73, 19], [68, 24], [60, 25], [56, 26], [49, 30], [58, 22],
        [44, 13], [35, 29], [36, 37], [27, 37], [23, 38], [16, 40], [12, 44],
        [5, 43], [-5, 36], [-9, 38],
    ],
    # China simplified inland northern/western border accent
    [
        [124, 40], [130, 43], [135, 48], [126, 53], [120, 50], [116, 44], [106, 42],
        [96, 43], [88, 49], [80, 45], [74, 39], [78, 35], [82, 30], [88, 28],
        [97, 28], [98, 24], [102, 22], [108, 21],
    ],
    # Japan Honshu/Kyushu/Hokkaido simplified
    [[130, 31], [132, 33], [136, 34], [140, 35], [141, 39], [140, 41], [137, 37], [131, 34], [130, 31]],
    [[140, 42], [143, 42], [145, 44], [142, 45], [140, 42]],
    # Taiwan & Hainan
    [[120.2, 22.6], [121.6, 25.1], [121.9, 24.4], [120.8, 21.9], [120.2, 22.6]],
    [[108.7, 19.2], [110.3, 20.0], [111.0, 19.4], [109.5, 18.2], [108.7, 19.2]],
    # Maritime SE Asia (Philippines / Borneo / Java / Sumatra)
    [[120, 18], [122, 16], [125, 11], [126, 7], [122, 8], [120, 14], [120, 18]],
    [[109, 1], [117, 6], [118, 1], [114, -3], [110, -2], [109, 1]],
    [[95, 5], [102, 1], [106, -6], [115, -8], [114, -9], [105, -6], [98, 1], [95, 5]],
    # Australia
    [[114, -22], [122, -17], [131, -12], [136, -12], [142, -11], [149, -20], [153, -28], [150, -37], [141, -38], [135, -34], [124, -34], [115, -34], [114, -22]],
    # Africa simplified
    [[-17, 15], [-6, 36], [10, 37], [32, 31], [43, 12], [51, 11], [40, -10], [33, -26], [20, -35], [14, -22], [9, 4], [-8, 5], [-17, 15]],
    # UK
    [[-5, 50], [1, 51], [-2, 58], [-6, 56], [-5, 50]],
    # North America simplified
    [[-166, 60], [-140, 60], [-125, 49], [-124, 40], [-117, 32], [-105, 20], [-88, 13], [-80, 9], [-83, 15], [-90, 21], [-97, 26], [-82, 29], [-80, 25], [-75, 35], [-70, 42], [-60, 46], [-66, 58], [-80, 62], [-95, 68], [-135, 70], [-165, 68], [-166, 60]],
]


def load_media_uri(media_dir: Optional[Path], filename: Optional[str], embed: bool) -> Optional[str]:
    if not filename:
        return None
    if filename.startswith("data:") or filename.startswith("http://") or filename.startswith("https://") or filename.startswith("/"):
        return filename
    if not media_dir:
        return None
    p = media_dir / filename
    if not p.exists():
        # Try stem fallback (e.g., cover.HEIC optimized to cover.jpg)
        cands = list(media_dir.glob(f"{Path(filename).stem}.*"))
        p = cands[0] if cands else p
    if not p.exists():
        return None
    mime, _ = mimetypes.guess_type(str(p))
    mime = mime or "image/jpeg"
    if embed and mime.startswith("image/"):
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"
    return f"assets/{p.name}"


def prepare_payload(story: Dict[str, Any], media_dir: Optional[Path], out_path: Path, embed_images: bool) -> Dict[str, Any]:
    data = json.loads(json.dumps(story))
    assets_dir = out_path.parent / "assets"

    def resolve_asset(fname: Optional[str]) -> Optional[str]:
        if not fname:
            return None
        uri = load_media_uri(media_dir, fname, embed=embed_images)
        if uri and uri.startswith("assets/") and media_dir:
            src = media_dir / Path(uri).name
            if src.exists():
                assets_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, assets_dir / src.name)
        return uri

    hero = data.setdefault("hero", {})
    hero["cover_src"] = resolve_asset(hero.get("cover_media"))
    hero["video_src"] = resolve_asset(hero.get("video_loop"))

    for ch in data.get("chapters") or []:
        for m in ch.get("media") or []:
            m["src"] = resolve_asset(m.get("file"))

    finale = data.setdefault("finale", {})
    reel_name = finale.get("share_reel")
    if reel_name:
        if reel_name.startswith("http://") or reel_name.startswith("https://") or reel_name.startswith("/"):
            finale["share_reel_available"] = True
        else:
            reel_candidate = out_path.parent / reel_name
            if not reel_candidate.exists() and media_dir and (media_dir / reel_name).exists():
                shutil.copy2(media_dir / reel_name, reel_candidate)
            finale["share_reel_available"] = reel_candidate.exists()
    else:
        finale["share_reel_available"] = False

    return data


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, viewport-fit=cover" />
<title>__PAGE_TITLE__</title>
<style>
  :root {
    --bg: #0A0A0C;
    --bg-elev: #121216;
    --bg-card: #17171D;
    --ink: #F2EFE9;
    --ink-2: rgba(242, 239, 233, 0.72);
    --ink-3: rgba(242, 239, 233, 0.42);
    --line: rgba(242, 239, 233, 0.11);
    --line-strong: rgba(242, 239, 233, 0.24);
    --accent: #E85D3F;
    --accent-soft: rgba(232, 93, 63, 0.18);
    --brass: #D4A359;
    --serif: "Songti SC", "STSong", "Noto Serif SC", "Source Han Serif SC", Georgia, serif;
    --sans: "PingFang SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
    --mono: "SF Mono", ui-monospace, Menlo, Monaco, Consolas, monospace;
    --stage-w: 448px;
  }

  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html {
    background: #050507;
    color: var(--ink);
    font-family: var(--sans);
    scroll-behavior: smooth;
    -webkit-font-smoothing: antialiased;
  }
  body {
    margin: 0;
    min-height: 100vh;
    background: radial-gradient(circle at 50% 0%, #15141A 0%, #070709 62%, #040406 100%);
    overflow-x: hidden;
  }

  /* Subtle darkroom film grain */
  .grain {
    position: fixed;
    inset: 0;
    z-index: 90;
    pointer-events: none;
    opacity: 0.036;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  }

  /* Ambient Live Cartographic Backdrop */
  .ambient-map-wrap {
    position: fixed;
    inset: 0;
    z-index: 1;
    pointer-events: none;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0.42;
    transition: opacity 0.6s ease;
  }
  .ambient-map-wrap svg {
    width: 100vw;
    height: 100vh;
  }
  .map-graticule { stroke: rgba(242, 239, 233, 0.045); stroke-width: 0.35; fill: none; }
  .map-land { stroke: rgba(242, 239, 233, 0.14); stroke-width: 0.55; fill: rgba(242, 239, 233, 0.025); stroke-linejoin: round; }
  .map-arc-bg { stroke: rgba(232, 93, 63, 0.25); stroke-width: 0.7; fill: none; stroke-dasharray: 2 2; }
  .map-arc-active {
    stroke: var(--accent);
    stroke-width: 1.15;
    fill: none;
    filter: drop-shadow(0 0 3px rgba(232, 93, 63, 0.75));
  }
  .map-dot { fill: var(--ink-3); }
  .map-dot-active { fill: var(--accent); filter: drop-shadow(0 0 4px var(--accent)); }
  .map-pulse {
    fill: none;
    stroke: var(--accent);
    stroke-width: 0.7;
    transform-box: fill-box;
    transform-origin: center;
    animation: radarPulse 2.4s ease-out infinite;
  }
  @keyframes radarPulse {
    0% { transform: scale(1); opacity: 0.85; }
    100% { transform: scale(4.2); opacity: 0; }
  }

  /* Vertical Mobile-First Stage */
  .stage {
    position: relative;
    z-index: 10;
    width: 100%;
    max-width: var(--stage-w);
    margin: 0 auto;
    min-height: 100vh;
    background: linear-gradient(180deg, rgba(10,10,12,0.58) 0%, rgba(10,10,12,0.86) 28%, rgba(10,10,12,0.92) 100%);
    border-left: 1px solid rgba(242, 239, 233, 0.06);
    border-right: 1px solid rgba(242, 239, 233, 0.06);
    box-shadow: 0 0 120px rgba(0, 0, 0, 0.85);
    padding-bottom: 112px;
  }
  @media (max-width: 480px) {
    .stage { border-left: none; border-right: none; max-width: 100%; }
  }

  /* Sticky Spatio-Temporal HUD */
  .hud {
    position: sticky;
    top: 0;
    z-index: 40;
    height: 54px;
    padding: 0 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(10, 10, 12, 0.76);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--line);
  }
  .hud-left {
    display: flex;
    align-items: baseline;
    gap: 8px;
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    color: var(--ink-2);
  }
  .hud-year { color: var(--ink); font-weight: 600; }
  .hud-month { color: var(--brass); }
  .hud-right {
    display: flex;
    align-items: center;
    gap: 7px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-2);
    max-width: 58%;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .hud-ping {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 8px var(--accent);
    flex-shrink: 0;
  }
  .hud-progress {
    position: absolute;
    left: 0;
    right: 0;
    bottom: -1px;
    height: 2px;
    background: rgba(242, 239, 233, 0.06);
  }
  .hud-progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, var(--brass), var(--accent));
    transition: width 0.12s linear;
  }

  /* Hero Section */
  .hero {
    position: relative;
    min-height: calc(100svh - 54px);
    padding: 28px 22px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border-bottom: 1px solid var(--line);
  }
  .eyebrow {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.18em;
    color: var(--brass);
    text-transform: uppercase;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .hero-plate {
    position: relative;
    margin: 22px 0;
    border-radius: 4px;
    overflow: hidden;
    border: 1px solid var(--line-strong);
    background: #141419;
    aspect-ratio: 4 / 5;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65);
  }
  .hero-plate img, .hero-plate video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: contrast(1.03) saturate(0.95);
    animation: slowBreath 18s ease-in-out infinite alternate;
  }
  @keyframes slowBreath {
    from { transform: scale(1); }
    to { transform: scale(1.055); }
  }
  .hero-plate-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(10,10,12,0.12) 0%, rgba(10,10,12,0.08) 45%, rgba(10,10,12,0.88) 100%);
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 24px 20px;
  }
  .hero-title {
    margin: 0;
    font-family: var(--serif);
    font-size: clamp(24px, 6.4vw, 31px);
    line-height: 1.32;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: var(--ink);
  }
  .hero-sub {
    margin: 10px 0 0;
    font-size: 13.5px;
    line-height: 1.65;
    color: var(--ink-2);
  }
  .hero-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-top: 8px;
  }
  .metric-box {
    padding: 12px 10px;
    border: 1px solid var(--line);
    background: rgba(18, 18, 22, 0.72);
    border-radius: 3px;
  }
  .metric-val {
    font-family: var(--mono);
    font-variant-numeric: tabular-nums;
    font-size: 20px;
    font-weight: 600;
    color: var(--ink);
    line-height: 1.1;
  }
  .metric-unit {
    font-family: var(--sans);
    font-size: 11px;
    color: var(--accent);
    margin-left: 3px;
  }
  .metric-label {
    margin-top: 5px;
    font-size: 11px;
    color: var(--ink-3);
  }
  .scroll-cue {
    margin-top: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    font-family: var(--mono);
    font-size: 10.5px;
    letter-spacing: 0.16em;
    color: var(--ink-3);
  }
  .scroll-cue-line {
    width: 1px;
    height: 18px;
    background: linear-gradient(180deg, var(--accent), transparent);
    animation: dropCue 1.8s ease-in-out infinite;
  }
  @keyframes dropCue {
    0%, 100% { transform: translateY(0); opacity: 0.4; }
    50% { transform: translateY(4px); opacity: 1; }
  }

  /* Flight Transition Banner (Space Jump) */
  .flight-jump {
    margin: 28px 22px 6px;
    padding: 12px 14px;
    border: 1px solid rgba(232, 93, 63, 0.32);
    background: linear-gradient(90deg, rgba(232, 93, 63, 0.09) 0%, rgba(18, 18, 22, 0.75) 100%);
    border-radius: 3px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: var(--mono);
    font-size: 11.5px;
  }
  .flight-route {
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--ink);
  }
  .flight-arrow { color: var(--accent); }
  .flight-dist { color: var(--brass); font-size: 11px; }

  /* Chapter Sections */
  .chapter {
    position: relative;
    padding: 36px 22px 42px;
    border-bottom: 1px solid var(--line);
    opacity: 0;
    transform: translateY(22px);
    transition: opacity 0.7s cubic-bezier(0.22, 1, 0.36, 1), transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .chapter.visible { opacity: 1; transform: translateY(0); }

  .ch-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-3);
    margin-bottom: 12px;
    letter-spacing: 0.06em;
  }
  .ch-idx { color: var(--accent); font-weight: 600; }
  .ch-loc {
    color: var(--ink-2);
    border: 1px solid var(--line);
    padding: 2px 8px;
    border-radius: 99px;
    font-size: 10.5px;
    background: rgba(242, 239, 233, 0.03);
  }
  .ch-title {
    margin: 0 0 18px;
    font-family: var(--serif);
    font-size: 22px;
    line-height: 1.38;
    font-weight: 600;
    color: var(--ink);
  }

  /* Media Plates */
  .media-single {
    margin: 0 0 18px;
    border: 1px solid var(--line);
    border-radius: 3px;
    overflow: hidden;
    background: #141418;
    cursor: zoom-in;
  }
  .media-single img, .media-single video {
    width: 100%;
    max-height: 460px;
    object-fit: cover;
    display: block;
  }
  .media-caption {
    padding: 8px 11px;
    font-family: var(--mono);
    font-size: 10.5px;
    color: var(--ink-3);
    border-top: 1px solid var(--line);
    background: rgba(10, 10, 12, 0.8);
    display: flex;
    justify-content: space-between;
  }
  .media-strip {
    display: flex;
    gap: 10px;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    margin: 0 -22px 18px;
    padding: 0 22px 6px;
    scrollbar-width: none;
  }
  .media-strip::-webkit-scrollbar { display: none; }
  .media-strip-item {
    flex: 0 0 82%;
    scroll-snap-align: center;
    border: 1px solid var(--line);
    border-radius: 3px;
    overflow: hidden;
    background: #141418;
    cursor: zoom-in;
  }
  .media-strip-item img, .media-strip-item video {
    width: 100%;
    aspect-ratio: 4 / 3;
    object-fit: cover;
    display: block;
  }
  .plate-fallback {
    aspect-ratio: 16 / 10;
    background: radial-gradient(circle at 20% 25%, rgba(232,93,63,0.16), transparent 55%),
                linear-gradient(135deg, #16161C 0%, #0D0D11 100%);
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    font-family: var(--mono);
    color: var(--ink-3);
    font-size: 11px;
  }
  .plate-fallback-title {
    font-family: var(--serif);
    font-size: 18px;
    color: var(--ink);
    line-height: 1.4;
  }

  .ch-prose {
    margin: 0;
    font-size: 15px;
    line-height: 1.85;
    color: var(--ink-2);
    letter-spacing: 0.015em;
  }
  .ch-quote {
    margin: 18px 0 0;
    padding: 12px 14px;
    border-left: 2px solid var(--brass);
    background: rgba(212, 163, 89, 0.05);
    font-family: var(--serif);
    font-size: 14px;
    line-height: 1.7;
    color: var(--ink);
  }
  .ch-quote-src {
    margin-top: 6px;
    font-family: var(--mono);
    font-size: 10px;
    color: var(--ink-3);
  }
  .telemetry-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 18px;
    padding-top: 14px;
    border-top: 1px dashed var(--line);
  }
  .tele-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 9px;
    border: 1px solid var(--line);
    border-radius: 2px;
    background: rgba(255, 255, 255, 0.02);
    font-family: var(--mono);
    font-size: 11px;
  }
  .tele-k { color: var(--ink-3); }
  .tele-v { color: var(--ink); font-weight: 500; }

  /* 365-Day Heartbeat Matrix */
  .interlude {
    padding: 42px 22px;
    border-bottom: 1px solid var(--line);
    background: rgba(14, 14, 18, 0.72);
  }
  .section-kicker {
    font-family: var(--mono);
    font-size: 10.5px;
    letter-spacing: 0.16em;
    color: var(--brass);
    margin-bottom: 8px;
  }
  .section-title {
    margin: 0 0 10px;
    font-family: var(--serif);
    font-size: 22px;
    color: var(--ink);
  }
  .section-desc {
    margin: 0 0 18px;
    font-size: 14px;
    line-height: 1.75;
    color: var(--ink-2);
  }
  .heatmap-scroll {
    overflow-x: auto;
    padding: 12px;
    border: 1px solid var(--line);
    background: #0C0C0F;
    border-radius: 3px;
  }
  .heatmap-tip {
    margin-top: 10px;
    min-height: 20px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-2);
  }
  .peak-grid {
    margin-top: 14px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }
  .peak-card {
    padding: 11px 12px;
    border: 1px solid var(--line);
    border-radius: 3px;
    background: rgba(255, 255, 255, 0.02);
  }
  .peak-tag { font-family: var(--mono); font-size: 10px; color: var(--accent); margin-bottom: 4px; }
  .peak-date { font-family: var(--mono); font-size: 13px; color: var(--ink); font-weight: 600; }
  .peak-note { font-size: 12px; color: var(--ink-2); margin-top: 4px; line-height: 1.5; }

  /* Flip Cards Shelf */
  .shelf-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }
  .flip-card {
    perspective: 900px;
    height: 158px;
    cursor: pointer;
  }
  .flip-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    transform-style: preserve-3d;
  }
  .flip-card.flipped .flip-inner { transform: rotateY(180deg); }
  .flip-face {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    border: 1px solid var(--line);
    border-radius: 3px;
    padding: 13px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: var(--bg-card);
  }
  .flip-back {
    transform: rotateY(180deg);
    background: #1B1716;
    border-color: rgba(232, 93, 63, 0.4);
  }
  .flip-kind { font-family: var(--mono); font-size: 10px; color: var(--brass); }
  .flip-front-title { font-family: var(--serif); font-size: 15px; line-height: 1.4; color: var(--ink); }
  .flip-meta { font-family: var(--mono); font-size: 10px; color: var(--ink-3); display: flex; justify-content: space-between; }
  .flip-back-text { font-size: 12.5px; line-height: 1.65; color: var(--ink-2); overflow-y: auto; }

  /* Finale Map & Persona */
  .finale {
    position: relative;
    padding: 44px 22px 132px;
  }
  .finale-skill-dock {
    position: fixed;
    right: 20px;
    bottom: 18px;
    z-index: 60;
    width: 372px;
    max-width: calc(100vw - 24px);
    padding: 12px 14px;
    border-radius: 14px;
    background: rgba(14, 16, 24, 0.92);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(212, 163, 89, 0.52);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.55);
    text-align: left;
    font-size: 12px;
    color: rgba(242, 239, 233, 0.9);
  }
  .fsd-actions { display: flex; gap: 6px; margin-top: 8px; }
  .fsd-btn {
    flex: 1; padding: 7px 9px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.22);
    background: rgba(255,255,255,0.08); color: #F2EFE9; font-size: 11px; font-weight: 700;
    text-decoration: none; text-align: center; cursor: pointer; white-space: nowrap;
  }
  .fsd-btn.primary {
    flex: 1.25; border-color: rgba(212,163,89,0.85);
    background: linear-gradient(135deg, #FDE68A, #D4A359); color: #161513; font-weight: 900;
  }
  @media (max-width: 959px) {
    .finale-skill-dock { left: 12px; right: 12px; bottom: max(10px, env(safe-area-inset-bottom)); width: auto; max-width: none; }
  }
  #skillFallbackModal {
    position: fixed; inset: 0; z-index: 999; display: none;
    align-items: center; justify-content: center; padding: 16px;
    background: rgba(6, 8, 14, 0.78); backdrop-filter: blur(12px);
  }
  #skillFallbackModal.open { display: flex; }
  .sfm-box {
    width: min(500px, 94vw); padding: 18px; border-radius: 16px;
    background: #131622; border: 1px solid rgba(212,163,89,0.5); color: #F2EFE9; text-align: left;
  }
  .finale-map-box {
    margin: 18px 0;
    border: 1px solid var(--line-strong);
    border-radius: 4px;
    background: #0B0B0F;
    overflow: hidden;
    position: relative;
  }
  .finale-map-box svg { width: 100%; height: 240px; display: block; }
  .city-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding: 10px 12px;
    border-top: 1px solid var(--line);
    background: rgba(18, 18, 22, 0.9);
  }
  .city-chip {
    font-family: var(--mono);
    font-size: 11px;
    padding: 3px 8px;
    border: 1px solid var(--line);
    border-radius: 2px;
    color: var(--ink-2);
    background: transparent;
    cursor: pointer;
  }
  .city-chip.active { border-color: var(--accent); color: var(--ink); background: var(--accent-soft); }

  .persona-box {
    margin: 24px 0;
    padding: 20px 18px;
    border: 1px solid var(--line-strong);
    background: linear-gradient(145deg, rgba(232,93,63,0.08), rgba(18,18,22,0.92));
    border-radius: 4px;
    text-align: center;
  }
  .persona-kicker { font-family: var(--mono); font-size: 10px; letter-spacing: 0.18em; color: var(--brass); }
  .persona-tag {
    margin: 10px 0 8px;
    font-family: var(--serif);
    font-size: 21px;
    color: var(--ink);
  }
  .persona-signoff {
    margin: 0;
    font-size: 13.5px;
    color: var(--ink-2);
  }

  /* Primary Share CTA */
  .cta-stack {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 22px;
  }
  .btn-primary {
    appearance: none;
    border: none;
    width: 100%;
    padding: 15px 18px;
    border-radius: 3px;
    background: var(--accent);
    color: #FFFDF9;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.04em;
    cursor: pointer;
    box-shadow: 0 10px 28px rgba(232, 93, 63, 0.32);
  }
  .btn-secondary {
    appearance: none;
    text-decoration: none;
    text-align: center;
    border: 1px solid var(--line-strong);
    width: 100%;
    padding: 13px 18px;
    border-radius: 3px;
    background: rgba(242, 239, 233, 0.04);
    color: var(--ink);
    font-size: 14px;
    cursor: pointer;
  }

  /* Floating Quick Share Pill */
  .float-share {
    position: fixed;
    right: max(16px, calc(50% - var(--stage-w) / 2 + 16px));
    bottom: max(18px, env(safe-area-inset-bottom));
    z-index: 45;
    border: 1px solid rgba(232, 93, 63, 0.55);
    background: rgba(16, 16, 20, 0.88);
    backdrop-filter: blur(12px);
    color: var(--ink);
    padding: 10px 14px;
    border-radius: 99px;
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.55);
  }

  /* Lightbox */
  .lightbox {
    position: fixed;
    inset: 0;
    z-index: 120;
    background: rgba(5, 5, 7, 0.94);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }
  .lightbox.open { display: flex; }
  .lightbox img { max-width: 100%; max-height: 78vh; border-radius: 3px; border: 1px solid var(--line); }
  .lightbox-cap { margin-top: 12px; font-family: var(--mono); font-size: 12px; color: var(--ink-2); text-align: center; }

  /* Share Studio Drawer */
  .share-modal {
    position: fixed;
    inset: 0;
    z-index: 130;
    background: rgba(5, 5, 7, 0.92);
    backdrop-filter: blur(12px);
    display: none;
    align-items: flex-end;
    justify-content: center;
  }
  .share-modal.open { display: flex; }
  .share-sheet {
    width: 100%;
    max-width: var(--stage-w);
    max-height: 94svh;
    background: #111116;
    border-top: 1px solid var(--line-strong);
    border-radius: 12px 12px 0 0;
    padding: 16px 18px max(22px, env(safe-area-inset-bottom));
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-y: auto;
  }
  .share-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .share-title { font-family: var(--serif); font-size: 17px; color: var(--ink); }
  .share-close {
    background: transparent;
    border: 1px solid var(--line);
    color: var(--ink-2);
    padding: 4px 10px;
    border-radius: 99px;
    font-size: 12px;
    cursor: pointer;
  }
  .share-tabs {
    display: flex;
    gap: 6px;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .share-tab {
    flex: 0 0 auto;
    border: 1px solid var(--line);
    background: rgba(255, 255, 255, 0.02);
    color: var(--ink-2);
    padding: 6px 11px;
    border-radius: 99px;
    font-size: 12px;
    cursor: pointer;
  }
  .share-tab.active { background: var(--accent); border-color: var(--accent); color: #fff; }
  .share-preview-wrap {
    display: flex;
    justify-content: center;
    background: #08080A;
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 12px;
  }
  .share-preview-img {
    height: min(52vh, 440px);
    width: auto;
    max-width: 100%;
    border-radius: 4px;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.65);
  }
  .share-hint {
    text-align: center;
    font-size: 11.5px;
    color: var(--ink-3);
  }
  .share-actions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  /* Privacy & Encryption Controls inside Share Studio */
  .studio-mode-bar {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    padding: 4px;
    background: #0B0B0F;
    border: 1px solid var(--line);
    border-radius: 6px;
  }
  .studio-mode-btn {
    border: none;
    background: transparent;
    color: var(--ink-2);
    padding: 8px 10px;
    border-radius: 4px;
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.2s, color 0.2s;
  }
  .studio-mode-btn.active {
    background: rgba(232, 93, 63, 0.18);
    color: var(--ink);
    box-shadow: inset 0 0 0 1px rgba(232, 93, 63, 0.45);
  }
  .privacy-box {
    background: #0D0D12;
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 10px 12px;
  }
  .privacy-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    font-family: var(--mono);
    font-size: 10.5px;
    letter-spacing: 0.08em;
    color: var(--brass);
  }
  .privacy-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .priv-toggle {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    border: 1px solid var(--line);
    background: rgba(255,255,255,0.02);
    color: var(--ink-2);
    padding: 5px 10px;
    border-radius: 99px;
    font-size: 11.5px;
    cursor: pointer;
    user-select: none;
  }
  .priv-toggle input { accent-color: var(--accent); margin: 0; cursor: pointer; }
  .priv-toggle.on {
    border-color: rgba(232, 93, 63, 0.6);
    background: rgba(232, 93, 63, 0.12);
    color: var(--ink);
  }
  .html-export-panel {
    display: none;
    flex-direction: column;
    gap: 12px;
    background: #0B0B0F;
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 14px;
  }
  .html-export-panel.active { display: flex; }
  .field-group { display: flex; flex-direction: column; gap: 6px; }
  .field-label { font-size: 12px; color: var(--ink-2); }
  .field-input {
    width: 100%;
    padding: 10px 12px;
    border-radius: 4px;
    border: 1px solid var(--line-strong);
    background: #14141A;
    color: var(--ink);
    font-size: 13.5px;
    outline: none;
  }
  .field-input:focus { border-color: var(--accent); }
  .export-summary {
    font-size: 12px;
    line-height: 1.6;
    color: var(--ink-2);
    background: rgba(242, 239, 233, 0.03);
    border-left: 2px solid var(--brass);
    padding: 8px 10px;
  }
  .export-status {
    font-size: 12px;
    color: var(--brass);
    min-height: 18px;
    text-align: center;
  }

  /* Encrypted Gate Overlay (only shown on password-protected exported HTML) */
  .lock-gate {
    position: fixed;
    inset: 0;
    z-index: 200;
    background: radial-gradient(circle at 50% 25%, #17151D 0%, #070709 70%);
    display: none;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }
  .lock-gate.open { display: flex; }
  .lock-card {
    width: 100%;
    max-width: 380px;
    background: #111116;
    border: 1px solid var(--line-strong);
    border-radius: 6px;
    padding: 28px 22px;
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.75);
  }
  .lock-kicker { font-family: var(--mono); font-size: 10.5px; letter-spacing: 0.18em; color: var(--brass); }
  .lock-title { margin: 10px 0 8px; font-family: var(--serif); font-size: 24px; color: var(--ink); }
  .lock-desc { margin: 0 0 18px; font-size: 13px; line-height: 1.65; color: var(--ink-2); }
  .lock-err { margin-top: 10px; font-size: 12px; color: var(--accent); min-height: 18px; }
</style>
</head>
<body>
<div class="grain"></div>

<!-- Offline Decrypt Gate (hidden unless payload is encrypted) -->
<div class="lock-gate" id="lockGate">
  <div class="lock-card">
    <div class="lock-kicker" id="lockKicker">2026 // ENCRYPTED ARCHIVE</div>
    <h1 class="lock-title">此年度档案已加密</h1>
    <p class="lock-desc" id="lockHint">输入分享者设置的口令后，在本地浏览器离线解密查看。</p>
    <div class="field-group">
      <input class="field-input" id="unlockPwdInput" type="password" placeholder="输入访问口令" autocomplete="off" />
      <button class="btn-primary" id="unlockBtn" style="margin-top:6px;">解锁查看</button>
    </div>
    <div class="lock-err" id="lockErr"></div>
  </div>
</div>

<!-- Live Ambient Cartographic Map -->
<div class="ambient-map-wrap">
  <svg id="ambientMap" viewBox="0 0 1000 500" preserveAspectRatio="xMidYMid slice"></svg>
</div>

<main class="stage" id="appStage">
  <!-- Sticky Spatio-Temporal HUD -->
  <header class="hud">
    <div class="hud-left">
      <span class="hud-year" id="hudYear">2026</span>
      <span>//</span>
      <span class="hud-month" id="hudMonth">PROLOGUE</span>
    </div>
    <div class="hud-right">
      <span class="hud-ping"></span>
      <span id="hudLoc">LOCATING...</span>
    </div>
    <div class="hud-progress"><div class="hud-progress-fill" id="hudBar"></div></div>
  </header>

  <div id="mount"></div>
</main>

<button class="float-share" id="floatShareBtn">分享 / 脱敏</button>

<!-- Lightbox -->
<div class="lightbox" id="lightbox">
  <img id="lightboxImg" alt="" />
  <div class="lightbox-cap" id="lightboxCap"></div>
</div>

<!-- Native Canvas Share & Privacy Studio -->
<div class="share-modal" id="shareModal">
  <div class="share-sheet">
    <div class="share-top">
      <div class="share-title">分享与隐私工作室</div>
      <button class="share-close" id="closeShareBtn">关闭</button>
    </div>

    <div class="privacy-box" id="privacyBox">
      <div class="privacy-head">
        <span>PRIVACY CONTROLS · 实时生效于网页、组图与导出 HTML</span>
        <span id="privacyBadge">完整原版</span>
      </div>
      <div class="privacy-pills">
        <label class="priv-toggle" id="lblHideAuthor"><input type="checkbox" id="chkHideAuthor" />隐去昵称/作者</label>
        <label class="priv-toggle" id="lblHideProjects"><input type="checkbox" id="chkHideProjects" />泛化项目/仓库名</label>
        <label class="priv-toggle" id="lblBlurCoords"><input type="checkbox" id="chkBlurCoords" />隐藏精确经纬度</label>
        <label class="priv-toggle" id="lblHideQuotes"><input type="checkbox" id="chkHideQuotes" />隐藏朋友圈原话</label>
      </div>
    </div>

    <div class="studio-mode-bar">
      <button class="studio-mode-btn active" id="modeCardsBtn">9:16 朋友圈组图</button>
      <button class="studio-mode-btn" id="modeHtmlBtn">导出脱敏 / 加密 HTML</button>
    </div>

    <div id="cardsPanel" style="display:flex;flex-direction:column;gap:10px;">
      <div class="share-tabs" id="shareTabs"></div>
      <div class="share-preview-wrap">
        <img class="share-preview-img" id="sharePreviewImg" alt="分享卡片预览" />
      </div>
      <div class="share-hint">手机微信内可直接长按上方卡片保存；电脑端点击下方按钮下载原图（1080×1920）</div>
      <div class="share-actions">
        <button class="btn-secondary" id="downloadOneBtn">保存当前卡片</button>
        <button class="btn-primary" id="downloadAllBtn">保存全套 5 张</button>
      </div>
    </div>

    <div class="html-export-panel" id="htmlExportPanel">
      <div class="export-summary" id="exportSummary">
        导出时将按上方勾选的脱敏项永久清洗数据，原始未脱敏内容不会写入导出文件。
      </div>
      <div class="field-group">
        <label class="field-label" for="exportPwdInput">可选访问密码（留空则直接导出脱敏版 HTML，填写则离线加密）</label>
        <input class="field-input" id="exportPwdInput" type="password" placeholder="例如：2026nanjing（留空 = 不加密）" autocomplete="new-password" />
      </div>
      <div class="field-group">
        <label class="field-label" for="exportHintInput">密码提示语（可选，会显示在对方打开时的锁屏页）</label>
        <input class="field-input" id="exportHintInput" type="text" placeholder="例如：我今年去过最多次的城市拼音" />
      </div>
      <button class="btn-primary" id="exportHtmlBtn">导出独立可分享 HTML</button>
      <div class="export-status" id="exportStatus"></div>
    </div>
  </div>
</div>

<script id="appPayload" type="application/json">__STORY_JSON__</script>
<script>
const WORLD_POLYLINES = __WORLD_POLYLINES__;
const PRIVACY = { hideAuthor: false, hideProjects: false, blurCoords: false, hideQuotes: false };
let RAW_STORY = null;
let STORY = null;
let STOPS = [];
let staticBound = false;
let currentScrollObserver = null;

// ---------------------------------------------------------------------------
// Offline Crypto Engine (Web Crypto AES-256-GCM + Pure-JS SHA-256 CTR/HMAC fallback for file://)
// ---------------------------------------------------------------------------
const TE = new TextEncoder(), TD = new TextDecoder();
function u8ToB64(u8) {
  let s = '';
  const step = 0x8000;
  for (let i = 0; i < u8.length; i += step) s += String.fromCharCode.apply(null, u8.subarray(i, i + step));
  return btoa(s);
}
function b64ToU8(b64) {
  const bin = atob(b64), out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}
function randomBytes(n) {
  const out = new Uint8Array(n);
  if (window.crypto && window.crypto.getRandomValues) {
    window.crypto.getRandomValues(out);
  } else {
    for (let i = 0; i < n; i++) out[i] = Math.floor(Math.random() * 256);
  }
  return out;
}
// Compact pure-JS SHA-256 (RFC 6234) for file:// fallback when crypto.subtle is absent
function sha256Bytes(msg) {
  const K = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
  ];
  let H0=0x6a09e667,H1=0xbb67ae85,H2=0x3c6ef372,H3=0xa54ff53a,H4=0x510e527f,H5=0x9b05688c,H6=0x1f83d9ab,H7=0x5be0cd19;
  const bitLen = msg.length * 8;
  const padLen = ((msg.length + 9 + 63) >> 6) << 6;
  const buf = new Uint8Array(padLen);
  buf.set(msg);
  buf[msg.length] = 0x80;
  const dv = new DataView(buf.buffer);
  dv.setUint32(padLen - 8, Math.floor(bitLen / 0x100000000), false);
  dv.setUint32(padLen - 4, bitLen >>> 0, false);
  const W = new Uint32Array(64);
  for (let off = 0; off < padLen; off += 64) {
    for (let i = 0; i < 16; i++) W[i] = dv.getUint32(off + i * 4, false);
    for (let i = 16; i < 64; i++) {
      const s0 = ((W[i-15]>>>7)|(W[i-15]<<25)) ^ ((W[i-15]>>>18)|(W[i-15]<<14)) ^ (W[i-15]>>>3);
      const s1 = ((W[i-2]>>>17)|(W[i-2]<<15)) ^ ((W[i-2]>>>19)|(W[i-2]<<13)) ^ (W[i-2]>>>10);
      W[i] = (W[i-16] + s0 + W[i-7] + s1) >>> 0;
    }
    let a=H0,b=H1,c=H2,d=H3,e=H4,f=H5,g=H6,h=H7;
    for (let i = 0; i < 64; i++) {
      const S1 = ((e>>>6)|(e<<26)) ^ ((e>>>11)|(e<<21)) ^ ((e>>>25)|(e<<7));
      const ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + K[i] + W[i]) >>> 0;
      const S0 = ((a>>>2)|(a<<30)) ^ ((a>>>13)|(a<<19)) ^ ((a>>>22)|(a<<10));
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      h=g; g=f; f=e; e=(d+t1)>>>0; d=c; c=b; b=a; a=(t1+t2)>>>0;
    }
    H0=(H0+a)>>>0; H1=(H1+b)>>>0; H2=(H2+c)>>>0; H3=(H3+d)>>>0;
    H4=(H4+e)>>>0; H5=(H5+f)>>>0; H6=(H6+g)>>>0; H7=(H7+h)>>>0;
  }
  const out = new Uint8Array(32), odv = new DataView(out.buffer);
  [H0,H1,H2,H3,H4,H5,H6,H7].forEach((v, i) => odv.setUint32(i*4, v, false));
  return out;
}
function hmacSha256(key, data) {
  const k = key.length > 64 ? sha256Bytes(key) : key;
  const ipad = new Uint8Array(64 + data.length), opad = new Uint8Array(64 + 32);
  for (let i = 0; i < 64; i++) { const b = k[i] || 0; ipad[i] = b ^ 0x36; opad[i] = b ^ 0x5c; }
  ipad.set(data, 64);
  opad.set(sha256Bytes(ipad), 64);
  return sha256Bytes(opad);
}
function deriveKeyFallback(pwdBytes, salt, iters = 25000) {
  let u = new Uint8Array(salt.length + 4);
  u.set(salt); u[salt.length + 3] = 1;
  u = hmacSha256(pwdBytes, u);
  const dk = new Uint8Array(u);
  for (let i = 1; i < iters; i++) {
    u = hmacSha256(pwdBytes, u);
    for (let j = 0; j < 32; j++) dk[j] ^= u[j];
  }
  return dk;
}
function streamXorSha256(key, iv, data) {
  const out = new Uint8Array(data.length);
  const blockIn = new Uint8Array(key.length + iv.length + 4);
  blockIn.set(key, 0); blockIn.set(iv, key.length);
  const dv = new DataView(blockIn.buffer);
  for (let off = 0, ctr = 0; off < data.length; off += 32, ctr++) {
    dv.setUint32(key.length + iv.length, ctr, false);
    const ks = sha256Bytes(blockIn);
    const end = Math.min(32, data.length - off);
    for (let j = 0; j < end; j++) out[off + j] = data[off + j] ^ ks[j];
  }
  return out;
}
async function encryptStoryPayload(storyObj, password, hint) {
  const plain = TE.encode(JSON.stringify(storyObj));
  const salt = randomBytes(16);
  const iv = randomBytes(12);
  // Universal authenticated encryption (PBKDF2-SHA256 + SHA-256 CTR + Encrypt-then-MAC HMAC-SHA256)
  // Works identically offline under file://, https://, Safari, Chrome, and WeChat mobile browser.
  const dk = deriveKeyFallback(TE.encode(password), salt, 25000);
  const encKey = sha256Bytes(new Uint8Array([...dk, 1]));
  const macKey = sha256Bytes(new Uint8Array([...dk, 2]));
  const ct = streamXorSha256(encKey, iv, plain);
  const macIn = new Uint8Array(iv.length + ct.length);
  macIn.set(iv, 0); macIn.set(ct, iv.length);
  const mac = hmacSha256(macKey, macIn);
  return { __encrypted: true, alg: 'sha256-ctr-hmac', year: storyObj.meta?.year || 2026, hint: hint || '', salt: u8ToB64(salt), iv: u8ToB64(iv), mac: u8ToB64(mac), ct: u8ToB64(ct) };
}
async function decryptStoryPayload(bundle, password) {
  const salt = b64ToU8(bundle.salt), iv = b64ToU8(bundle.iv), ct = b64ToU8(bundle.ct);
  if (bundle.alg === 'aes-gcm') {
    if (!(window.crypto && window.crypto.subtle)) {
      throw new Error('当前浏览器限制了本地 file:// 的 Web Crypto，请通过本地静态服务或 Safari 打开');
    }
    const baseKey = await crypto.subtle.importKey('raw', TE.encode(password), 'PBKDF2', false, ['deriveKey']);
    const aesKey = await crypto.subtle.deriveKey(
      { name: 'PBKDF2', salt, iterations: 120000, hash: 'SHA-256' },
      baseKey, { name: 'AES-GCM', length: 256 }, false, ['decrypt']
    );
    const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, aesKey, ct);
    return JSON.parse(TD.decode(pt));
  }
  const dk = deriveKeyFallback(TE.encode(password), salt, 25000);
  const encKey = sha256Bytes(new Uint8Array([...dk, 1]));
  const macKey = sha256Bytes(new Uint8Array([...dk, 2]));
  const macIn = new Uint8Array(iv.length + ct.length);
  macIn.set(iv, 0); macIn.set(ct, iv.length);
  const expected = u8ToB64(hmacSha256(macKey, macIn));
  if (expected !== bundle.mac) throw new Error('口令不正确');
  const pt = streamXorSha256(encKey, iv, ct);
  return JSON.parse(TD.decode(pt));
}

// ---------------------------------------------------------------------------
// Live Privacy Redaction Engine
// ---------------------------------------------------------------------------
function applyReplacementsDeep(node, pairs) {
  if (!pairs.length) return node;
  if (typeof node === 'string') {
    let s = node;
    for (const [from, to] of pairs) {
      if (from) s = s.split(from).join(to);
    }
    return s;
  }
  if (Array.isArray(node)) return node.map(item => applyReplacementsDeep(item, pairs));
  if (node && typeof node === 'object') {
    const out = {};
    for (const [k, v] of Object.entries(node)) {
      // Never mutate embedded base64 media URIs
      if (k === 'cover_src' || k === 'video_src' || k === 'src' || k === 'privacy_rules') {
        out[k] = v;
      } else {
        out[k] = applyReplacementsDeep(v, pairs);
      }
    }
    return out;
  }
  return node;
}

function buildEffectiveStory(raw, opts) {
  let copy = JSON.parse(JSON.stringify(raw));
  const rules = raw.privacy_rules || {};
  const pairs = [];
  if (opts.hideAuthor) {
    (rules.author_aliases || []).forEach(p => pairs.push(p));
    if (copy.meta) copy.meta.author = 'ARCHIVE';
  }
  if (opts.hideProjects) {
    (rules.project_replacements || []).forEach(p => pairs.push(p));
  }
  if (pairs.length) copy = applyReplacementsDeep(copy, pairs);
  if (opts.hideQuotes) {
    (copy.chapters || []).forEach(ch => { ch.quote = null; ch.quote_source = null; });
  }
  copy._redacted_flags = { ...opts };
  return copy;
}

function rebuildStops() {
  STOPS = [];
  (STORY.chapters || []).forEach((ch, idx) => {
    if (ch.location && ch.location.lat != null && ch.location.lon != null) {
      STOPS.push({ ...ch.location, chapterIdx: idx, chapterId: ch.id, month: ch.month_label });
    }
  });
  if (!STOPS.length && STORY.home_base) {
    STOPS.push({ ...STORY.home_base, chapterIdx: 0, chapterId: 'home', month: '' });
  }
}

// ---------------------------------------------------------------------------
// Projection Helpers (Equirectangular 1000x500 canvas for crisp SVG + Canvas)
// ---------------------------------------------------------------------------
function proj(lat, lon) {
  const x = ((lon + 180) / 360) * 1000;
  const y = ((90 - lat) / 180) * 500;
  return [x, y];
}

function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371, rad = Math.PI / 180;
  const dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLon / 2) ** 2;
  return Math.round(2 * R * Math.asin(Math.min(1, Math.sqrt(a))));
}

function fmtCoord(loc) {
  if (!loc || loc.lat == null || loc.lon == null) return loc?.name || '';
  if (PRIVACY.blurCoords) return loc.name || '';
  const ns = loc.lat >= 0 ? 'N' : 'S';
  const ew = loc.lon >= 0 ? 'E' : 'W';
  return `${loc.name} · ${Math.abs(loc.lat).toFixed(2)}°${ns} ${Math.abs(loc.lon).toFixed(2)}°${ew}`;
}

function bezierArcPath(p1, p2) {
  const mx = (p1[0] + p2[0]) / 2;
  const my = (p1[1] + p2[1]) / 2;
  const dx = p2[0] - p1[0], dy = p2[1] - p1[1];
  const dist = Math.hypot(dx, dy);
  const lift = Math.min(24, dist * 0.28);
  return `M ${p1[0].toFixed(2)} ${p1[1].toFixed(2)} Q ${mx.toFixed(2)} ${(my - lift).toFixed(2)} ${p2[0].toFixed(2)} ${p2[1].toFixed(2)}`;
}

// ---------------------------------------------------------------------------
// Build Ambient Map SVG + Smooth Camera Fly-To
// ---------------------------------------------------------------------------
const ambientSvg = document.getElementById('ambientMap');
let currentVB = { x: 640, y: 110, w: 220, h: 110 };
let targetVB = { ...currentVB };

function buildMapInto(svgEl, interactive = false) {
  const ns = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}) => {
    const n = document.createElementNS(ns, tag);
    Object.entries(attrs).forEach(([k, v]) => n.setAttribute(k, String(v)));
    return n;
  };
  svgEl.innerHTML = '';

  // Graticule grid
  const gGrid = el('g');
  for (let lon = -180; lon <= 180; lon += 15) {
    const [x] = proj(0, lon);
    gGrid.appendChild(el('line', { x1: x, y1: 0, x2: x, y2: 500, class: 'map-graticule' }));
  }
  for (let lat = -60; lat <= 75; lat += 15) {
    const [, y] = proj(lat, 0);
    gGrid.appendChild(el('line', { x1: 0, y1: y, x2: 1000, y2: y, class: 'map-graticule' }));
  }
  svgEl.appendChild(gGrid);

  // Land coastlines
  const gLand = el('g');
  WORLD_POLYLINES.forEach(poly => {
    const d = poly.map(([lon, lat], i) => {
      const [x, y] = proj(lat, lon);
      return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(' ');
    gLand.appendChild(el('path', { d, class: 'map-land' }));
  });
  svgEl.appendChild(gLand);

  // Flight arcs
  const gArcs = el('g', { class: 'arcs-layer' });
  for (let i = 1; i < STOPS.length; i++) {
    const a = STOPS[i - 1], b = STOPS[i];
    if (a.name === b.name) continue;
    const pathD = bezierArcPath(proj(a.lat, a.lon), proj(b.lat, b.lon));
    gArcs.appendChild(el('path', { d: pathD, class: interactive ? 'map-arc-active' : 'map-arc-bg', 'data-leg': i }));
  }
  svgEl.appendChild(gArcs);

  // Stop pins
  const gPins = el('g', { class: 'pins-layer' });
  STOPS.forEach((s, i) => {
    const [x, y] = proj(s.lat, s.lon);
    gPins.appendChild(el('circle', { cx: x, cy: y, r: interactive ? 2.6 : 1.7, class: 'map-dot', 'data-stop': i }));
    if (interactive) {
      const lbl = el('text', {
        x: x + 4.5, y: y - 3,
        fill: '#F2EFE9', 'font-size': 7.5, 'font-family': 'PingFang SC, sans-serif', opacity: 0.9,
      });
      lbl.textContent = s.name;
      gPins.appendChild(lbl);
    }
  });
  svgEl.appendChild(gPins);

  // Active radar beacon
  const activeRing = el('circle', { cx: 780, cy: 170, r: 2.6, class: 'map-pulse', id: interactive ? 'finPulse' : 'ambPulse' });
  const activeDot = el('circle', { cx: 780, cy: 170, r: 2.3, class: 'map-dot-active', id: interactive ? 'finDot' : 'ambDot' });
  svgEl.appendChild(activeRing);
  svgEl.appendChild(activeDot);
}

function setMapFocus(lat, lon, spanW = 140, activeStopIdx = -1) {
  const [x, y] = proj(lat, lon);
  const spanH = spanW * 0.5;
  targetVB = {
    x: Math.max(0, Math.min(1000 - spanW, x - spanW / 2)),
    y: Math.max(0, Math.min(500 - spanH, y - spanH / 2)),
    w: spanW,
    h: spanH,
  };
  const dot = document.getElementById('ambDot');
  const ring = document.getElementById('ambPulse');
  if (dot && ring) {
    dot.setAttribute('cx', x); dot.setAttribute('cy', y);
    ring.setAttribute('cx', x); ring.setAttribute('cy', y);
  }
  ambientSvg.querySelectorAll('[data-leg]').forEach(p => {
    const leg = Number(p.getAttribute('data-leg'));
    p.setAttribute('class', leg <= activeStopIdx ? 'map-arc-active' : 'map-arc-bg');
  });
}

function animateCamera() {
  const k = 0.065;
  currentVB.x += (targetVB.x - currentVB.x) * k;
  currentVB.y += (targetVB.y - currentVB.y) * k;
  currentVB.w += (targetVB.w - currentVB.w) * k;
  currentVB.h += (targetVB.h - currentVB.h) * k;
  ambientSvg.setAttribute('viewBox', `${currentVB.x.toFixed(2)} ${currentVB.y.toFixed(2)} ${currentVB.w.toFixed(2)} ${currentVB.h.toFixed(2)}`);
  requestAnimationFrame(animateCamera);
}

// ---------------------------------------------------------------------------
// Render Story DOM
// ---------------------------------------------------------------------------
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function renderStory() {
  document.getElementById('hudYear').textContent = STORY.meta?.year || '2026';
  const mount = document.getElementById('mount');
  const parts = [];

  // 1. Hero
  const hero = STORY.hero || {};
  const heroVisual = hero.video_src
    ? `<video src="${esc(hero.video_src)}" autoplay muted loop playsinline></video>`
    : hero.cover_src
      ? `<img src="${esc(hero.cover_src)}" alt="cover" />`
      : `<div class="plate-fallback" style="height:100%;aspect-ratio:auto;">
           <div>${esc(hero.eyebrow || '')}</div>
           <div class="plate-fallback-title">${esc(STORY.meta?.year || '')} · VISUAL ARCHIVE</div>
         </div>`;

  const metricsHtml = (hero.highlights || []).slice(0, 3).map(h => `
    <div class="metric-box">
      <div class="metric-val"><span class="count-up" data-raw="${esc(h.value)}">${esc(h.value)}</span><span class="metric-unit">${esc(h.unit || '')}</span></div>
      <div class="metric-label">${esc(h.label || '')}</div>
    </div>
  `).join('');

  parts.push(`
    <section class="hero" data-section="hero">
      <div class="eyebrow">
        <span>${esc(hero.eyebrow || `${STORY.meta?.year} · WHAT I DID THIS YEAR`)}</span>
        <span>${esc(STORY.meta?.author || '')}</span>
      </div>
      <div class="hero-plate">
        ${heroVisual}
        <div class="hero-plate-overlay">
          <h1 class="hero-title">${esc(hero.title || '')}</h1>
          <p class="hero-sub">${esc(hero.subtitle || '')}</p>
        </div>
      </div>
      <div class="hero-metrics">${metricsHtml}</div>
      <div class="scroll-cue">
        <div class="scroll-cue-line"></div>
        <span>SCROLL TIMELINE</span>
      </div>
    </section>
  `);

  // 2. Chapters with Spatio-Temporal Flight Jumps
  let prevLoc = STORY.home_base || null;
  (STORY.chapters || []).forEach((ch, idx) => {
    const loc = ch.location;
    if (prevLoc && loc && prevLoc.name !== loc.name && prevLoc.lat != null && loc.lat != null) {
      const km = haversineKm(prevLoc.lat, prevLoc.lon, loc.lat, loc.lon);
      parts.push(`
        <div class="flight-jump">
          <div class="flight-route">
            <span>${esc(prevLoc.name)}</span>
            <span class="flight-arrow">───✈───</span>
            <span>${esc(loc.name)}</span>
          </div>
          <div class="flight-dist">${km.toLocaleString()} KM</div>
        </div>
      `);
    }
    if (loc) prevLoc = loc;

    const mediaList = ch.media || [];
    let mediaHtml = '';
    if (mediaList.length === 1) {
      const m = mediaList[0];
      if (m.src && m.type === 'video') {
        mediaHtml = `<div class="media-single"><video src="${esc(m.src)}" autoplay muted loop playsinline></video><div class="media-caption"><span>${esc(m.caption || '')}</span><span>VIDEO</span></div></div>`;
      } else if (m.src) {
        mediaHtml = `<div class="media-single" data-lb-src="${esc(m.src)}" data-lb-cap="${esc(m.caption || '')}"><img src="${esc(m.src)}" loading="lazy" alt="" /><div class="media-caption"><span>${esc(m.caption || '')}</span><span>CLICK TO ZOOM</span></div></div>`;
      } else {
        mediaHtml = `<div class="media-single"><div class="plate-fallback"><div>${esc(ch.date_anchor || ch.month_label)}</div><div class="plate-fallback-title">${esc(m.caption || ch.title)}</div><div>${esc(fmtCoord(loc))}</div></div></div>`;
      }
    } else if (mediaList.length > 1) {
      const stripItems = mediaList.map(m => {
        if (m.src && m.type === 'video') {
          return `<div class="media-strip-item"><video src="${esc(m.src)}" autoplay muted loop playsinline></video><div class="media-caption"><span>${esc(m.caption || '')}</span><span>VIDEO</span></div></div>`;
        }
        if (m.src) {
          return `<div class="media-strip-item" data-lb-src="${esc(m.src)}" data-lb-cap="${esc(m.caption || '')}"><img src="${esc(m.src)}" loading="lazy" alt="" /><div class="media-caption"><span>${esc(m.caption || '')}</span></div></div>`;
        }
        return `<div class="media-strip-item"><div class="plate-fallback"><div>${esc(ch.month_label)}</div><div class="plate-fallback-title">${esc(m.caption || '')}</div></div></div>`;
      }).join('');
      mediaHtml = `<div class="media-strip">${stripItems}</div>`;
    }

    const quoteHtml = ch.quote ? `
      <blockquote class="ch-quote">
        「${esc(ch.quote)}」
        ${ch.quote_source ? `<div class="ch-quote-src">${esc(ch.quote_source)}</div>` : ''}
      </blockquote>
    ` : '';

    const teleHtml = (ch.telemetry && ch.telemetry.length) ? `
      <div class="telemetry-row">
        ${ch.telemetry.map(t => `<span class="tele-pill"><span class="tele-k">${esc(t.label)}</span><span class="tele-v">${esc(t.value)}</span></span>`).join('')}
      </div>
    ` : '';

    parts.push(`
      <article class="chapter" id="${esc(ch.id || `ch-${idx+1}`)}" data-ch-idx="${idx}">
        <div class="ch-header">
          <span><span class="ch-idx">${esc(ch.index || String(idx + 1).padStart(2, '0'))}</span> · ${esc(ch.month_label || '')}</span>
          ${loc ? `<span class="ch-loc">${esc(loc.name)}</span>` : ''}
        </div>
        <h2 class="ch-title">${esc(ch.title || '')}</h2>
        ${mediaHtml}
        <p class="ch-prose">${esc(ch.narrative || '')}</p>
        ${quoteHtml}
        ${teleHtml}
      </article>
    `);
  });

  // 3. 365-Day Heartbeat Matrix Interlude
  if (STORY.heatmap) {
    const hm = STORY.heatmap;
    parts.push(`
      <section class="interlude" data-section="heatmap">
        <div class="section-kicker">RHYTHM // 365 DAYS</div>
        <h2 class="section-title">${esc(hm.title || '年度活跃热力图')}</h2>
        <p class="section-desc">${esc(hm.summary || '')}</p>
        <div class="heatmap-scroll">
          <svg id="heatmapSvg" width="530" height="84" viewBox="0 0 530 84"></svg>
        </div>
        <div class="heatmap-tip" id="heatmapTip">点击或悬停任意方块查看当日记录</div>
        <div class="peak-grid">
          ${hm.peak_day ? `<div class="peak-card"><div class="peak-tag">PEAK DAY</div><div class="peak-date">${esc(hm.peak_day.date)}</div><div class="peak-note">${esc(hm.peak_day.note)}</div></div>` : ''}
          ${hm.quiet_day ? `<div class="peak-card"><div class="peak-tag" style="color:var(--brass)">QUIET DAY</div><div class="peak-date">${esc(hm.quiet_day.date)}</div><div class="peak-note">${esc(hm.quiet_day.note)}</div></div>` : ''}
        </div>
      </section>
    `);
  }

  // 4. Cultural / Brain Fuel Flip Shelf
  if (STORY.shelf && (STORY.shelf.items || []).length) {
    const sh = STORY.shelf;
    const cardsHtml = sh.items.map((it, i) => `
      <div class="flip-card" data-flip="${i}">
        <div class="flip-inner">
          <div class="flip-face">
            <div class="flip-kind">${esc(it.kind || '')}</div>
            <div class="flip-front-title">${esc(it.front || '')}</div>
            <div class="flip-meta"><span>${esc(it.meta || '')}</span><span>FLIP ↻</span></div>
          </div>
          <div class="flip-face flip-back">
            <div class="flip-kind">${esc(it.front || '')}</div>
            <div class="flip-back-text">${esc(it.back || '')}</div>
          </div>
        </div>
      </div>
    `).join('');
    parts.push(`
      <section class="interlude" data-section="shelf">
        <div class="section-kicker">ARCHIVE // BRAIN FUEL</div>
        <h2 class="section-title">${esc(sh.title || '今年塞进脑子里的东西')}</h2>
        <p class="section-desc">${esc(sh.subtitle || '点击翻开卡片背面。')}</p>
        <div class="shelf-grid">${cardsHtml}</div>
      </section>
    `);
  }

  // 5. Finale Full Footprint Overview & Share Studio CTA
  const fin = STORY.finale || {};
  const uniqueCities = [];
  STOPS.forEach(s => { if (!uniqueCities.find(u => u.name === s.name)) uniqueCities.push(s); });
  const chipsHtml = uniqueCities.map((c, i) => `<button class="city-chip ${i === 0 ? 'active' : ''}" data-city-idx="${i}">${esc(c.name)}</button>`).join('');

  parts.push(`
    <section class="finale" data-section="finale">
      <div class="section-kicker">FINALE // FULL FOOTPRINT</div>
      <h2 class="section-title">${esc(fin.title || '这一年跑完的路线')}</h2>
      <p class="section-desc">${esc(fin.summary || '')}</p>
      <div class="finale-map-box">
        <svg id="finaleMap" viewBox="620 90 250 140"></svg>
        <div class="city-chips">${chipsHtml}</div>
      </div>
      <div class="persona-box">
        <div class="persona-kicker">${esc(STORY.meta?.year || '2026')} ANNUAL STAMP</div>
        <div class="persona-tag">${esc(fin.persona_tag || '')}</div>
        <p class="persona-signoff">${esc(fin.signoff || '')}</p>
      </div>
      <div class="cta-stack">
        <button class="btn-primary" id="openShareMainBtn">生成朋友圈 9:16 高清分享卡</button>
        ${fin.share_reel_available ? `<a class="btn-secondary" href="${esc(fin.share_reel)}" download>保存年度竖屏短视频（MP4）</a>` : ''}
      </div>
    </section>
    <aside class="finale-skill-dock" aria-label="同款开源 Skill">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <span style="font-weight:800;color:#FFFFFF;">想做一份你的同款年度长卷？</span>
        <span style="font-family:Menlo,monospace;font-size:9.5px;padding:2px 7px;border-radius:999px;border:1px solid rgba(212,163,89,0.5);color:#FDE68A;">OPEN SKILL</span>
      </div>
      <div style="margin-top:4px;font-family:Menlo,monospace;font-size:10.5px;color:rgba(242,239,233,0.72);">github.com/modelzen/what-i-did-this-year</div>
      <div class="fsd-actions">
        <a class="fsd-btn primary" id="openSkillRepoBtn" href="https://github.com/modelzen/what-i-did-this-year" target="_blank" rel="noopener noreferrer">前往 GitHub ↗</a>
        <button type="button" class="fsd-btn" id="copySkillUrlBtn">复制链接</button>
        <button type="button" class="fsd-btn" id="copySkillCmdBtn">复制 npx 命令</button>
      </div>
    </aside>
    <div id="skillFallbackModal" role="dialog" aria-modal="true" aria-label="开源 Skill 地址与安装命令">
      <div class="sfm-box">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px;">
          <strong style="font-size:15px;color:#FDE68A;">已自动复制 GitHub 仓库地址</strong>
          <button type="button" id="sfmCloseBtn" style="border:1px solid rgba(255,255,255,0.2);background:rgba(255,255,255,0.08);color:#fff;border-radius:999px;width:28px;height:28px;cursor:pointer;">×</button>
        </div>
        <p style="margin:0 0 12px;font-size:12px;line-height:1.55;color:rgba(242,239,233,0.78);">当前页面运行在禁止弹窗的内嵌沙箱（如飞书妙搭）中。地址已自动复制，粘贴到浏览器即可打开；也可复制下方命令安装到 AI Agent。</p>
        <div style="display:flex;gap:6px;margin-bottom:8px;">
          <input readonly value="https://github.com/modelzen/what-i-did-this-year" style="flex:1;min-width:0;padding:8px 10px;border-radius:8px;border:1px solid rgba(255,255,255,0.18);background:rgba(255,255,255,0.06);color:#fff;font-family:Menlo,monospace;font-size:11px;" />
          <button type="button" class="fsd-btn" style="flex:0 0 auto;border-radius:8px;" id="sfmCopyUrl">复制链接</button>
        </div>
        <div style="display:flex;gap:6px;">
          <input readonly value="npx skills@latest add modelzen/what-i-did-this-year" style="flex:1;min-width:0;padding:8px 10px;border-radius:8px;border:1px solid rgba(255,255,255,0.18);background:rgba(255,255,255,0.06);color:#fff;font-family:Menlo,monospace;font-size:11px;" />
          <button type="button" class="fsd-btn" style="flex:0 0 auto;border-radius:8px;" id="sfmCopyCmd">复制命令</button>
        </div>
      </div>
    </div>
  `);

  mount.innerHTML = parts.join('');
  (function bindSkillDock(){
    const U = 'https://github.com/modelzen/what-i-did-this-year';
    const C = 'npx skills@latest add modelzen/what-i-did-this-year';
    const copy = async (t) => {
      try { if (navigator.clipboard) { await navigator.clipboard.writeText(t); return; } } catch {}
      const ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove();
    };
    const modal = document.getElementById('skillFallbackModal');
    const openBtn = document.getElementById('openSkillRepoBtn');
    if (openBtn) openBtn.addEventListener('click', async (e) => {
      e.preventDefault();
      let w = null;
      try { w = window.open(U, '_blank'); if (w) w.opener = null; } catch {}
      if (!w || w.closed) { await copy(U); if (modal) modal.classList.add('open'); }
    });
    const flash = (b, txt) => { const o = b.textContent; b.textContent = txt; setTimeout(() => { b.textContent = o; }, 1600); };
    const uBtn = document.getElementById('copySkillUrlBtn');
    if (uBtn) uBtn.addEventListener('click', async () => { await copy(U); flash(uBtn, '已复制'); });
    const cBtn = document.getElementById('copySkillCmdBtn');
    if (cBtn) cBtn.addEventListener('click', async () => { await copy(C); flash(cBtn, '已复制'); });
    const sClose = document.getElementById('sfmCloseBtn');
    if (sClose && modal) sClose.addEventListener('click', () => modal.classList.remove('open'));
    if (modal) modal.addEventListener('click', (e) => { if (e.target === modal) modal.classList.remove('open'); });
    const sU = document.getElementById('sfmCopyUrl');
    if (sU) sU.addEventListener('click', async () => { await copy(U); flash(sU, '已复制'); });
    const sC = document.getElementById('sfmCopyCmd');
    if (sC) sC.addEventListener('click', async () => { await copy(C); flash(sC, '已复制'); });
  })();
  renderHeatmap();
  renderFinaleMap(uniqueCities);
  bindInteractions();
}

function renderHeatmap() {
  const svg = document.getElementById('heatmapSvg');
  if (!svg || !STORY.heatmap) return;
  const ns = 'http://www.w3.org/2000/svg';
  const palette = ['#191920', '#3C2725', '#733429', '#B44530', '#E85D3F'];
  const days = STORY.heatmap.days || [];
  const dayMap = new Map(days.map(d => [d.date, d]));
  const year = STORY.meta?.year || 2026;
  const start = new Date(year, 0, 1);
  const tip = document.getElementById('heatmapTip');

  for (let i = 0; i < 366; i++) {
    const cur = new Date(start.getTime() + i * 86400000);
    if (cur.getFullYear() !== year) break;
    const ds = `${year}-${String(cur.getMonth() + 1).padStart(2, '0')}-${String(cur.getDate()).padStart(2, '0')}`;
    const rec = dayMap.get(ds) || { date: ds, level: 0, note: '' };
    const col = Math.floor((i + start.getDay()) / 7);
    const row = cur.getDay();
    const rect = document.createElementNS(ns, 'rect');
    rect.setAttribute('x', col * 10 + 2);
    rect.setAttribute('y', row * 11 + 4);
    rect.setAttribute('width', 7.5);
    rect.setAttribute('height', 7.5);
    rect.setAttribute('rx', 1.5);
    rect.setAttribute('fill', palette[Math.min(4, Math.max(0, rec.level || 0))]);
    rect.style.cursor = 'pointer';
    const show = () => {
      tip.textContent = rec.note ? `${ds} · ${rec.note}` : `${ds} · 活跃等级 ${rec.level || 0}/4`;
    };
    rect.addEventListener('mouseenter', show);
    rect.addEventListener('click', show);
    svg.appendChild(rect);
  }
}

function renderFinaleMap(uniqueCities) {
  const svg = document.getElementById('finaleMap');
  if (!svg) return;
  buildMapInto(svg, true);
  if (!uniqueCities.length) return;

  const xs = uniqueCities.map(c => proj(c.lat, c.lon)[0]);
  const ys = uniqueCities.map(c => proj(c.lat, c.lon)[1]);
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const minY = Math.min(...ys), maxY = Math.max(...ys);
  const padX = Math.max(35, (maxX - minX) * 0.4);
  const padY = Math.max(22, (maxY - minY) * 0.45);
  const w = Math.max(90, (maxX - minX) + padX * 2);
  const h = Math.max(50, (maxY - minY) + padY * 2);
  const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
  svg.setAttribute('viewBox', `${(cx - w / 2).toFixed(1)} ${(cy - h / 2).toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`);

  const focusPin = (c) => {
    const [px, py] = proj(c.lat, c.lon);
    const d = document.getElementById('finDot');
    const r = document.getElementById('finPulse');
    if (d && r) { d.setAttribute('cx', px); d.setAttribute('cy', py); r.setAttribute('cx', px); r.setAttribute('cy', py); }
  };
  focusPin(uniqueCities[0]);
  document.querySelectorAll('.city-chip').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.city-chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      focusPin(uniqueCities[Number(btn.dataset.cityIdx)]);
    });
  });
}

function bindInteractions() {
  // Lightbox items
  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightboxImg');
  const lbCap = document.getElementById('lightboxCap');
  document.querySelectorAll('[data-lb-src]').forEach(el => {
    el.addEventListener('click', () => {
      lbImg.src = el.dataset.lbSrc;
      lbCap.textContent = el.dataset.lbCap || '';
      lb.classList.add('open');
    });
  });

  // Flip cards
  document.querySelectorAll('.flip-card').forEach(card => {
    card.addEventListener('click', () => card.classList.toggle('flipped'));
  });

  // Scroll spy for chapters + ambient camera Fly-To + HUD sync
  const hudMonth = document.getElementById('hudMonth');
  const hudLoc = document.getElementById('hudLoc');
  const hudBar = document.getElementById('hudBar');

  if (currentScrollObserver) currentScrollObserver.disconnect();
  const chEls = Array.from(document.querySelectorAll('.chapter'));
  currentScrollObserver = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.isIntersecting) {
        en.target.classList.add('visible');
        const idx = Number(en.target.dataset.chIdx);
        const ch = (STORY.chapters || [])[idx];
        if (ch) {
          hudMonth.textContent = ch.month_label || `CH.${idx + 1}`;
          if (ch.location) {
            hudLoc.textContent = fmtCoord(ch.location);
            const stopIdx = STOPS.findIndex(s => s.chapterIdx === idx);
            setMapFocus(ch.location.lat, ch.location.lon, 115, stopIdx);
          }
        }
      }
    });
  }, { threshold: 0.25, rootMargin: '-12% 0px -35% 0px' });
  chEls.forEach(el => {
    if (el.getBoundingClientRect().top < window.innerHeight * 0.9) el.classList.add('visible');
    currentScrollObserver.observe(el);
  });

  // Initial HUD
  if (STORY.home_base) {
    hudLoc.textContent = fmtCoord(STORY.home_base);
    setMapFocus(STORY.home_base.lat, STORY.home_base.lon, 150, 0);
  } else if (STOPS[0]) {
    hudLoc.textContent = fmtCoord(STOPS[0]);
    setMapFocus(STOPS[0].lat, STOPS[0].lon, 150, 0);
  }

  // Dynamic CTA inside mount
  document.getElementById('openShareMainBtn')?.addEventListener('click', openShareStudio);

  if (!staticBound) {
    staticBound = true;
    lb.addEventListener('click', () => lb.classList.remove('open'));
    window.addEventListener('scroll', () => {
      const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct = Math.min(100, Math.max(0, (window.scrollY / max) * 100));
      hudBar.style.width = `${pct.toFixed(1)}%`;
    }, { passive: true });
    document.getElementById('floatShareBtn').addEventListener('click', openShareStudio);
    document.getElementById('closeShareBtn').addEventListener('click', () => {
      document.getElementById('shareModal').classList.remove('open');
    });
  }
}

// ---------------------------------------------------------------------------
// Native High-DPI 1080x1920 Canvas Share Studio (Zero external libs, zero CORS)
// ---------------------------------------------------------------------------
const CARD_DEFS = [
  { id: 'cover', label: '01 封面总卡' },
  { id: 'map', label: '02 足迹地图' },
  { id: 'grid', label: '03 高光底片' },
  { id: 'telemetry', label: '04 创作切片' },
  { id: 'closing', label: '05 收尾金句' },
];
const renderedCards = {};
let activeCardId = 'cover';

function loadImageAsync(src) {
  return new Promise(resolve => {
    if (!src) return resolve(null);
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

function drawCoverImage(ctx, img, x, y, w, h) {
  if (!img) {
    const g = ctx.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, '#1B1A22');
    g.addColorStop(1, '#0F0F14');
    ctx.fillStyle = g;
    ctx.fillRect(x, y, w, h);
    return;
  }
  const ir = img.width / img.height;
  const br = w / h;
  let sx = 0, sy = 0, sw = img.width, sh = img.height;
  if (ir > br) {
    sw = img.height * br;
    sx = (img.width - sw) / 2;
  } else {
    sh = img.width / br;
    sy = (img.height - sh) / 2;
  }
  ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
}

function wrapText(ctx, text, x, y, maxW, lineH, maxLines = 8) {
  const chars = Array.from(String(text || ''));
  let line = '', lines = [];
  for (const ch of chars) {
    if (ch === '\n') { lines.push(line); line = ''; continue; }
    const test = line + ch;
    if (ctx.measureText(test).width > maxW && line) {
      lines.push(line);
      line = ch;
    } else {
      line = test;
    }
  }
  if (line) lines.push(line);
  lines = lines.slice(0, maxLines);
  lines.forEach((ln, i) => ctx.fillText(ln, x, y + i * lineH));
  return y + lines.length * lineH;
}

function paintCardFrame(ctx, tagText) {
  const W = 1080, H = 1920;
  ctx.fillStyle = '#0A0A0C';
  ctx.fillRect(0, 0, W, H);
  // Subtle warm top glow
  const g = ctx.createRadialGradient(540, 120, 40, 540, 200, 900);
  g.addColorStop(0, 'rgba(232, 93, 63, 0.11)');
  g.addColorStop(1, 'rgba(10, 10, 12, 0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // Outer editorial border
  ctx.strokeStyle = 'rgba(242, 239, 233, 0.14)';
  ctx.lineWidth = 2;
  ctx.strokeRect(48, 48, W - 96, H - 96);

  // Header metadata
  ctx.fillStyle = '#D4A359';
  ctx.font = '600 24px Menlo, monospace';
  ctx.fillText(`${STORY.meta?.year || '2026'} // ${tagText}`, 92, 118);
  ctx.fillStyle = 'rgba(242, 239, 233, 0.45)';
  ctx.textAlign = 'right';
  ctx.fillText(STORY.meta?.author || 'ARCHIVE', W - 92, 118);
  ctx.textAlign = 'left';

  // Footer
  ctx.strokeStyle = 'rgba(242, 239, 233, 0.12)';
  ctx.beginPath(); ctx.moveTo(92, H - 132); ctx.lineTo(W - 92, H - 132); ctx.stroke();
  ctx.fillStyle = 'rgba(242, 239, 233, 0.42)';
  ctx.font = '22px Menlo, monospace';
  ctx.fillText(`${STORY.meta?.year || '2026'} 今年干了啥 · ${STORY.finale?.persona_tag || ''}`, 92, H - 86);
}

async function generateCardDataUrl(cardId) {
  if (renderedCards[cardId]) return renderedCards[cardId];
  const canvas = document.createElement('canvas');
  canvas.width = 1080;
  canvas.height = 1920;
  const ctx = canvas.getContext('2d');
  const W = 1080;

  const allPhotoSrcs = [];
  if (STORY.hero?.cover_src) allPhotoSrcs.push(STORY.hero.cover_src);
  (STORY.chapters || []).forEach(ch => (ch.media || []).forEach(m => { if (m.src && m.type !== 'video') allPhotoSrcs.push(m.src); }));

  if (cardId === 'cover') {
    paintCardFrame(ctx, 'ANNUAL COVER');
    const coverImg = await loadImageAsync(allPhotoSrcs[0]);
    drawCoverImage(ctx, coverImg, 92, 168, 896, 1020);
    // Gradient mask bottom of photo
    const mg = ctx.createLinearGradient(0, 760, 0, 1188);
    mg.addColorStop(0, 'rgba(10,10,12,0)');
    mg.addColorStop(1, 'rgba(10,10,12,0.92)');
    ctx.fillStyle = mg;
    ctx.fillRect(92, 760, 896, 428);
    ctx.strokeStyle = 'rgba(242,239,233,0.18)';
    ctx.strokeRect(92, 168, 896, 1020);

    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 62px "Songti SC", "STSong", Georgia, serif';
    wrapText(ctx, STORY.hero?.title || '', 124, 1005, 830, 84, 3);

    ctx.fillStyle = 'rgba(242, 239, 233, 0.72)';
    ctx.font = '32px "PingFang SC", sans-serif';
    wrapText(ctx, STORY.share_cards?.cover_line || STORY.hero?.subtitle || '', 92, 1265, 896, 52, 3);

    const hl = (STORY.hero?.highlights || []).slice(0, 3);
    hl.forEach((h, i) => {
      const bx = 92 + i * 308;
      ctx.strokeStyle = 'rgba(242,239,233,0.15)';
      ctx.fillStyle = '#131318';
      ctx.fillRect(bx, 1480, 280, 190);
      ctx.strokeRect(bx, 1480, 280, 190);
      ctx.fillStyle = '#F2EFE9';
      ctx.font = '600 56px Menlo, monospace';
      ctx.fillText(String(h.value || ''), bx + 24, 1568);
      ctx.fillStyle = '#E85D3F';
      ctx.font = '26px "PingFang SC", sans-serif';
      ctx.fillText(String(h.unit || ''), bx + 24, 1612);
      ctx.fillStyle = 'rgba(242,239,233,0.48)';
      ctx.font = '24px "PingFang SC", sans-serif';
      ctx.fillText(String(h.label || ''), bx + 24, 1648);
    });
  } else if (cardId === 'map') {
    paintCardFrame(ctx, 'FOOTPRINTS');
    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 58px "Songti SC", Georgia, serif';
    ctx.fillText(STORY.finale?.title || '这一年跑完的路线', 92, 240);

    // Draw vector map box
    const mx = 92, my = 310, mw = 896, mh = 860;
    ctx.fillStyle = '#0E0E13';
    ctx.fillRect(mx, my, mw, mh);
    ctx.strokeStyle = 'rgba(242,239,233,0.18)';
    ctx.strokeRect(mx, my, mw, mh);

    const uniq = [];
    STOPS.forEach(s => { if (!uniq.find(u => u.name === s.name)) uniq.push(s); });
    const pts = uniq.length ? uniq.map(c => proj(c.lat, c.lon)) : [[780, 175]];
    const minX = Math.min(...pts.map(p => p[0])), maxX = Math.max(...pts.map(p => p[0]));
    const minY = Math.min(...pts.map(p => p[1])), maxY = Math.max(...pts.map(p => p[1]));
    const span = Math.max(85, maxX - minX + 60, (maxY - minY + 45) * (mw / mh));
    const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    const vx0 = cx - span / 2, vy0 = cy - (span * (mh / mw)) / 2;
    const toC = ([px, py]) => [mx + ((px - vx0) / span) * mw, my + ((py - vy0) / (span * (mh / mw))) * mh];

    ctx.save();
    ctx.beginPath(); ctx.rect(mx, my, mw, mh); ctx.clip();
    // Grid
    ctx.strokeStyle = 'rgba(242,239,233,0.06)';
    ctx.lineWidth = 1;
    for (let gx = mx; gx < mx + mw; gx += 64) { ctx.beginPath(); ctx.moveTo(gx, my); ctx.lineTo(gx, my + mh); ctx.stroke(); }
    for (let gy = my; gy < my + mh; gy += 64) { ctx.beginPath(); ctx.moveTo(mx, gy); ctx.lineTo(mx + mw, gy); ctx.stroke(); }
    // Land
    ctx.strokeStyle = 'rgba(242,239,233,0.22)';
    ctx.fillStyle = 'rgba(242,239,233,0.035)';
    ctx.lineWidth = 2;
    WORLD_POLYLINES.forEach(poly => {
      ctx.beginPath();
      poly.forEach(([lon, lat], i) => {
        const [px, py] = toC(proj(lat, lon));
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.fill(); ctx.stroke();
    });
    // Arcs
    ctx.strokeStyle = '#E85D3F';
    ctx.lineWidth = 4;
    for (let i = 1; i < STOPS.length; i++) {
      if (STOPS[i - 1].name === STOPS[i].name) continue;
      const a = toC(proj(STOPS[i - 1].lat, STOPS[i - 1].lon));
      const b = toC(proj(STOPS[i].lat, STOPS[i].lon));
      ctx.beginPath();
      ctx.moveTo(a[0], a[1]);
      ctx.quadraticCurveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 60, b[0], b[1]);
      ctx.stroke();
    }
    // City pins & labels
    uniq.forEach(c => {
      const [px, py] = toC(proj(c.lat, c.lon));
      ctx.fillStyle = '#E85D3F';
      ctx.beginPath(); ctx.arc(px, py, 9, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#F2EFE9';
      ctx.font = '600 28px "PingFang SC", sans-serif';
      ctx.fillText(c.name, px + 16, py + 8);
    });
    ctx.restore();

    // City coordinate list
    ctx.fillStyle = 'rgba(242,239,233,0.78)';
    ctx.font = '32px "PingFang SC", sans-serif';
    wrapText(ctx, STORY.share_cards?.footprint_note || STORY.finale?.summary || '', 92, 1255, 896, 54, 4);

    let ly = 1495;
    uniq.slice(0, 6).forEach((c, idx) => {
      const col = idx % 2, row = Math.floor(idx / 2);
      ctx.fillStyle = '#D4A359';
      ctx.font = '24px Menlo, monospace';
      ctx.fillText(`0${idx + 1}`, 92 + col * 460, ly + row * 72);
      ctx.fillStyle = '#F2EFE9';
      ctx.font = '28px "PingFang SC", sans-serif';
      ctx.fillText(fmtCoord(c), 146 + col * 460, ly + row * 72);
    });
  } else if (cardId === 'grid') {
    paintCardFrame(ctx, 'CONTACT SHEET');
    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 54px "Songti SC", Georgia, serif';
    ctx.fillText('年度底片精选', 92, 232);

    const imgs = await Promise.all(allPhotoSrcs.slice(0, 4).map(loadImageAsync));
    const slots = [
      [92, 290, 434, 540],
      [554, 290, 434, 540],
      [92, 858, 434, 540],
      [554, 858, 434, 540],
    ];
    slots.forEach(([x, y, w, h], i) => {
      drawCoverImage(ctx, imgs[i], x, y, w, h);
      ctx.strokeStyle = 'rgba(242,239,233,0.16)';
      ctx.strokeRect(x, y, w, h);
      const ch = (STORY.chapters || [])[i];
      if (ch) {
        ctx.fillStyle = 'rgba(10,10,12,0.74)';
        ctx.fillRect(x, y + h - 56, w, 56);
        ctx.fillStyle = '#F2EFE9';
        ctx.font = '22px Menlo, monospace';
        ctx.fillText(`${ch.month_label || ''} · ${ch.location?.name || ''}`, x + 16, y + h - 20);
      }
    });

    // Timeline summary strip
    let ty = 1480;
    (STORY.chapters || []).slice(0, 4).forEach(ch => {
      ctx.fillStyle = '#E85D3F';
      ctx.font = '24px Menlo, monospace';
      ctx.fillText(ch.month_label || ch.index || '', 92, ty);
      ctx.fillStyle = 'rgba(242,239,233,0.85)';
      ctx.font = '28px "PingFang SC", sans-serif';
      ctx.fillText((ch.title || '').slice(0, 22), 290, ty);
      ty += 64;
    });
  } else if (cardId === 'telemetry') {
    paintCardFrame(ctx, 'SIGNALS & NOTES');
    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 54px "Songti SC", Georgia, serif';
    ctx.fillText('日常与创作切片', 92, 240);

    ctx.fillStyle = 'rgba(242,239,233,0.78)';
    ctx.font = '34px "PingFang SC", sans-serif';
    wrapText(ctx, STORY.share_cards?.creator_note || STORY.heatmap?.summary || '', 92, 330, 896, 56, 4);

    // Collect telemetry pills across chapters
    const pills = [];
    (STORY.chapters || []).forEach(ch => (ch.telemetry || []).forEach(t => pills.push(t)));
    let py = 610;
    pills.slice(0, 6).forEach((p, idx) => {
      const col = idx % 2, row = Math.floor(idx / 2);
      const bx = 92 + col * 462, by = py + row * 185;
      ctx.fillStyle = '#131319';
      ctx.fillRect(bx, by, 434, 154);
      ctx.strokeStyle = 'rgba(242,239,233,0.14)';
      ctx.strokeRect(bx, by, 434, 154);
      ctx.fillStyle = '#D4A359';
      ctx.font = '24px Menlo, monospace';
      ctx.fillText(String(p.label || ''), bx + 28, by + 56);
      ctx.fillStyle = '#F2EFE9';
      ctx.font = '600 40px Menlo, monospace';
      ctx.fillText(String(p.value || '').slice(0, 18), bx + 28, by + 118);
    });

    // Shelf highlight note
    ctx.fillStyle = 'rgba(232,93,63,0.08)';
    ctx.fillRect(92, 1210, 896, 440);
    ctx.strokeStyle = 'rgba(232,93,63,0.35)';
    ctx.strokeRect(92, 1210, 896, 440);
    ctx.fillStyle = '#E85D3F';
    ctx.font = '24px Menlo, monospace';
    ctx.fillText('BRAIN FUEL // ARCHIVE', 132, 1278);
    ctx.fillStyle = '#F2EFE9';
    ctx.font = '34px "Songti SC", Georgia, serif';
    wrapText(ctx, STORY.share_cards?.shelf_note || (STORY.shelf?.items?.[0]?.back) || '', 132, 1356, 816, 58, 5);
  } else {
    paintCardFrame(ctx, 'EPILOGUE');
    ctx.fillStyle = '#E85D3F';
    ctx.font = '600 180px "Songti SC", Georgia, serif';
    ctx.fillText('“', 82, 460);

    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 58px "Songti SC", Georgia, serif';
    wrapText(ctx, STORY.share_cards?.closing_quote || STORY.finale?.summary || '', 108, 560, 864, 96, 7);

    // Persona stamp
    ctx.strokeStyle = '#D4A359';
    ctx.lineWidth = 2;
    ctx.strokeRect(108, 1340, 864, 240);
    ctx.fillStyle = '#D4A359';
    ctx.font = '24px Menlo, monospace';
    ctx.fillText(`${STORY.meta?.year || '2026'} ANNUAL STAMP`, 148, 1410);
    ctx.fillStyle = '#F2EFE9';
    ctx.font = '600 48px "Songti SC", Georgia, serif';
    ctx.fillText(STORY.finale?.persona_tag || '', 148, 1486);
    ctx.fillStyle = 'rgba(242,239,233,0.68)';
    ctx.font = '30px "PingFang SC", sans-serif';
    ctx.fillText(STORY.finale?.signoff || '', 148, 1546);

    // Fixed open-source Skill attribution colophon
    ctx.fillStyle = 'rgba(212,163,89,0.10)';
    ctx.fillRect(108, 1618, 864, 118);
    ctx.strokeStyle = 'rgba(212,163,89,0.42)';
    ctx.strokeRect(108, 1618, 864, 118);
    ctx.fillStyle = '#D4A359';
    ctx.font = '600 24px Menlo, "PingFang SC", monospace';
    ctx.fillText('同款开源 Skill · github.com/modelzen/what-i-did-this-year', 142, 1664);
    ctx.fillStyle = 'rgba(242,239,233,0.82)';
    ctx.font = '22px Menlo, monospace';
    ctx.fillText('$ npx skills@latest add modelzen/what-i-did-this-year', 142, 1708);
  }

  const url = canvas.toDataURL('image/png');
  renderedCards[cardId] = url;
  return url;
}

async function showCard(cardId) {
  activeCardId = cardId;
  document.querySelectorAll('.share-tab').forEach(t => t.classList.toggle('active', t.dataset.cardId === cardId));
  const imgEl = document.getElementById('sharePreviewImg');
  imgEl.src = await generateCardDataUrl(cardId);
}

async function openShareStudio() {
  const modal = document.getElementById('shareModal');
  const tabs = document.getElementById('shareTabs');
  if (!tabs.children.length) {
    CARD_DEFS.forEach(c => {
      const b = document.createElement('button');
      b.className = 'share-tab';
      b.dataset.cardId = c.id;
      b.textContent = c.label;
      b.addEventListener('click', () => showCard(c.id));
      tabs.appendChild(b);
    });
  }
  modal.classList.add('open');
  await showCard(activeCardId);
}

function openMobileSaveOverlay(dataUrl, titleText) {
  let ov = document.getElementById('mobileSaveOverlay');
  if (!ov) {
    ov = document.createElement('div');
    ov.id = 'mobileSaveOverlay';
    ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:rgba(5,7,12,0.96);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:18px;color:#fff;';
    ov.innerHTML = '<div style="width:100%;max-width:520px;display:flex;justify-content:space-between;align-items:center;"><strong id="msTitle" style="font-size:14px;"></strong><button id="msClose" type="button" style="padding:6px 12px;border-radius:99px;border:1px solid rgba(255,255,255,0.3);background:rgba(255,255,255,0.12);color:#fff;font-weight:700;">关闭 ×</button></div><img id="msImg" style="max-width:92vw;max-height:74vh;object-fit:contain;border-radius:10px;-webkit-touch-callout:default !important;user-select:auto !important;" /><div style="padding:8px 14px;border-radius:10px;background:rgba(253,230,138,0.16);border:1px solid rgba(253,230,138,0.45);color:#FDE68A;font-size:13px;font-weight:700;text-align:center;">长按上方图片 → 选择「保存图片 / 存到相册」</div>';
    document.body.appendChild(ov);
    ov.querySelector('#msClose').addEventListener('click', () => { ov.style.display = 'none'; });
  }
  ov.querySelector('#msTitle').textContent = titleText || '长按保存到相册';
  ov.querySelector('#msImg').src = dataUrl;
  ov.style.display = 'flex';
}

function triggerDownload(dataUrl, filename) {
  const ua = navigator.userAgent || '';
  const isInApp = /Lark|Feishu|MicroMessenger|Weibo|QQ\//i.test(ua);
  const isMobile = /iPhone|iPad|iPod|Android|Mobile/i.test(ua);
  if (isInApp || isMobile) {
    openMobileSaveOverlay(dataUrl, filename);
    return;
  }
  const a = document.createElement('a');
  a.href = dataUrl;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
}

document.getElementById('downloadOneBtn').addEventListener('click', async () => {
  const url = await generateCardDataUrl(activeCardId);
  triggerDownload(url, `what-i-did-this-year-${STORY.meta?.year || '2026'}-${activeCardId}.png`);
});

document.getElementById('downloadAllBtn').addEventListener('click', async () => {
  const btn = document.getElementById('downloadAllBtn');
  btn.textContent = '正在导出 5 张...';
  for (const c of CARD_DEFS) {
    const url = await generateCardDataUrl(c.id);
    triggerDownload(url, `what-i-did-this-year-${STORY.meta?.year || '2026'}-${c.id}.png`);
    await new Promise(r => setTimeout(r, 260));
  }
  btn.textContent = '已保存全套 5 张';
  setTimeout(() => { btn.textContent = '保存全套 5 张'; }, 2400);
});

// ---------------------------------------------------------------------------
// Interactive Privacy Switches + Standalone Redacted / Encrypted HTML Export
// ---------------------------------------------------------------------------
function updatePrivacyUI() {
  const activeLabels = [];
  const pairs = [
    ['hideAuthor', 'chkHideAuthor', 'lblHideAuthor', '隐去昵称'],
    ['hideProjects', 'chkHideProjects', 'lblHideProjects', '泛化项目名'],
    ['blurCoords', 'chkBlurCoords', 'lblBlurCoords', '隐藏精确坐标'],
    ['hideQuotes', 'chkHideQuotes', 'lblHideQuotes', '隐藏朋友圈原话'],
  ];
  for (const [key, chkId, lblId, cn] of pairs) {
    const chk = document.getElementById(chkId);
    const lbl = document.getElementById(lblId);
    if (chk) chk.checked = !!PRIVACY[key];
    if (lbl) lbl.classList.toggle('on', !!PRIVACY[key]);
    if (PRIVACY[key]) activeLabels.push(cn);
  }
  const badge = document.getElementById('privacyBadge');
  if (badge) badge.textContent = activeLabels.length ? `已脱敏 (${activeLabels.length} 项)` : '完整原版';
  const sum = document.getElementById('exportSummary');
  if (sum) {
    sum.textContent = activeLabels.length
      ? `导出 HTML 将永久生效以下脱敏：${activeLabels.join('、')}。未脱敏原文不会写入导出文件。`
      : '当前未勾选任何脱敏项，将按完整内容导出；也可在上方随时勾选脱敏或在下方设置访问密码。';
  }
}

async function applyPrivacyChanges() {
  Object.keys(renderedCards).forEach(k => delete renderedCards[k]);
  STORY = buildEffectiveStory(RAW_STORY, PRIVACY);
  rebuildStops();
  buildMapInto(ambientSvg, false);
  renderStory();
  updatePrivacyUI();
  if (document.getElementById('shareModal').classList.contains('open')) {
    await showCard(activeCardId);
  }
}

['hideAuthor:chkHideAuthor', 'hideProjects:chkHideProjects', 'blurCoords:chkBlurCoords', 'hideQuotes:chkHideQuotes'].forEach(spec => {
  const [key, id] = spec.split(':');
  document.getElementById(id)?.addEventListener('change', e => {
    PRIVACY[key] = !!e.target.checked;
    applyPrivacyChanges();
  });
});

document.getElementById('modeCardsBtn')?.addEventListener('click', () => {
  document.getElementById('modeCardsBtn').classList.add('active');
  document.getElementById('modeHtmlBtn').classList.remove('active');
  document.getElementById('cardsPanel').style.display = 'flex';
  document.getElementById('htmlExportPanel').classList.remove('active');
});
document.getElementById('modeHtmlBtn')?.addEventListener('click', () => {
  document.getElementById('modeHtmlBtn').classList.add('active');
  document.getElementById('modeCardsBtn').classList.remove('active');
  document.getElementById('cardsPanel').style.display = 'none';
  document.getElementById('htmlExportPanel').classList.add('active');
});

function serializeCleanHtmlWithPayload(payloadObj, customTitle) {
  const clone = document.documentElement.cloneNode(true);
  const m = clone.querySelector('#mount');
  if (m) m.innerHTML = '';
  const am = clone.querySelector('#ambientMap');
  if (am) am.innerHTML = '';
  const st = clone.querySelector('#shareTabs');
  if (st) st.innerHTML = '';
  const spi = clone.querySelector('#sharePreviewImg');
  if (spi) spi.removeAttribute('src');
  ['#shareModal', '#lightbox', '#lockGate'].forEach(sel => clone.querySelector(sel)?.classList.remove('open'));
  ['#exportPwdInput', '#exportHintInput', '#unlockPwdInput'].forEach(sel => {
    const inp = clone.querySelector(sel);
    if (inp) { inp.value = ''; inp.removeAttribute('value'); }
  });
  const es = clone.querySelector('#exportStatus');
  if (es) es.textContent = '';
  const t = clone.querySelector('title');
  if (t && customTitle) t.textContent = customTitle;
  const payloadEl = clone.querySelector('#appPayload');
  if (payloadEl) {
    payloadEl.textContent = JSON.stringify(payloadObj).replace(/<\//g, '<\\/');
  }
  return '<!DOCTYPE html>\n' + clone.outerHTML;
}

async function fetchAsDataUrl(src) {
  if (!src || src.startsWith('data:')) return src;
  try {
    const res = await fetch(src, { credentials: 'same-origin' });
    if (!res.ok) return src;
    const blob = await res.blob();
    return await new Promise(resolve => {
      const fr = new FileReader();
      fr.onload = () => resolve(fr.result || src);
      fr.onerror = () => resolve(src);
      fr.readAsDataURL(blob);
    });
  } catch (e) {
    return src;
  }
}

async function inlineRemoteImagesForExport(storyObj) {
  const tasks = [];
  if (storyObj.hero?.cover_src && !storyObj.hero.cover_src.startsWith('data:')) {
    tasks.push(fetchAsDataUrl(storyObj.hero.cover_src).then(u => { storyObj.hero.cover_src = u; }));
  }
  (storyObj.chapters || []).forEach(ch => {
    (ch.media || []).forEach(m => {
      if (m.src && m.type !== 'video' && !m.src.startsWith('data:')) {
        tasks.push(fetchAsDataUrl(m.src).then(u => { m.src = u; }));
      }
    });
  });
  if (tasks.length) await Promise.all(tasks);
  if (storyObj.finale?.share_reel && storyObj.finale.share_reel.startsWith('/')) {
    // Strip platform-relative video link in exported standalone offline file
    storyObj.finale.share_reel_available = false;
  }
}

document.getElementById('exportHtmlBtn')?.addEventListener('click', async () => {
  const btn = document.getElementById('exportHtmlBtn');
  const statusEl = document.getElementById('exportStatus');
  const pwd = (document.getElementById('exportPwdInput')?.value || '').trim();
  const hint = (document.getElementById('exportHintInput')?.value || '').trim();
  btn.disabled = true;
  btn.textContent = pwd ? '正在打包图片并离线加密...' : '正在打包离线 HTML...';
  statusEl.textContent = '';
  await new Promise(r => setTimeout(r, 40));
  try {
    const exportStory = buildEffectiveStory(RAW_STORY, PRIVACY);
    // Remove raw privacy_rules table from exported share copy so original tokens never leak
    delete exportStory.privacy_rules;
    await inlineRemoteImagesForExport(exportStory);
    const year = exportStory.meta?.year || 2026;
    const isRedacted = Object.values(PRIVACY).some(Boolean);
    let payloadToEmbed = exportStory;
    let suffix = isRedacted ? 'redacted' : 'share';
    let title = exportStory.meta?.author && !PRIVACY.hideAuthor
      ? `${year} · ${exportStory.meta.author} 今年干了啥`
      : `${year} · 今年干了啥`;

    if (pwd) {
      payloadToEmbed = await encryptStoryPayload(exportStory, pwd, hint);
      suffix = isRedacted ? 'redacted-encrypted' : 'encrypted';
      title = `${year} · 已加密年度档案`;
    }
    const htmlStr = serializeCleanHtmlWithPayload(payloadToEmbed, title);
    const blob = new Blob([htmlStr], { type: 'text/html;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    triggerDownload(url, `what-i-did-this-year-${year}-${suffix}.html`);
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    statusEl.textContent = pwd
      ? `已导出加密 HTML（PBKDF2 + HMAC 认证加密，双击本地即可输入口令解封）`
      : `已导出独立 HTML（${isRedacted ? '已永久清洗勾选脱敏项' : '完整内容'}，可离线发送查看）`;
  } catch (err) {
    statusEl.textContent = `导出失败：${err.message || err}`;
  } finally {
    btn.disabled = false;
    btn.textContent = '导出独立可分享 HTML';
  }
});

// ---------------------------------------------------------------------------
// Boot (Supports both plain archive and password-encrypted exported archive)
// ---------------------------------------------------------------------------
function startApp(storyObj) {
  RAW_STORY = storyObj;
  if (storyObj._redacted_flags) {
    Object.assign(PRIVACY, storyObj._redacted_flags);
  }
  STORY = buildEffectiveStory(RAW_STORY, PRIVACY);
  rebuildStops();
  buildMapInto(ambientSvg, false);
  renderStory();
  updatePrivacyUI();
  animateCamera();
}

(function boot() {
  const rawText = document.getElementById('appPayload')?.textContent || '{}';
  const payload = JSON.parse(rawText);
  if (payload && payload.__encrypted) {
    const gate = document.getElementById('lockGate');
    const kicker = document.getElementById('lockKicker');
    const hintEl = document.getElementById('lockHint');
    const errEl = document.getElementById('lockErr');
    const inputEl = document.getElementById('unlockPwdInput');
    const btn = document.getElementById('unlockBtn');
    if (kicker) kicker.textContent = `${payload.year || 2026} // ENCRYPTED ARCHIVE`;
    if (hintEl && payload.hint) hintEl.textContent = `密码提示：${payload.hint}`;
    gate.classList.add('open');

    const tryUnlock = async () => {
      const pwd = (inputEl.value || '').trim();
      if (!pwd) { errEl.textContent = '请先输入访问口令'; return; }
      btn.disabled = true;
      btn.textContent = '正在解密...';
      errEl.textContent = '';
      await new Promise(r => setTimeout(r, 30));
      try {
        const decrypted = await decryptStoryPayload(payload, pwd);
        gate.classList.remove('open');
        startApp(decrypted);
      } catch (e) {
        errEl.textContent = '口令不正确或档案已损坏，请重试';
      } finally {
        btn.disabled = false;
        btn.textContent = '解锁查看';
      }
    };
    btn.addEventListener('click', tryUnlock);
    inputEl.addEventListener('keydown', e => { if (e.key === 'Enter') tryUnlock(); });
  } else {
    startApp(payload);
  }
})();
</script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Render story.json to self-contained mobile-first HTML.")
    ap.add_argument("--story", type=Path, required=True, help="Path to validated story.json")
    ap.add_argument("--media-dir", type=Path, default=None, help="Directory with optimized media files")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML path")
    ap.add_argument("--embed-images", action="store_true", default=True, help="Embed images as Data URIs (default: True)")
    ap.add_argument("--external-assets", action="store_true", help="Copy images into ./assets/ instead of embedding")
    args = ap.parse_args()

    embed = not args.external_assets
    story = json.loads(args.story.read_text(encoding="utf-8"))
    payload = prepare_payload(story, args.media_dir, args.out, embed_images=embed)

    year = payload.get("meta", {}).get("year", "2026")
    author = payload.get("meta", {}).get("author", "")
    title = f"{year} · {author} 今年干了啥" if author else f"{year} · 今年干了啥"

    html = (
        HTML_TEMPLATE
        .replace("__PAGE_TITLE__", title)
        .replace("__STORY_JSON__", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
        .replace("__WORLD_POLYLINES__", json.dumps(WORLD_POLYLINES))
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html, encoding="utf-8")
    size_kb = args.out.stat().st_size / 1024.0
    print(json.dumps({"out": str(args.out), "size_kb": round(size_kb, 1), "embedded_images": embed}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
