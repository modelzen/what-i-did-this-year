#!/usr/bin/env python3
"""
collect_local.py — Modular zero-dependency data collectors for `what-i-did-this-year` (今年干了啥).
Outputs unified JSONL event files into `--out-dir` (`runs/<YEAR>/raw/<source>.jsonl`)
plus summary sidecars (`<source>.summary.json`).

Supported sources:
  photos, notes, browser, ai_agents, github, apple_health, youtube_takeout

Also supports targeted export of curated Apple Photos IDs:
  python3 collect_local.py --year 2026 --export-photo-ids "id1,id2" --media-out runs/2026/media_raw
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

APPLE_EPOCH = dt.datetime(2001, 1, 1, tzinfo=dt.timezone.utc)
CHROME_EPOCH = dt.datetime(1601, 1, 1, tzinfo=dt.timezone.utc)
LOCAL_TZ = dt.datetime.now().astimezone().tzinfo

SECRET_PATTERNS = re.compile(
    r"(sk-[A-Za-z0-9_-]{12,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{20,}|"
    r"Bearer\s+[A-Za-z0-9._-]{16,}|-----BEGIN [A-Z ]+PRIVATE KEY-----|"
    r"(?:password|passwd|secret|api_key|apikey)\s*[:=]\s*\S+)",
    re.IGNORECASE,
)
SENSITIVE_FOLDER_RE = re.compile(r"(密码|账号|证件|银行|密钥|secret|password|key|bank|tax)", re.IGNORECASE)


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    return count


def write_summary(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def iso_local(d: dt.datetime) -> str:
    if d.tzinfo is None:
        d = d.replace(tzinfo=LOCAL_TZ)
    return d.astimezone(LOCAL_TZ).isoformat(timespec="seconds")


def looks_sensitive(text: str) -> bool:
    return bool(SECRET_PATTERNS.search(text or ""))


def clean_snippet(text: str, limit: int = 220) -> str:
    s = re.sub(r"\s+", " ", (text or "")).strip()
    if looks_sensitive(s):
        return "[已过滤疑似敏感片段]"
    return s[:limit]


# ---------------------------------------------------------------------------
# 1. Apple Photos & Videos
# ---------------------------------------------------------------------------
def collect_photos_sqlite(year: int) -> Optional[Tuple[List[Dict[str, Any]], Dict[str, Any]]]:
    db_path = Path("~/Pictures/Photos Library.photoslibrary/database/Photos.sqlite").expanduser()
    if not db_path.exists():
        return None
    try:
        with open(db_path, "rb") as f:
            f.read(16)
    except PermissionError:
        return None

    start_ts = (dt.datetime(year, 1, 1, tzinfo=LOCAL_TZ) - APPLE_EPOCH).total_seconds()
    end_ts = (dt.datetime(year + 1, 1, 1, tzinfo=LOCAL_TZ) - APPLE_EPOCH).total_seconds()

    with tempfile.TemporaryDirectory() as td:
        tmp_db = Path(td) / "Photos.sqlite"
        shutil.copy2(db_path, tmp_db)
        for suffix in ("-wal", "-shm"):
            side = Path(str(db_path) + suffix)
            if side.exists():
                try:
                    shutil.copy2(side, Path(str(tmp_db) + suffix))
                except Exception:
                    pass
        conn = sqlite3.connect(f"file:{urllib.parse.quote(str(tmp_db))}?mode=ro", uri=True)
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT ZUUID, ZFILENAME, ZKIND, ZDATECREATED, ZFAVORITE,
                   ZLATITUDE, ZLONGITUDE, ZWIDTH, ZHEIGHT, ZDURATION
            FROM ZASSET
            WHERE ZTRASHEDSTATE = 0
              AND ZHIDDEN = 0
              AND ZDATECREATED >= ? AND ZDATECREATED < ?
            ORDER BY ZDATECREATED ASC
            """,
            (start_ts, end_ts),
        ).fetchall()
        conn.close()

    events: List[Dict[str, Any]] = []
    photo_cnt = video_cnt = fav_cnt = gps_cnt = 0
    for uuid, fname, kind, created, fav, lat, lon, w, h, dur in rows:
        d = (APPLE_EPOCH + dt.timedelta(seconds=created)).astimezone(LOCAL_TZ)
        is_video = kind == 1
        if is_video:
            video_cnt += 1
        else:
            photo_cnt += 1
        if fav:
            fav_cnt += 1
        loc = None
        if lat is not None and lon is not None and -90 <= lat <= 90 and -180 <= lon <= 180 and not (lat == -180 or lon == -180):
            if abs(lat) > 0.001 or abs(lon) > 0.001:
                loc = {"lat": round(float(lat), 5), "lon": round(float(lon), 5), "name": None}
                gps_cnt += 1
        events.append({
            "id": f"photos:{uuid}",
            "source": "photos",
            "category": "media",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": fname or uuid,
            "summary": f"{'视频' if is_video else '照片'}{' · 收藏' if fav else ''}",
            "location": loc,
            "metrics": {
                "media_type": "video" if is_video else "photo",
                "favorite": bool(fav),
                "width": int(w or 0),
                "height": int(h or 0),
                "duration_sec": round(float(dur or 0), 1) if is_video else 0,
            },
            "tags": ["favorite"] if fav else [],
            "raw_ref": uuid,
            "privacy": "normal",
        })

    summary = {
        "source": "photos",
        "mode": "direct_sqlite",
        "year": year,
        "total": len(events),
        "photos": photo_cnt,
        "videos": video_cnt,
        "favorites": fav_cnt,
        "with_gps": gps_cnt,
    }
    return events, summary


