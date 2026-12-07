# `what-i-did-this-year`

<p align="center">
  <strong>Turn your scattered year into a bespoke, cinema-grade scroll-choreographed interactive HTML showcase.</strong><br/>
  <sub>Native desktop + mobile responsive · Pure-Canvas per-chapter HD PNG & calm GIF export studio · Zero default sources, 100% local-first</sub>
</p>

<p align="center">
  <a href="https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf"><strong>🎬 Live Demo</strong></a> ·
  <a href="./README.md">简体中文</a> ·
  <a href="#quick-install">Quick Install</a> ·
  <a href="#workflow--data-collection">Workflow & Dependencies</a> ·
  <a href="#what-gets-generated">What Gets Generated</a> ·
  <a href="#privacy-risks--disclaimer">Risks & Disclaimer</a>
</p>

---

**`what-i-did-this-year`** is an open-source Agent Skill for AI coding agents (Claude Code, Codex, Antigravity, Cursor, OpenCode, etc.).

Single-app year-in-review cards only see one slice of your year. This skill combines the personal data sources you **explicitly opt into** into one cross-source timeline, then guides your agent to craft a **standalone offline interactive cinema HTML webpage** with a **per-chapter PNG & slow animated GIF export studio**.

> **Live Demo**: 👉 [Explore a real generated 2026 showcase](https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf) (desktop widescreen & mobile responsive; scroll to the finale to try the per-chapter PNG / GIF export studio)

---

## Quick Install

```bash
# Recommended: install via skills CLI
npx skills@latest add modelzen/what-i-did-this-year

# Global install
npx skills@latest add modelzen/what-i-did-this-year -g

# Or clone directly into your agent's skills directory
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.agents/skills/what-i-did-this-year
```

Then simply tell your AI agent:

```text
Use what-i-did-this-year to build my 2026 annual interactive showcase
```

