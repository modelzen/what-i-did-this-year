# `what-i-did-this-year`

<p align="center">
  <strong>Turn your scattered year into a bespoke, cinema-grade scroll-choreographed interactive HTML showcase.</strong><br/>
  <sub>Native desktop + mobile responsive · Pure-Canvas per-chapter HD PNG & calm looping GIF export studio · Zero default data sources, 100% local-first</sub>
</p>

<p align="center">
  <a href="./README.md">简体中文</a> ·
  <a href="#quick-install">Quick Install</a> ·
  <a href="#opt-in-data-sources">Data Sources</a> ·
  <a href="#key-highlights">Highlights</a> ·
  <a href="#workflow">Workflow</a> ·
  <a href="./SKILL.md">Full Skill Spec (v3.2)</a>
</p>

---

**`what-i-did-this-year`** is an open-source Agent Skill for AI coding agents (Claude Code, Codex, Antigravity, Cursor, OpenCode, etc.).

Single-app year-in-review pages only see one silo of your life. This skill fuses the personal data sources you **explicitly opt into**—photos, AI coding sessions, GitHub commits, Feishu/Lark, browser history, Apple Notes, social feeds, music, videos, health stats, and offline stories—into a unified timeline, then directs your agent to craft a **standalone offline interactive cinema webpage** plus a **zero-permission per-chapter PNG & animated GIF export studio**.

---

## Quick Install

### Option 1: Install via `skills` CLI (Recommended)

```bash
npx skills@latest add modelzen/what-i-did-this-year
```

Install globally or target a specific agent:

```bash
# Global install across all workspaces
npx skills@latest add modelzen/what-i-did-this-year -g

# Target a specific agent (e.g. claude-code / codex / cursor)
npx skills@latest add modelzen/what-i-did-this-year -a claude-code
```

### Option 2: Manual `git clone`

```bash
# Shared .agents skills directory (Antigravity / Codex / multi-agent)
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.agents/skills/what-i-did-this-year

# Or Claude Code
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.claude/skills/what-i-did-this-year
```

> Works great standalone or inside Feishu via [Vonvon Bot](https://github.com/modelzen/vonvon-bot).

---

## Usage

Once installed, open your AI agent in any directory and ask:

```text
Use what-i-did-this-year to build my 2026 annual interactive showcase
```

The agent begins at **Stage 1** by asking only for the target year and which data sources you want to opt into—no unsolicited defaults, no premature style quizzes.

---

## Key Highlights (v3.2)

- **Zero Default Data Sources & Local-First Privacy**
  - Nothing is collected unless you explicitly opt in; empty selection stops cleanly.
  - All collected slices stay locally under `runs/<YEAR>/`. Before installing any helper or reading local databases, the agent discloses requirements, risks, and zero-risk screenshot alternatives. Financial/payment accounts are excluded by default.
- **Continuous Real-Photo Cinema Stage (Never a Rigid PPT Deck)**
  - Single-stage damped scroll engine (`#cinemaStage` + `damp`) choreographs smooth spatial transitions.
  - **Act 01** opens with a zero-photo deep generative particle canvas; **Act 02 through the Finale** each ride on a globally unique shallow-DOF user photo backdrop with strict anti-collision (`bg !== foreground`).
  - Default-muted, click-free ambient Web Audio soundtrack with exponential fade-out and clean `AudioContext` teardown.
- **Pixel-Faithful Native App Blueprints + Cross-Library Visual Remixing**
  - **Tier 1 Native Recreations**: Dual-platform Feishu/Lark (desktop 4:3 three-pane ↔ mobile list/chat switch), Bilibili danmaku cinema (sky-zone anti-collision danmaku + 365-day energy bar), light-mode WeChat Moments vertical scroll feed, and native Weibo timeline—always using real photo avatars.
  - **Dynamic Inspiration Hub**: Connects live + offline to [SpaceDesign](https://spacedesign.art) (`scripts/inspiration_hub.py`) with visual moodboard collage generation, supporting procedural 3D planets, seamless 3D S-curve 35mm film strips, brushed-metal Hi-Fi turntables, mechanical watches, 52×7 GitHub heatmaps, 2K shutter-gaze pauses, and offline interactive vector maps.
- **De-AI Editorial Gate + Mandatory Art-Director V1 → Critique → V2 Loop**
  - Every user-facing Chinese line passes deterministic verification (`scripts/check_copy.py`, 0 hard violations).
  - Before delivery, the agent screenshots both desktop (`1440×900`) and mobile (`390×844` @ `3× DPR`), writes an honest `critique-v1.md` against 12 aesthetic redlines, fixes every issue in V2, and visually re-verifies before handing off.
- **Full-Chapter HD PNG & Slow Animated GIF Export Studio (Pure Canvas 2D)**
  - Multi-select any chapters with a prominent **Portrait (`3:4` / `9:16`) ↔ Landscape (`16:9`)** layout switcher that truly reflows each chapter.
  - Built-in zero-dependency pure-JS **GIF89a encoder** (Median-Cut 255-color palette + 4×4 Bayer dithering + transparent-delta bounding-box LZW): rock-steady static backdrops + calm **`4.8s–6.0s` cinematic foreground animations** synced 1:1 with the live preview.
  - **Mobile / Feishu / WeChat WebView Save Ready**: renders real `data:image/...` Data URIs (never dead `blob:` download links) and auto-opens a clean full-screen long-press save lightbox on mobile, with clipboard copy and Web Share API support.

---

## Opt-In Data Sources

- **Local Direct**: Apple Photos & Videos, AI Agent Logs (Claude Code / Codex / Antigravity / Cursor / WorkBuddy), Apple Notes, Browser History (Chrome / Arc / Edge / Brave / Safari), WeChat Moments & Chats (screenshot-first recommended)
- **Work & Code**: Feishu / Lark (IM, Docs, Calendar, Meetings, OKR, Tasks), GitHub
- **Social & Media**: Weibo, Douban, Bilibili, YouTube, WeRead, NetEase Cloud Music
- **Health & Manual**: Apple Health export, plus freeform offline stories, photos, and videos

---

## Workflow

```text
Stage 1: Opt-in source selection & transparent readiness checks
Stage 2: Modular collection, timeline fusion & cross-source late-night / peak detective
Stage 3: Open story intake (offline memories, extra media & redaction requests)
Stage 4: Visual moodboard planning, act outline & deterministic de-AI copy gate
Stage 5: V1 build -> 12-redline Art-Director critique -> V2 polish -> local preview (+ optional cloud publish)
```

---

## Quick Verification

All bundled helper scripts run on pure Python 3 standard library:

```bash
python3 scripts/check_copy.py --story examples/demo-story.json --text
python3 scripts/render_html.py --story examples/demo-story.json --out /tmp/demo-year.html
```

---

## License & Notice

- Code and skill specifications are licensed under the [MIT License](./LICENSE).
- Public design catalog metadata referenced by the inspiration hub is attributed in [NOTICE.md](./NOTICE.md).