def collect_photos_applescript(year: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    if not shutil.which("osascript"):
        return [], {
            "source": "photos",
            "mode": "unavailable_non_macos",
            "year": year,
            "total": 0,
            "note": "当前非 macOS 环境（无 osascript），请直接把 15–28 张精选照片放入 runs/<YEAR>/raw/manual_media/",
        }
    # JXA script using Photos bulk property arrays for speed across large libraries
    jxa = f"""
    const Photos = Application('Photos');
    const items = Photos.mediaItems;
    const dates = items.date();
    const ids = items.id();
    const names = items.filename();
    const favs = items.favorite();
    const locs = items.location();
    const widths = items.width();
    const heights = items.height();
    const out = [];
    const yStart = new Date({year}, 0, 1).getTime();
    const yEnd = new Date({year + 1}, 0, 1).getTime();
    for (let i = 0; i < dates.length; i++) {{
      const d = dates[i];
      if (!d) continue;
      const t = d.getTime();
      if (t < yStart || t >= yEnd) continue;
      const loc = locs[i];
      let lat = null, lon = null;
      if (Array.isArray(loc) && loc.length >= 2 && typeof loc[0] === 'number' && typeof loc[1] === 'number') {{
        if (loc[0] > -90 && loc[0] < 90 && loc[1] > -180 && loc[1] < 180 && (Math.abs(loc[0]) > 0.001 || Math.abs(loc[1]) > 0.001)) {{
          lat = Math.round(loc[0] * 100000) / 100000;
          lon = Math.round(loc[1] * 100000) / 100000;
        }}
      }}
      out.push({{
        id: ids[i],
        filename: names[i] || '',
        ts: t,
        favorite: !!favs[i],
        lat: lat,
        lon: lon,
        width: widths[i] || 0,
        height: heights[i] || 0
      }});
    }}
    JSON.stringify({{ total_library: dates.length, matched: out }});
    """
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", jxa], capture_output=True, text=True, timeout=240)
    if r.returncode != 0:
        raise RuntimeError(f"Photos JXA failed: {r.stderr.strip()}")
    payload = json.loads(r.stdout)
    matched = payload.get("matched", [])
    video_exts = {".mov", ".mp4", ".m4v", ".avi", ".mkv"}

    events: List[Dict[str, Any]] = []
    photo_cnt = video_cnt = fav_cnt = gps_cnt = 0
    for item in matched:
        d = dt.datetime.fromtimestamp(item["ts"] / 1000.0, tz=LOCAL_TZ)
        ext = Path(item["filename"]).suffix.lower()
        is_video = ext in video_exts
        if is_video:
            video_cnt += 1
        else:
            photo_cnt += 1
        if item["favorite"]:
            fav_cnt += 1
        loc = None
        if item["lat"] is not None and item["lon"] is not None:
            loc = {"lat": item["lat"], "lon": item["lon"], "name": None}
            gps_cnt += 1
        events.append({
            "id": f"photos:{item['id']}",
            "source": "photos",
            "category": "media",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": item["filename"] or item["id"],
            "summary": f"{'视频' if is_video else '照片'}{' · 收藏' if item['favorite'] else ''}",
            "location": loc,
            "metrics": {
                "media_type": "video" if is_video else "photo",
                "favorite": bool(item["favorite"]),
                "width": int(item.get("width") or 0),
                "height": int(item.get("height") or 0),
            },
            "tags": ["favorite"] if item["favorite"] else [],
            "raw_ref": item["id"],
            "privacy": "normal",
        })

    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "photos",
        "mode": "applescript_jxa",
        "year": year,
        "total_library": payload.get("total_library", 0),
        "total": len(events),
        "photos": photo_cnt,
        "videos": video_cnt,
        "favorites": fav_cnt,
        "with_gps": gps_cnt,
    }
    return events, summary


def export_photos_by_ids(photo_ids: List[str], media_out: Path) -> Dict[str, Any]:
    media_out.mkdir(parents=True, exist_ok=True)
    if not shutil.which("osascript"):
        return {
            "exported": [],
            "failed": ["非 macOS 环境无 osascript，请直接将精选照片放入 media_raw/ 或 manual_media/"],
            "media_out": str(media_out),
        }
    exported: List[str] = []
    failed: List[str] = []
    for pid in photo_ids:
        pid = pid.strip()
        if not pid:
            continue
        if pid.startswith("photos:"):
            pid = pid.split(":", 1)[1]
        safe_id = pid.replace('"', '\\"')
        out_str = str(media_out.resolve()).replace('"', '\\"')
        script = f'''
        with timeout of 120 seconds
            tell application "Photos"
                set targetItem to media item id "{safe_id}"
                export {{targetItem}} to POSIX file "{out_str}" with using originals
                return filename of targetItem
            end tell
        end timeout
        '''
        r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=130)
        if r.returncode == 0:
            exported.append(r.stdout.strip() or pid)
        else:
            # Fallback without originals (e.g. edited JPEG)
            script_fb = f'''
            with timeout of 120 seconds
                tell application "Photos"
                    set targetItem to media item id "{safe_id}"
                    export {{targetItem}} to POSIX file "{out_str}"
                    return filename of targetItem
                end tell
            end timeout
            '''
            r2 = subprocess.run(["osascript", "-e", script_fb], capture_output=True, text=True, timeout=130)
            if r2.returncode == 0:
                exported.append(r2.stdout.strip() or pid)
            else:
                failed.append(f"{pid}: {r2.stderr.strip()[:120]}")
    return {"exported": exported, "failed": failed, "media_out": str(media_out)}