> Also works inside Feishu via [Vonvon Bot](https://github.com/modelzen/vonvon-bot).

---

## Workflow & Data Collection

### 1. Five-Stage Pipeline

```text
Stage 1 · Opt-in Selection & Check   — Ask ONLY target year + data sources (no defaults; empty stops).
                                       Run check_env.py ONLY on selected sources; disclose tools, risks & screenshot fallbacks.
Stage 2 · Collection & Detective     — Read-only local collection into runs/<YEAR>/raw/*.jsonl.
                                       Run fuse_timeline.py for timeline fusion, city clusters, 365-day heatmap & late-night cross-source trace.
Stage 3 · Open Story Intake          — Share a concise findings summary; let you add offline stories, extra photos & redactions.
Stage 4 · Curation & De-AI Gate      — Run inspiration_hub.py for a visual moodboard; approve outline & redactions; pass check_copy.py (0 hard hits).
Stage 5 · V1 → Audit → V2 & Delivery — Build V1 HTML → screenshot desktop (1440×900) & mobile (390×844) against 12 redlines → polish V2 → deliver.
```

### 2. Data Sources, Tools & Dependencies

- **Skip anything you don't want**—nothing is touched unless you opt in.
- **Want a chapter without granting permissions or installing tools?** Just share screenshots, photos, or copied text following the rightmost column.
- Whenever a selected source needs a CLI or permission, the agent explains the requirement and risk first—never installing silently.

| Data Source | Auto Collection (Optional) | Optional Install Command | Manual Input (No Auth / No Install) |
| :--- | :--- | :--- | :--- |
| **Apple Photos & Videos** (`photos`) | Bundled `scripts/collect_local.py` scans metadata locally and exports only 15–28 chosen highlights | Built into macOS (permission prompt) | Drop 15–28 favorite photos directly into chat |
| **AI Agent Logs** (`ai_agents`) | Bundled `scripts/collect_local.py` read-only scan of Claude Code / Codex / Antigravity / Cursor / WorkBuddy logs (auto-redacts secrets) | Zero external dependencies | Share usage screenshots or list the AI tools you used most |
| **Apple Notes** (`notes`) | Bundled `scripts/collect_local.py` local read-only (skips locked & sensitive folders) | Built into macOS (permission prompt) | Paste a few notes you'd like to feature into chat |
| **Browser History** (`browser`) | Bundled `scripts/collect_local.py` copies SQLite to temp file before read-only domain/hour stats (Chrome/Arc/Edge/Brave/Safari) | Zero external dependencies | Privacy-sensitive—simply leave unchecked if you'd rather skip |
| **GitHub** (`github`) | Bundled `scripts/collect_local.py` via official GitHub CLI (`gh`) read-only GraphQL | `brew install gh` (Win: `winget install GitHub.cli`) → `gh auth login` | Send a screenshot of your contribution graph + top repo names |
| **Feishu / Lark** (`feishu`) | Official [`@larksuite/cli`](https://github.com/larksuite/cli) (`lark-cli`) read-only calendar/docs/meetings/tasks summary | `npm install -g @larksuite/cli@latest` → `lark-cli config init` → `lark-cli auth login --recommend` (optional skills: `npx skills@latest add larksuite/cli`) | Paste your key projects, recap bullets, or redacted screenshots |
| **WeChat Moments & Chats** (`wechat`) | **Screenshots recommended by default (no tool needed!).**<br>Optional advanced: third-party [`yichen-wechat-local-vault`](https://github.com/mcncarl/yichen-skills) local DB parser | Not installed by default; opt-in manual install only after risk review: `npx skills@latest add mcncarl/yichen-skills --skill yichen-wechat-local-vault` | ⭐ **Recommended**: send long screenshots, selected posts, or copied text directly into chat |
| **Apple Health** (`apple_health`) | Bundled `scripts/collect_local.py` streaming offline parser for official iPhone `export.zip` | Zero external dependencies | Send Apple Health yearly step / workout summary screenshots |
| **Weibo / Bilibili / Douban / WeRead / NetEase Music** | Read-only extraction via **any browser automation tool already available** in your agent environment (never forces a specific browser, never asks for passwords) | None required | ⭐ **Easiest**: send app year-in-review screenshots, liked playlists, or profile screenshots |
| **YouTube** (`youtube`) | Google Takeout `watch-history.json`, or existing logged-in browser read-only | None required | Share watch history or favorite channel screenshots |
| **Offline Memories** (`manual`) | Freeform stories, photos & clips added in Stage 3 | Zero dependencies | Tell your stories or drop photos/clips directly into chat |
| **Optional `ffmpeg`** | Only for generating the bonus 9:16 MP4 highlight reel (**not required** for HTML or PNG/GIF export) | `brew install ffmpeg` | Not needed for the interactive webpage or PNG/GIF export (only skips MP4) |

> **In short**: Skip any source you're not comfortable with—or simply drop screenshots and copied text into chat to build the same chapters with zero setup.

---

## What Gets Generated?

Once enough opted-in slices are collected, the agent produces a cohesive, art-directed package (never a dull Markdown summary or white-box slide deck):

1. **A Standalone Offline Interactive Cinema HTML (`runs/<YEAR>/dist/index.html`)**
   - **Damped Single-Stage Scroll Engine**: tailored separately for desktop widescreen and mobile screens;
   - **Continuous Real-Photo Cinema River**: Act 01 deep generative particle opening + Acts 02–Finale each anchored on a unique, non-colliding shallow-DOF user photo backdrop, paired with a default-muted click-free ambient Web Audio soundtrack;
   - **High-Craft Interactive Acts** (dynamically composed from your opted-in sources): dual-platform native Feishu client, Bilibili anti-collision danmaku theater + 365-day energy bar, light-mode WeChat Moments vertical feed, native Weibo feed, deep-space procedural 3D ray-shaded AI planets, seamless 3D S-curve 35mm film strip, brushed-metal Hi-Fi turntable, mechanical watch + cross-source late-night timeline, real 52×7 GitHub heatmap, 2K shutter-gaze pause, and offline interactive vector map;
   - **De-AI Editorial Copy**: verified via `scripts/check_copy.py` (0 hard violations).
2. **Built-in Full-Chapter PNG & Calm GIF Export Studio (Pure Canvas 2D, Zero OS Permissions)**
   - Multi-select any chapters and switch between **Portrait (`3:4` / `9:16`)** and **Landscape (`16:9`)** with true dual-orientation reflow;
   - Built-in zero-dependency pure-JS **GIF89a encoder** with rock-steady static backdrops and calm **`4.8s–6.0s` cinematic foreground motion** synced 1:1 with the live preview;
   - **Mobile / Feishu / WeChat Save Ready**: outputs real `data:image/...` Data URIs and auto-opens an unobstructed full-screen long-press save lightbox on mobile, plus clipboard image copy and Web Share API support.
3. **Optional Cloud Publish**
   - Preview locally first; when satisfied, optionally publish to **Feishu Miaoda** (with per-app isolated asset upload & CORS-safe Canvas export) or static hosting such as GitHub Pages / Cloudflare Pages.

👉 Try a real finished output here: [Live Interactive Demo](https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf)

---

## Privacy, Risks & Disclaimer

- **Local-First, Opt-In Only**: No data source is enabled by default. All collected slices, photos, and outputs stay locally under `runs/<YEAR>/` (only `inspiration_hub.py` fetches public SpaceDesign catalog metadata, with automatic offline fallback). Payment and banking bills are excluded by default.
- **Tool & Third-Party Risks**:
  - Official CLIs (`gh`, `@larksuite/cli`) require your explicit OAuth authorization; browser reads run strictly read-only on already signed-in tabs and never ask for plaintext passwords.
  - Third-party local WeChat database parsers (such as `yichen-wechat-local-vault`) involve reading encrypted local databases and elevated system permissions, carrying privacy, platform risk-control, and client-version compatibility risks. **Screenshots/copied text are strongly recommended by default, and no decryption tool is ever installed silently.**
- **Review Before Publishing**: Before making any hosted link public (e.g., on Feishu Miaoda or GitHub Pages), carefully review every act and exported card to ensure no private personal/colleague details, addresses, or confidential work data remain.
- **Disclaimer**: This repository is provided **"AS IS"** under the [MIT License](./LICENSE). Users choose which data sources to include, which third-party CLIs/skills to install or authorize, and whether to publish generated pages at their own discretion and risk. Authors and contributors assume no liability for account restrictions, third-party tool issues, or unintended data disclosure.

---

## Repository Structure & Quick Verification

```text
what-i-did-this-year/
├── SKILL.md                            # Main skill entrypoint & 5-stage protocol (v3.2)
├── README.md / README_EN.md            # Bilingual documentation
├── LICENSE / NOTICE.md                 # MIT License & third-party catalog attribution
├── references/                         # Data sources, schema, de-AI rules, native blueprints, craft & export specs
├── scripts/                            # 7 pure Python 3 stdlib scripts
└── examples/demo-story.json            # Fictional demo dataset (zero real personal data)
```

```bash
python3 scripts/check_copy.py --story examples/demo-story.json --text
python3 scripts/render_html.py --story examples/demo-story.json --out /tmp/demo-year.html
```
