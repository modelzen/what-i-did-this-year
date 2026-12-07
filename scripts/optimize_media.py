#!/usr/bin/env python3
"""
optimize_media.py — Optimize selected photos & video clips referenced in story.json,
and optionally synthesize a 15-25s 1080x1920 vertical highlight MP4 via ffmpeg.
Pure Python 3.9+ stdlib + macOS `sips` / `ffmpeg`.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Set

IMG_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tiff"}
VID_EXTS = {".mov", ".mp4", ".m4v", ".mkv"}


def collect_referenced_files(story: dict) -> List[str]:
    files: List[str] = []
    seen: Set[str] = set()

    def add(name: object) -> None:
        if isinstance(name, str) and name.strip() and name not in seen:
            seen.add(name)
            files.append(name)

    hero = story.get("hero") or {}
    add(hero.get("cover_media"))
    add(hero.get("video_loop"))
    for ch in story.get("chapters") or []:
        for m in ch.get("media") or []:
            add(m.get("file"))
    return files


def optimize_image(src: Path, dst: Path, max_dim: int = 1280) -> Path:
    jpg_dst = dst.with_suffix(".jpg")
    jpg_dst.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("sips"):
        # macOS sips automatically handles HEIC + EXIF orientation cleanly
        r = subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", "-Z", str(max_dim), str(src), "--out", str(jpg_dst)],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and jpg_dst.exists():
            return jpg_dst
    if shutil.which("ffmpeg"):
        r = subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(src),
                "-vf", f"scale='min({max_dim},iw)':'min({max_dim},ih)':force_original_aspect_ratio=decrease",
                "-q:v", "4", str(jpg_dst),
            ],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and jpg_dst.exists():
            return jpg_dst
    try:
        from PIL import Image, ImageOps
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            im.save(jpg_dst, format="JPEG", quality=84, optimize=True)
        if jpg_dst.exists():
            return jpg_dst
    except Exception:
        pass
    # Pure fallback without transcoding: preserve original suffix so PNG/WebP never get misnamed .jpg
    orig_dst = dst.with_suffix(src.suffix.lower() or ".jpg")
    shutil.copy2(src, orig_dst)
    return orig_dst


def optimize_video_clip(src: Path, dst: Path, max_sec: int = 6) -> Path:
    dst = dst.with_suffix(".mp4")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not shutil.which("ffmpeg"):
        shutil.copy2(src, dst)
        return dst
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src), "-t", str(max_sec), "-an",
            "-vf", "scale='min(720,iw)':-2",
            "-c:v", "libx264", "-preset", "fast", "-crf", "26",
            "-movflags", "+faststart", "-pix_fmt", "yuv420p",
            str(dst),
        ],
        capture_output=True,
        text=True,
    )
    return dst


def build_vertical_reel(images: List[Path], out_mp4: Path, sec_per_slide: float = 2.6) -> bool:
    if not shutil.which("ffmpeg") or not images:
        return False
    picks = images[:8]
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        seg_paths: List[Path] = []
        frames = int(sec_per_slide * 30)
        for idx, img in enumerate(picks):
            seg = Path(td) / f"seg_{idx:02d}.mp4"
            # Crisp 1080x1920 vertical darkroom frame with subtle Ken Burns zoom
            vf = (
                "scale=1200:2134:force_original_aspect_ratio=increase,"
                "crop=1200:2134,"
                f"zoompan=z='min(zoom+0.0008,1.08)':d={frames}:"
                "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
                "fade=t=in:st=0:d=0.35,fade=t=out:st="
                f"{max(0.2, sec_per_slide - 0.35):.2f}:d=0.35"
            )
            r = subprocess.run(
                [
                    "ffmpeg", "-y", "-loop", "1", "-i", str(img),
                    "-vf", vf, "-t", f"{sec_per_slide:.2f}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "22",
                    "-pix_fmt", "yuv420p", str(seg),
                ],
                capture_output=True,
                text=True,
            )
            if r.returncode == 0 and seg.exists():
                seg_paths.append(seg)
        if not seg_paths:
            return False
        concat_list = Path(td) / "list.txt"
        concat_list.write_text("\n".join(f"file '{p}'" for p in seg_paths) + "\n", encoding="utf-8")
        r = subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-c", "copy", "-movflags", "+faststart", str(out_mp4),
            ],
            capture_output=True,
            text=True,
        )
        return r.returncode == 0 and out_mp4.exists()


def main() -> int:
    ap = argparse.ArgumentParser(description="Optimize media and optionally render vertical MP4 reel.")
    ap.add_argument("--story", type=Path, required=True)
    ap.add_argument("--media-in", type=Path, required=True)
    ap.add_argument("--media-out", type=Path, required=True)
    ap.add_argument("--max-dim", type=int, default=1280)
    ap.add_argument("--make-reel", action="store_true")
    ap.add_argument("--reel-out", type=Path, default=None)
    args = ap.parse_args()

    story = json.loads(args.story.read_text(encoding="utf-8"))
    refs = collect_referenced_files(story)
    args.media_out.mkdir(parents=True, exist_ok=True)

    optimized_imgs: List[Path] = []
    processed = {}
    missing = []

    for name in refs:
        src = args.media_in / name
        if not src.exists():
            # Try stem match (e.g. HEIC vs jpg)
            cands = list(args.media_in.glob(f"{Path(name).stem}.*"))
            src = cands[0] if cands else src
        if not src.exists():
            missing.append(name)
            continue
        ext = src.suffix.lower()
        if ext in IMG_EXTS:
            outp = optimize_image(src, args.media_out / name, args.max_dim)
            optimized_imgs.append(outp)
            processed[name] = str(outp)
        elif ext in VID_EXTS:
            outp = optimize_video_clip(src, args.media_out / name)
            processed[name] = str(outp)

    reel_ok = False
    reel_path = args.reel_out or (args.story.parent / "dist/share-reel.mp4")
    if args.make_reel and optimized_imgs:
        reel_ok = build_vertical_reel(optimized_imgs, reel_path)

    print(json.dumps({
        "processed": processed,
        "missing": missing,
        "reel_generated": reel_ok,
        "reel_path": str(reel_path) if reel_ok else None,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