# ---------------------------------------------------------------------------
# 2. Apple Notes
# ---------------------------------------------------------------------------
def collect_notes(year: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    if not shutil.which("osascript"):
        return [], {
            "source": "notes",
            "year": year,
            "total": 0,
            "skipped_sensitive": 0,
            "note": "当前非 macOS 环境（无 Apple Notes），可改由用户手动粘贴精选备忘录到 manual_notes.md",
        }
    jxa = f"""
    const Notes = Application('Notes');
    const yStart = new Date({year}, 0, 1).getTime();
    const yEnd = new Date({year + 1}, 0, 1).getTime();
    const out = [];
    const folders = Notes.folders();
    for (let f = 0; f < folders.length; f++) {{
      const folder = folders[f];
      const fname = folder.name();
      if (fname === '最近删除' || fname === 'Recently Deleted') continue;
      const notes = folder.notes();
      for (let i = 0; i < notes.length; i++) {{
        const n = notes[i];
        try {{
          if (n.passwordProtected && n.passwordProtected()) continue;
          const mdate = n.modificationDate();
          const cdate = n.creationDate();
          const mt = mdate ? mdate.getTime() : 0;
          const ct = cdate ? cdate.getTime() : 0;
          const refT = (ct >= yStart && ct < yEnd) ? ct : mt;
          if (refT < yStart || refT >= yEnd) continue;
          const plain = (n.plaintext() || '').slice(0, 400);
          out.push({{
            id: n.id(),
            folder: fname,
            title: n.name() || '无标题备忘录',
            ts: refT,
            plain: plain
          }});
        }} catch (e) {{}}
      }}
    }}
    JSON.stringify(out);
    """
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", jxa], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"Notes JXA failed: {r.stderr.strip()}")
    items = json.loads(r.stdout)

    events: List[Dict[str, Any]] = []
    skipped_sensitive = 0
    for it in items:
        if SENSITIVE_FOLDER_RE.search(it.get("folder", "")) or SENSITIVE_FOLDER_RE.search(it.get("title", "")):
            skipped_sensitive += 1
            continue
        d = dt.datetime.fromtimestamp(it["ts"] / 1000.0, tz=LOCAL_TZ)
        snippet = clean_snippet(it.get("plain", ""), 240)
        events.append({
            "id": f"notes:{it['id']}",
            "source": "notes",
            "category": "thought",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": clean_snippet(it.get("title", ""), 80),
            "summary": snippet,
            "location": None,
            "metrics": {"folder": it.get("folder", ""), "chars": len(it.get("plain", ""))},
            "tags": [it.get("folder", "notes")],
            "raw_ref": it["id"],
            "privacy": "normal",
        })

    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "notes",
        "year": year,
        "total": len(events),
        "skipped_sensitive": skipped_sensitive,
    }
    return events, summary


