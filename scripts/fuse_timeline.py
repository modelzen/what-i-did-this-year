#!/usr/bin/env python3
"""
fuse_timeline.py — Merge all `runs/<YEAR>/raw/*.jsonl` into unified spatio-temporal views:
  - fused/events.jsonl       (sorted unified event stream)
  - fused/stats.json         (cross-source & monthly aggregates)
  - fused/geo_stops.json     (chronological travel stops with offline city name resolver)
  - fused/daily_heatmap.json (365/366 day combined activity intensity 0..4)
  - fused/voice_samples.md   (authentic short writing samples for user voice calibration)

Pure Python 3.9+ stdlib.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Offline gazetteer for instant city resolution (major Chinese + global destinations)
CITY_GAZETTEER: List[Tuple[str, float, float]] = [
    ("北京", 39.9042, 116.4074),
    ("上海", 31.2304, 121.4737),
    ("深圳", 22.5431, 114.0579),
    ("广州", 23.1291, 113.2644),
    ("杭州", 30.2741, 120.1551),
    ("成都", 30.5728, 104.0668),
    ("重庆", 29.5630, 106.5516),
    ("南京", 32.0603, 118.7969),
    ("武汉", 30.5928, 114.3055),
    ("西安", 34.3416, 108.9398),
    ("苏州", 31.2989, 120.5853),
    ("厦门", 24.4798, 118.0894),
    ("长沙", 28.2282, 112.9388),
    ("青岛", 36.0671, 120.3826),
    ("大连", 38.9140, 121.6147),
    ("天津", 39.3434, 117.3616),
    ("福州", 26.0745, 119.2965),
    ("泉州", 24.8741, 118.6757),
    ("珠海", 22.2707, 113.5767),
    ("佛山", 23.0218, 113.1219),
    ("东莞", 23.0207, 113.7518),
    ("汕头", 23.3541, 116.6819),
    ("潮州", 23.6569, 116.6226),
    ("三亚", 18.2528, 109.5119),
    ("海口", 20.0440, 110.1999),
    ("昆明", 25.0389, 102.7183),
    ("大理", 25.6065, 100.2676),
    ("丽江", 26.8721, 100.2299),
    ("贵阳", 26.6470, 106.6302),
    ("桂林", 25.2736, 110.2900),
    ("南宁", 22.8170, 108.3665),
    ("郑州", 34.7466, 113.6253),
    ("济南", 36.6512, 117.1201),
    ("合肥", 31.8206, 117.2272),
    ("南昌", 28.6829, 115.8582),
    ("沈阳", 41.8057, 123.4315),
    ("哈尔滨", 45.8038, 126.5349),
    ("长春", 43.8171, 125.3235),
    ("乌鲁木齐", 43.8256, 87.6168),
    ("拉萨", 29.6500, 91.1000),
    ("兰州", 36.0611, 103.8343),
    ("西宁", 36.6171, 101.7782),
    ("银川", 38.4872, 106.2309),
    ("呼和浩特", 40.8426, 111.7492),
    ("太原", 37.8706, 112.5489),
    ("石家庄", 38.0428, 114.5149),
    ("无锡", 31.4912, 120.3119),
    ("宁波", 29.8683, 121.5440),
    ("温州", 27.9938, 120.6994),
    ("香港", 22.3193, 114.1694),
    ("澳门", 22.1987, 113.5439),
    ("台北", 25.0330, 121.5654),
    ("东京", 35.6762, 139.6503),
    ("大阪", 34.6937, 135.5023),
    ("京都", 35.0116, 135.7681),
    ("札幌", 43.0618, 141.3545),
    ("冲绳", 26.2124, 127.6809),
    ("首尔", 37.5665, 126.9780),
    ("济州", 33.4996, 126.5312),
    ("新加坡", 1.3521, 103.8198),
    ("曼谷", 13.7563, 100.5018),
    ("清迈", 18.7883, 98.9853),
    ("吉隆坡", 3.1390, 101.6869),
    ("巴厘岛", -8.4095, 115.1889),
    ("悉尼", -33.8688, 151.2093),
    ("墨尔本", -37.8136, 144.9631),
    ("伦敦", 51.5072, -0.1276),
    ("巴黎", 48.8566, 2.3522),
    ("旧金山", 37.7749, -122.4194),
    ("洛杉矶", 34.0522, -118.2437),
    ("纽约", 40.7128, -74.0060),
    ("西雅图", 47.6062, -122.3321),
    ("迪拜", 25.2048, 55.2708),
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def resolve_city(lat: float, lon: float) -> str:
    best_name = f"{lat:.2f}°, {lon:.2f}°"
    best_dist = 999999.0
    for name, clat, clon in CITY_GAZETTEER:
        d = haversine_km(lat, lon, clat, clon)
        if d < best_dist:
            best_dist = d
            best_name = name
    return best_name if best_dist <= 85.0 else f"{lat:.2f}°N {lon:.2f}°E"


def cluster_geo_stops(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    geo_events = [
        e for e in events
        if isinstance(e.get("location"), dict)
        and e["location"].get("lat") is not None
        and e["location"].get("lon") is not None
    ]
    if not geo_events:
        return []

    stops: List[Dict[str, Any]] = []
    for e in geo_events:
        lat = float(e["location"]["lat"])
        lon = float(e["location"]["lon"])
        name = e["location"].get("name") or resolve_city(lat, lon)
        date = e.get("date") or e["timestamp"][:10]

        if not stops:
            stops.append({
                "name": name,
                "lat": lat,
                "lon": lon,
                "start_date": date,
                "end_date": date,
                "event_count": 1,
                "sample_refs": [e.get("raw_ref")] if e.get("raw_ref") else [],
            })
            continue

        last = stops[-1]
        dist = haversine_km(last["lat"], last["lon"], lat, lon)
        if dist <= 55.0 or last["name"] == name:
            n = last["event_count"]
            last["lat"] = round((last["lat"] * n + lat) / (n + 1), 5)
            last["lon"] = round((last["lon"] * n + lon) / (n + 1), 5)
            last["end_date"] = date
            last["event_count"] = n + 1
            if e.get("raw_ref") and len(last["sample_refs"]) < 6:
                last["sample_refs"].append(e["raw_ref"])
        else:
            stops.append({
                "name": name,
                "lat": lat,
                "lon": lon,
                "start_date": date,
                "end_date": date,
                "event_count": 1,
                "sample_refs": [e.get("raw_ref")] if e.get("raw_ref") else [],
            })

    # Filter out 1-event GPS glitches unless it's the only stop
    if len(stops) > 1:
        cleaned = [s for s in stops if s["event_count"] >= 2 or s["start_date"] != s["end_date"]]
        stops = cleaned or stops

    # Estimate total travel km between consecutive distinct stops
    for i, s in enumerate(stops):
        if i == 0:
            s["leg_km"] = 0
        else:
            s["leg_km"] = round(haversine_km(stops[i - 1]["lat"], stops[i - 1]["lon"], s["lat"], s["lon"]))
    return stops


def build_daily_heatmap(year: int, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    per_day: Dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for e in events:
        d = e.get("date")
        if not d or not d.startswith(f"{year}-"):
            continue
        src = e.get("source", "other")
        weight = 1
        if src == "github" and isinstance(e.get("metrics"), dict) and "contributions" in e["metrics"]:
            weight = min(10, int(e["metrics"]["contributions"]))
        elif src == "browser" and isinstance(e.get("metrics"), dict) and "visits" in e["metrics"]:
            weight = min(5, max(1, int(e["metrics"]["visits"]) // 25))
        per_day[d][src] += weight

    scores = [sum(c.values()) for c in per_day.values()]
    scores_sorted = sorted(scores)
    q1 = scores_sorted[int(len(scores_sorted) * 0.25)] if scores_sorted else 1
    q2 = scores_sorted[int(len(scores_sorted) * 0.55)] if scores_sorted else 3
    q3 = scores_sorted[int(len(scores_sorted) * 0.82)] if scores_sorted else 6

    days: List[Dict[str, Any]] = []
    cur = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    while cur <= end:
        ds = cur.isoformat()
        counts = dict(per_day.get(ds, {}))
        total = sum(counts.values())
        if total == 0:
            lvl = 0
        elif total <= q1:
            lvl = 1
        elif total <= q2:
            lvl = 2
        elif total <= q3:
            lvl = 3
        else:
            lvl = 4
        days.append({"date": ds, "level": lvl, "score": total, "counts": counts})
        cur += dt.timedelta(days=1)
    return days


def extract_voice_samples(events: List[Dict[str, Any]], limit: int = 30) -> str:
    preferred_sources = ("wechat", "notes", "manual", "douban", "ai_agents")
    picks: List[str] = []
    for src in preferred_sources:
        for e in events:
            if e.get("source") != src or e.get("privacy") == "sensitive":
                continue
            txt = (e.get("summary") or "").strip()
            if 12 <= len(txt) <= 180 and "[已过滤" not in txt and "经由" not in txt:
                picks.append(f"- [{src} · {e.get('date')}] {txt}")
                if len(picks) >= limit:
                    break
        if len(picks) >= limit:
            break
    header = "# 用户语感自动采样（Voice Samples）\n\n> 用于新用户在无现成 `voice-baseline.md` 时校准个人说话节奏与用词，禁止照搬隐私细节。\n\n"
    return header + ("\n".join(picks) if picks else "（本轮未采到可用短文本样本）") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Fuse collected raw JSONLs into spatio-temporal datasets.")
    ap.add_argument("--year", type=int, default=dt.datetime.now().year)
    ap.add_argument("--run-dir", type=Path, required=True, help="Run directory containing raw/")
    args = ap.parse_args()

    raw_dir = args.run_dir / "raw"
    fused_dir = args.run_dir / "fused"
    fused_dir.mkdir(parents=True, exist_ok=True)

    events: List[Dict[str, Any]] = []
    summaries: Dict[str, Any] = {}
    for jf in sorted(raw_dir.glob("*.jsonl")):
        with jf.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                    if str(ev.get("date", "")).startswith(f"{args.year}-"):
                        events.append(ev)
                except Exception:
                    continue
    for sf in sorted(raw_dir.glob("*.summary.json")):
        try:
            summaries[sf.name.replace(".summary.json", "")] = json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            pass

    events.sort(key=lambda e: e.get("timestamp", ""))

    # Write unified events.jsonl
    with (fused_dir / "events.jsonl").open("w", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")

    # Compute aggregates
    by_source = collections.Counter(e.get("source", "unknown") for e in events)
    by_month = collections.Counter(e.get("date", "")[:7] for e in events if e.get("date"))
    by_hour = collections.Counter(int(e.get("hour", 12)) for e in events if e.get("hour") is not None)

    stops = cluster_geo_stops(events)
    heatmap = build_daily_heatmap(args.year, events)
    voice_md = extract_voice_samples(events)

    unique_cities = []
    for s in stops:
        if s["name"] not in unique_cities:
            unique_cities.append(s["name"])

    stats = {
        "year": args.year,
        "total_events": len(events),
        "by_source": dict(by_source),
        "by_month": dict(sorted(by_month.items())),
        "late_night_events_00_05": sum(by_hour[h] for h in (0, 1, 2, 3, 4)),
        "unique_cities": unique_cities,
        "geo_stops_count": len(stops),
        "estimated_travel_km": sum(s.get("leg_km", 0) for s in stops),
        "source_summaries": summaries,
    }

    (fused_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    (fused_dir / "geo_stops.json").write_text(json.dumps(stops, ensure_ascii=False, indent=2), encoding="utf-8")
    (fused_dir / "daily_heatmap.json").write_text(json.dumps(heatmap, ensure_ascii=False, indent=2), encoding="utf-8")
    (fused_dir / "voice_samples.md").write_text(voice_md, encoding="utf-8")

    print(json.dumps({
        "fused_dir": str(fused_dir),
        "total_events": len(events),
        "sources": dict(by_source),
        "unique_cities": unique_cities,
        "estimated_travel_km": stats["estimated_travel_km"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