# ---------------------------------------------------------------------------
# 3. Browser History (Chrome / Arc / Edge / Brave / Safari)
# ---------------------------------------------------------------------------
def collect_browser(year: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    local_app = Path(os.environ.get("LOCALAPPDATA", "")) if os.environ.get("LOCALAPPDATA") else None
    chromium_paths: Dict[str, Path] = {
        "Chrome": Path("~/Library/Application Support/Google/Chrome/Default/History").expanduser(),
        "Chrome_Linux": Path("~/.config/google-chrome/Default/History").expanduser(),
        "Arc": Path("~/Library/Application Support/Arc/User Data/Default/History").expanduser(),
        "Edge": Path("~/Library/Application Support/Microsoft Edge/Default/History").expanduser(),
        "Brave": Path("~/Library/Application Support/BraveSoftware/Brave-Browser/Default/History").expanduser(),
    }
    if local_app:
        chromium_paths["Chrome_Win"] = local_app / "Google/Chrome/User Data/Default/History"
        chromium_paths["Edge_Win"] = local_app / "Microsoft/Edge/User Data/Default/History"
        chromium_paths["Brave_Win"] = local_app / "BraveSoftware/Brave-Browser/User Data/Default/History"
    safari_path = Path("~/Library/Safari/History.db").expanduser()

    y_start = dt.datetime(year, 1, 1, tzinfo=LOCAL_TZ)
    y_end = dt.datetime(year + 1, 1, 1, tzinfo=LOCAL_TZ)

    domain_counter: collections.Counter[str] = collections.Counter()
    hour_counter: collections.Counter[int] = collections.Counter()
    day_counter: collections.Counter[str] = collections.Counter()
    extracted_events: List[Dict[str, Any]] = []
    seen_special: set[str] = set()
    browsers_used: List[str] = []
    total_visits = 0

    def handle_visit(browser_name: str, url: str, title: str, d: dt.datetime) -> None:
        nonlocal total_visits
        total_visits += 1
        parsed = urllib.parse.urlparse(url)
        host = (parsed.hostname or "").lower()
        if host.startswith("www."):
            host = host[4:]
        if host:
            domain_counter[host] += 1
        hour_counter[d.hour] += 1
        day_counter[d.strftime("%Y-%m-%d")] += 1

        # Harvest meaningful content events (Bilibili / YouTube / Douban)
        clean_title = clean_snippet(title, 100)
        if not clean_title:
            return
        special_src = None
        if "bilibili.com" in host and "/video/" in parsed.path:
            special_src = ("bilibili", "watch")
        elif "youtube.com" in host and parsed.path == "/watch":
            special_src = ("youtube", "watch")
        elif "douban.com" in host and "/subject/" in parsed.path:
            special_src = ("douban", "reading")

        if special_src:
            dedup_key = f"{special_src[0]}:{parsed.path}:{parsed.query[:24]}"
            if dedup_key not in seen_special:
                seen_special.add(dedup_key)
                extracted_events.append({
                    "id": f"browser:{len(extracted_events)+1}",
                    "source": "browser",
                    "category": special_src[1],
                    "timestamp": iso_local(d),
                    "date": d.strftime("%Y-%m-%d"),
                    "hour": d.hour,
                    "title": clean_title,
                    "summary": f"经由 {browser_name} 浏览记录提取（{special_src[0]}）",
                    "location": None,
                    "metrics": {"host": host, "site": special_src[0], "via": "browser_history"},
                    "tags": ["browser_media", special_src[0]],
                    "raw_ref": url[:160],
                    "privacy": "normal",
                })

    with tempfile.TemporaryDirectory() as td:
        # Chromium browsers
        start_us = int((y_start.astimezone(dt.timezone.utc) - CHROME_EPOCH).total_seconds() * 1_000_000)
        end_us = int((y_end.astimezone(dt.timezone.utc) - CHROME_EPOCH).total_seconds() * 1_000_000)
        for bname, dbp in chromium_paths.items():
            if not dbp.exists():
                continue
            try:
                tmp = Path(td) / f"{bname}.sqlite"
                shutil.copy2(dbp, tmp)
                conn = sqlite3.connect(str(tmp))
                rows = conn.execute(
                    """
                    SELECT urls.url, urls.title, visits.visit_time
                    FROM visits JOIN urls ON visits.url = urls.id
                    WHERE visits.visit_time >= ? AND visits.visit_time < ?
                    """,
                    (start_us, end_us),
                ).fetchall()
                conn.close()
                browsers_used.append(bname)
                for url, title, vtime in rows:
                    d = (CHROME_EPOCH + dt.timedelta(microseconds=vtime)).astimezone(LOCAL_TZ)
                    handle_visit(bname, url or "", title or "", d)
            except Exception:
                continue

        # Safari (optional, if readable)
        if safari_path.exists():
            try:
                tmp = Path(td) / "Safari.sqlite"
                shutil.copy2(safari_path, tmp)
                start_s = (y_start - APPLE_EPOCH).total_seconds()
                end_s = (y_end - APPLE_EPOCH).total_seconds()
                conn = sqlite3.connect(str(tmp))
                rows = conn.execute(
                    """
                    SELECT hi.url, hv.title, hv.visit_time
                    FROM history_visits hv JOIN history_items hi ON hv.history_item = hi.id
                    WHERE hv.visit_time >= ? AND hv.visit_time < ?
                    """,
                    (start_s, end_s),
                ).fetchall()
                conn.close()
                browsers_used.append("Safari")
                for url, title, vtime in rows:
                    d = (APPLE_EPOCH + dt.timedelta(seconds=vtime)).astimezone(LOCAL_TZ)
                    handle_visit("Safari", url or "", title or "", d)
            except Exception:
                pass

    # Also emit daily browser activity rollup events so heatmap gets signal without blowing up JSONL
    events = list(extracted_events)
    for day_str, cnt in sorted(day_counter.items()):
        events.append({
            "id": f"browser_day:{day_str}",
            "source": "browser",
            "category": "life",
            "timestamp": f"{day_str}T12:00:00+08:00",
            "date": day_str,
            "hour": 12,
            "title": f"浏览器活跃 {cnt} 次访问",
            "summary": f"{day_str} 共访问 {cnt} 次网页",
            "location": None,
            "metrics": {"visits": cnt},
            "tags": ["daily_rollup"],
            "raw_ref": day_str,
            "privacy": "normal",
        })

    events.sort(key=lambda x: x["timestamp"])
    late_night = sum(hour_counter[h] for h in (0, 1, 2, 3, 4))
    summary = {
        "source": "browser",
        "year": year,
        "browsers_used": browsers_used,
        "total_visits": total_visits,
        "active_days": len(day_counter),
        "late_night_visits_00_05": late_night,
        "top_domains": domain_counter.most_common(20),
        "extracted_media_events": len(extracted_events),
    }
    return events, summary


# ---------------------------------------------------------------------------
# 4. AI Agent Local Logs (Claude Code, Codex, Antigravity, Cursor, WorkBuddy)
# ---------------------------------------------------------------------------
def parse_ts_any(val: Any) -> Optional[dt.datetime]:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        sec = val / 1000.0 if val > 1e12 else float(val)
        try:
            return dt.datetime.fromtimestamp(sec, tz=LOCAL_TZ)
        except Exception:
            return None
    if isinstance(val, str):
        s = val.strip().replace("Z", "+00:00")
        try:
            d = dt.datetime.fromisoformat(s)
            return d.astimezone(LOCAL_TZ) if d.tzinfo else d.replace(tzinfo=LOCAL_TZ)
        except Exception:
            return None
    return None


def extract_text_from_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                t = item.get("text") or item.get("input_text") or item.get("content")
                if isinstance(t, str):
                    parts.append(t)
        return " ".join(parts)
    if isinstance(content, dict):
        return str(content.get("text") or "")
    return ""


def collect_ai_agents(year: int, extra_dirs: List[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    agent_counts: collections.Counter[str] = collections.Counter()
    hour_counter: collections.Counter[int] = collections.Counter()
    late_night_events: List[Tuple[str, str, str]] = []

    def add_prompt(agent: str, d: dt.datetime, text: str, project: str, ref: str) -> None:
        if d.year != year:
            return
        txt = clean_snippet(text, 200)
        if len(txt) < 4 or txt.startswith("<") or "[已过滤" in txt:
            return
        agent_counts[agent] += 1
        hour_counter[d.hour] += 1
        if 0 <= d.hour < 5:
            late_night_events.append((iso_local(d), agent, txt[:80]))
        events.append({
            "id": f"ai:{agent}:{len(events)+1}",
            "source": "ai_agents",
            "category": "ai",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": f"{agent} · {project}" if project else agent,
            "summary": txt,
            "location": None,
            "metrics": {"agent": agent, "chars": len(text), "late_night": 0 <= d.hour < 5},
            "tags": [agent] + (["late_night"] if 0 <= d.hour < 5 else []),
            "raw_ref": ref,
            "privacy": "normal",
        })

    # 1) Claude Code JSONLs
    claude_root = Path("~/.claude/projects").expanduser()
    if claude_root.exists():
        for jf in claude_root.rglob("*.jsonl"):
            proj = jf.parent.name[:40]
            try:
                with jf.open("r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if '"user"' not in line:
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        if obj.get("type") != "user" and obj.get("role") != "user":
                            continue
                        d = parse_ts_any(obj.get("timestamp") or obj.get("created_at"))
                        if not d:
                            continue
                        msg = obj.get("message") or obj
                        txt = extract_text_from_content(msg.get("content"))
                        add_prompt("Claude Code", d, txt, proj, jf.name)
            except Exception:
                continue

    # 2) Codex JSONLs
    codex_root = Path("~/.codex/sessions").expanduser()
    if codex_root.exists():
        for jf in codex_root.rglob("*.jsonl"):
            try:
                with jf.open("r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if "user" not in line:
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else obj
                        role = payload.get("role") or obj.get("role")
                        if role != "user":
                            continue
                        d = parse_ts_any(obj.get("timestamp") or payload.get("timestamp"))
                        if not d:
                            d = dt.datetime.fromtimestamp(jf.stat().st_mtime, tz=LOCAL_TZ)
                        txt = extract_text_from_content(payload.get("content") or payload.get("message"))
                        add_prompt("Codex", d, txt, "", jf.name)
            except Exception:
                continue

    # 3) Antigravity brain conversations
    agy_root = Path("~/.gemini/antigravity/brain").expanduser()
    if agy_root.exists():
        for conv_dir in agy_root.iterdir():
            if not conv_dir.is_dir():
                continue
            tr = conv_dir / ".system_generated/logs/transcript.jsonl"
            if tr.exists():
                try:
                    with tr.open("r", encoding="utf-8", errors="ignore") as f:
                        for line in f:
                            if '"user"' not in line and '"USER_INPUT"' not in line and "USER_REQUEST" not in line:
                                continue
                            try:
                                obj = json.loads(line)
                            except Exception:
                                continue
                            role = str(obj.get("role") or obj.get("type") or "").lower()
                            if "user" not in role:
                                continue
                            d = parse_ts_any(obj.get("timestamp") or obj.get("created_at"))
                            if not d:
                                d = dt.datetime.fromtimestamp(tr.stat().st_mtime, tz=LOCAL_TZ)
                            txt = extract_text_from_content(obj.get("content") or obj.get("text") or obj.get("message"))
                            m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", txt, re.S)
                            if m:
                                txt = m.group(1)
                            add_prompt("Antigravity", d, txt, conv_dir.name[:8], conv_dir.name)
                except Exception:
                    continue
            else:
                # Fallback: directory timestamp as session marker
                d = dt.datetime.fromtimestamp(conv_dir.stat().st_mtime, tz=LOCAL_TZ)
                if d.year == year:
                    agent_counts["Antigravity"] += 1
                    hour_counter[d.hour] += 1
                    events.append({
                        "id": f"ai:agy_dir:{conv_dir.name[:8]}",
                        "source": "ai_agents",
                        "category": "ai",
                        "timestamp": iso_local(d),
                        "date": d.strftime("%Y-%m-%d"),
                        "hour": d.hour,
                        "title": "Antigravity 会话",
                        "summary": f"会话存档 {conv_dir.name[:8]}",
                        "location": None,
                        "metrics": {"agent": "Antigravity", "late_night": 0 <= d.hour < 5},
                        "tags": ["Antigravity"],
                        "raw_ref": conv_dir.name,
                        "privacy": "normal",
                    })

    # 4) WorkBuddy / Extra custom JSONL directories
    default_extra = [
        ("WorkBuddy", Path("~/.workbuddy").expanduser()),
        ("WorkBuddy", Path("~/Library/Application Support/WorkBuddy").expanduser()),
    ]
    for dstr in extra_dirs:
        p = Path(dstr).expanduser()
        default_extra.append((p.name, p))
    for label, root in default_extra:
        if not root.exists():
            continue
        for jf in root.rglob("*.jsonl"):
            try:
                with jf.open("r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if "user" not in line:
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        if str(obj.get("role") or obj.get("type") or "").lower() != "user":
                            continue
                        d = parse_ts_any(obj.get("timestamp") or obj.get("created_at"))
                        if not d:
                            d = dt.datetime.fromtimestamp(jf.stat().st_mtime, tz=LOCAL_TZ)
                        txt = extract_text_from_content(obj.get("content") or obj.get("text"))
                        add_prompt(label, d, txt, "", jf.name)
            except Exception:
                continue

    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "ai_agents",
        "year": year,
        "total_prompts": len(events),
        "by_agent": dict(agent_counts),
        "late_night_count_00_05": len(late_night_events),
        "peak_hour": hour_counter.most_common(1)[0][0] if hour_counter else None,
        "hourly_distribution": dict(sorted(hour_counter.items())),
    }
    return events, summary


# ---------------------------------------------------------------------------
# 5. GitHub (via `gh api graphql`)
# ---------------------------------------------------------------------------
def collect_github(year: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    query = """
    query($from: DateTime!, $to: DateTime!) {
      viewer {
        login
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalPullRequestReviewContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
          commitContributionsByRepository(maxRepositories: 12) {
            repository { nameWithOwner isPrivate primaryLanguage { name } }
            contributions { totalCount }
          }
          pullRequestContributions(first: 40) {
            nodes {
              occurredAt
              pullRequest { title repository { nameWithOwner isPrivate } merged }
            }
          }
        }
      }
    }
    """
    cmd = [
        "gh", "api", "graphql",
        "-f", f"query={query}",
        "-f", f"from={year}-01-01T00:00:00Z",
        "-f", f"to={year}-12-31T23:59:59Z",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        raise RuntimeError(f"gh api graphql failed: {r.stderr.strip()}")
    data = json.loads(r.stdout)
    viewer = data["data"]["viewer"]
    cc = viewer["contributionsCollection"]

    events: List[Dict[str, Any]] = []
    active_days = 0
    best_day = ("", 0)
    for w in cc["contributionCalendar"]["weeks"]:
        for day in w["contributionDays"]:
            cnt = int(day["contributionCount"])
            if cnt > 0:
                active_days += 1
                if cnt > best_day[1]:
                    best_day = (day["date"], cnt)
                events.append({
                    "id": f"github_day:{day['date']}",
                    "source": "github",
                    "category": "code",
                    "timestamp": f"{day['date']}T20:00:00+08:00",
                    "date": day["date"],
                    "hour": 20,
                    "title": f"GitHub {cnt} 次贡献",
                    "summary": f"{day['date']} 在 GitHub 提交/贡献 {cnt} 次",
                    "location": None,
                    "metrics": {"contributions": cnt},
                    "tags": ["github_day"],
                    "raw_ref": day["date"],
                    "privacy": "normal",
                })

    for idx, node in enumerate(cc.get("pullRequestContributions", {}).get("nodes", [])):
        pr = node.get("pullRequest") or {}
        d = parse_ts_any(node.get("occurredAt"))
        if not d:
            continue
        repo = (pr.get("repository") or {}).get("nameWithOwner", "")
        is_priv = bool((pr.get("repository") or {}).get("isPrivate"))
        events.append({
            "id": f"github_pr:{idx+1}",
            "source": "github",
            "category": "code",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": clean_snippet(pr.get("title", "PR"), 100),
            "summary": f"{'私有仓库' if is_priv else repo} · {'已合并 PR' if pr.get('merged') else 'PR'}",
            "location": None,
            "metrics": {"merged": bool(pr.get("merged")), "is_private": is_priv},
            "tags": ["pr", "private_repo" if is_priv else "public_repo"],
            "raw_ref": repo,
            "privacy": "sensitive" if is_priv else "normal",
        })

    repos = [
        {
            "repo": ("私有仓库" if item["repository"]["isPrivate"] else item["repository"]["nameWithOwner"]),
            "is_private": bool(item["repository"]["isPrivate"]),
            "language": (item["repository"].get("primaryLanguage") or {}).get("name"),
            "commits": item["contributions"]["totalCount"],
        }
        for item in cc.get("commitContributionsByRepository", [])
    ]
    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "github",
        "year": year,
        "login": viewer["login"],
        "total_contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "active_days": active_days,
        "peak_day": {"date": best_day[0], "contributions": best_day[1]},
        "top_repos": repos,
    }
    return events, summary


# ---------------------------------------------------------------------------
# 6. iPhone Apple Health (Streaming iterparse over export.zip)
# ---------------------------------------------------------------------------
def find_health_zip(explicit: Optional[str]) -> Path:
    if explicit:
        p = Path(explicit).expanduser()
        if p.exists():
            return p
        raise FileNotFoundError(f"Health export not found: {p}")
    dl = Path("~/Downloads").expanduser()
    matches = sorted(
        [Path(p) for pat in ("export*.zip", "导出*.zip") for p in glob.glob(str(dl / pat))],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError("未在 ~/Downloads 找到 export*.zip / 导出*.zip，请用 --health-zip 指定路径")
    return matches[0]


def collect_apple_health(year: int, health_zip: Optional[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    zpath = find_health_zip(health_zip)
    year_prefix = f"{year}-"

    daily_steps: collections.defaultdict[str, float] = collections.defaultdict(float)
    daily_dist_km: collections.defaultdict[str, float] = collections.defaultdict(float)
    daily_energy: collections.defaultdict[str, float] = collections.defaultdict(float)
    workouts: List[Dict[str, Any]] = []
    workout_types: collections.Counter[str] = collections.Counter()

    with zipfile.ZipFile(zpath, "r") as zf:
        xml_member = next(
            (n for n in zf.namelist() if n.endswith("export.xml") and "__MACOSX" not in n),
            None,
        )
        if not xml_member:
            raise RuntimeError(f"压缩包中未找到 export.xml：{zpath}")

        with zf.open(xml_member, "r") as stream:
            for _, elem in ET.iterparse(stream, events=("end",)):
                tag = elem.tag
                if tag == "Record":
                    sd = elem.attrib.get("startDate", "")
                    if sd.startswith(year_prefix):
                        rtype = elem.attrib.get("type", "")
                        day = sd[:10]
                        try:
                            val = float(elem.attrib.get("value", "0"))
                        except ValueError:
                            val = 0.0
                        if rtype == "HKQuantityTypeIdentifierStepCount":
                            daily_steps[day] += val
                        elif rtype == "HKQuantityTypeIdentifierDistanceWalkingRunning":
                            unit = elem.attrib.get("unit", "km")
                            daily_dist_km[day] += val * 1.60934 if unit == "mi" else val
                        elif rtype == "HKQuantityTypeIdentifierActiveEnergyBurned":
                            daily_energy[day] += val
                    elem.clear()
                elif tag == "Workout":
                    sd = elem.attrib.get("startDate", "")
                    if sd.startswith(year_prefix):
                        wtype = elem.attrib.get("workoutActivityType", "Workout").replace("HKWorkoutActivityType", "")
                        try:
                            dur_min = round(float(elem.attrib.get("duration", "0")), 1)
                        except ValueError:
                            dur_min = 0.0
                        workout_types[wtype] += 1
                        workouts.append({
                            "date": sd[:10],
                            "timestamp": sd[:19].replace(" ", "T") + "+08:00",
                            "type": wtype,
                            "duration_min": dur_min,
                        })
                    elem.clear()

    events: List[Dict[str, Any]] = []
    for idx, w in enumerate(workouts):
        events.append({
            "id": f"health_workout:{idx+1}",
            "source": "apple_health",
            "category": "health",
            "timestamp": w["timestamp"],
            "date": w["date"],
            "hour": int(w["timestamp"][11:13]) if len(w["timestamp"]) >= 13 else 18,
            "title": f"运动 · {w['type']}（{w['duration_min']} 分钟）",
            "summary": f"{w['date']} 完成 {w['type']}，时长 {w['duration_min']} 分钟",
            "location": None,
            "metrics": {"workout_type": w["type"], "duration_min": w["duration_min"]},
            "tags": ["workout", w["type"].lower()],
            "raw_ref": w["date"],
            "privacy": "normal",
        })

    # Add peak step days (>= 15000 steps) as highlight events
    for day, steps in sorted(daily_steps.items()):
        if steps >= 15000:
            events.append({
                "id": f"health_steps:{day}",
                "source": "apple_health",
                "category": "health",
                "timestamp": f"{day}T21:00:00+08:00",
                "date": day,
                "hour": 21,
                "title": f"暴走日 · {int(steps):,} 步",
                "summary": f"{day} 步行 {int(steps):,} 步（约 {daily_dist_km[day]:.1f} km）",
                "location": None,
                "metrics": {"steps": int(steps), "distance_km": round(daily_dist_km[day], 1)},
                "tags": ["high_steps"],
                "raw_ref": day,
                "privacy": "normal",
            })

    total_steps = int(sum(daily_steps.values()))
    total_dist = round(sum(daily_dist_km.values()), 1)
    peak_day = max(daily_steps.items(), key=lambda kv: kv[1]) if daily_steps else ("", 0)
    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "apple_health",
        "year": year,
        "zip_used": str(zpath),
        "days_recorded": len(daily_steps),
        "total_steps": total_steps,
        "avg_daily_steps": int(total_steps / len(daily_steps)) if daily_steps else 0,
        "total_distance_km": total_dist,
        "peak_step_day": {"date": peak_day[0], "steps": int(peak_day[1])},
        "total_workouts": len(workouts),
        "total_workout_minutes": round(sum(w["duration_min"] for w in workouts), 1),
        "workouts_by_type": dict(workout_types.most_common()),
    }
    return events, summary


# ---------------------------------------------------------------------------
# 7. YouTube Takeout (`watch-history.json`)
# ---------------------------------------------------------------------------
def collect_youtube_takeout(year: int, json_path: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    raw = json.loads(Path(json_path).expanduser().read_text(encoding="utf-8"))
    events: List[Dict[str, Any]] = []
    channels: collections.Counter[str] = collections.Counter()
    for idx, item in enumerate(raw):
        d = parse_ts_any(item.get("time"))
        if not d or d.year != year:
            continue
        title = (item.get("title") or "").replace("Watched ", "").replace("观看了 ", "").strip()
        subs = item.get("subtitles") or []
        channel = subs[0].get("name", "") if subs and isinstance(subs[0], dict) else ""
        if channel:
            channels[channel] += 1
        events.append({
            "id": f"youtube:{idx+1}",
            "source": "youtube",
            "category": "watch",
            "timestamp": iso_local(d),
            "date": d.strftime("%Y-%m-%d"),
            "hour": d.hour,
            "title": clean_snippet(title, 100),
            "summary": f"YouTube 频道：{channel}" if channel else "YouTube 观看记录",
            "location": None,
            "metrics": {"channel": channel},
            "tags": ["youtube"],
            "raw_ref": item.get("titleUrl", ""),
            "privacy": "normal",
        })
    events.sort(key=lambda x: x["timestamp"])
    summary = {
        "source": "youtube",
        "year": year,
        "total_watched": len(events),
        "top_channels": channels.most_common(15),
    }
    return events, summary


def main() -> int:
    ap = argparse.ArgumentParser(description="Modular local data collectors for what-i-did-this-year.")
    ap.add_argument("--year", type=int, default=dt.datetime.now().year)
    ap.add_argument("--out-dir", type=Path, default=Path("runs/raw"))
    ap.add_argument("--sources", type=str, default="", help="Comma-separated: photos,notes,browser,ai_agents,github,apple_health,youtube_takeout")
    ap.add_argument("--health-zip", type=str, default=None, help="Path to iPhone Health export.zip")
    ap.add_argument("--youtube-json", type=str, default=None, help="Path to Google Takeout watch-history.json")
    ap.add_argument("--extra-agent-dir", action="append", default=[], help="Extra AI agent JSONL dir")
    ap.add_argument("--export-photo-ids", type=str, default="", help="Comma-separated Apple Photos IDs to export")
    ap.add_argument("--media-out", type=Path, default=Path("runs/media_raw"), help="Output dir for exported photos")
    args = ap.parse_args()

    if args.export_photo_ids.strip():
        ids = [x.strip() for x in args.export_photo_ids.split(",") if x.strip()]
        res = export_photos_by_ids(ids, args.media_out)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if not res["failed"] else 1

    sources = [s.strip() for s in args.sources.split(",") if s.strip()]
    if not sources:
        print(json.dumps({"error": "NO_SOURCES_SELECTED", "message": "未选择任何数据源（无默认采集源），无法继续生成。"}, ensure_ascii=False, indent=2))
        return 2

    report: Dict[str, Any] = {"year": args.year, "collected": {}, "errors": {}}
    for src in sources:
        try:
            if src == "photos":
                res = collect_photos_sqlite(args.year)
                events, summary = res if res is not None else collect_photos_applescript(args.year)
            elif src == "notes":
                events, summary = collect_notes(args.year)
            elif src == "browser":
                events, summary = collect_browser(args.year)
            elif src == "ai_agents":
                events, summary = collect_ai_agents(args.year, args.extra_agent_dir)
            elif src == "github":
                events, summary = collect_github(args.year)
            elif src == "apple_health":
                events, summary = collect_apple_health(args.year, args.health_zip)
            elif src == "youtube_takeout":
                if not args.youtube_json:
                    raise ValueError("需要传入 --youtube-json <watch-history.json>")
                events, summary = collect_youtube_takeout(args.year, args.youtube_json)
            else:
                raise ValueError(f"collect_local.py 暂不直接采集 {src}（请按 references/data-sources.md 执行）")

            n = write_jsonl(args.out_dir / f"{src}.jsonl", events)
            write_summary(args.out_dir / f"{src}.summary.json", summary)
            report["collected"][src] = {"events_written": n, "summary": summary}
        except Exception as exc:
            report["errors"][src] = str(exc)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
