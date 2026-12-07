---
name: what-i-did-this-year
description: >-
  「今年干了啥」私人年度采集与电影级互动展示生成器：build a bespoke, scroll-choreographed
  personal annual showcase HTML webpage (native desktop + mobile responsive, never a rigid
  PPT card template) anchored on a fixed continuous real-photo cinema river, cross-library
  remixed via a live + offline SpaceDesign inspiration & element hub (with visual collage
  sheet, never blind text template guessing), 4 pixel-faithful Tier-1 native-app blueprints
  (Feishu, Bilibili, WeChat Moments, Weibo), mandatory Art-Director V1→critique→V2 polish
  loop, de-AI editorial copy verified by deterministic scripts, zero-screech optional BGM,
  a per-chapter PNG + per-chapter animated-GIF export studio (pure Canvas, zero OS
  permissions), and optional Feishu Miaoda cloud preview/publish. Zero default data sources:
  every source requires explicit user opt-in. Use when the user asks "今年干了啥", wants a
  personal annual showcase / life wrapped HTML page, or invokes the `what-i-did-this-year`
  skill.
---

# 今年干了啥（`what-i-did-this-year` v3.2）· 私人年度采集与电影级互动展示

> 路径约定：下文命令中的 `<SKILL_DIR>` 指本 `SKILL.md` 所在的目录（无论安装于 `.agents/skills/`、`~/.claude/skills/`、`~/.codex/skills/` 还是 `~/.cursor/skills/` 均可通用）。

本 Skill 把你显式勾选的多渠道个人生活记录，编排成一部**连贯丝滑、千人千面的电影级滚动互动长卷 HTML**（双端原生适配桌面与手机，彻底摆脱 PPT 幻灯片与单一死板模板），以**全幕次用户实拍浅景深电影河流**为固定底盘，跨幕自由融合 [SpaceDesign](https://spacedesign.art/inspiration) 四大公开灵感素材库与四大高还原原生平台蓝图，经过**强制性的美术总监自审迭代闭环（V1→挑刺→V2）**打磨出精品，并内置**「1:1 忠实还原展示页 · 一幕一实拍 PNG + 一幕一前景交互动效 GIF（支持手机竖版/电脑横版）」**导出台。

> **核心原则（绝不妥协）**：
> 1. **零默认采集 + 极简开场**：**没有任何默认采集的数据源**，但 Stage 1 **只问一件事——目标年份（默认今年）与要采集哪些数据源**。**严禁**在开头问「公开分享版 vs 个人珍藏版」「想要什么风格」「要不要发妙搭/朋友圈」等让用户大脑空白的多余问题；始终只做**一个默认脱敏的完整版本**。**空选直接停止流程**。
> 2. **前置依赖与风险全透明（绝不静默安装，浏览器控制彻底解耦）**：动手装任何依赖或读取数据前，必须按 [references/data-sources.md](./references/data-sources.md) 讲清**要装什么、有没有风险、以及零风险截图/导出替代法**——尤其**微信**本地解库工具存在一定隐私/风控与操作复杂度风险，**默认优先让用户直接发朋友圈长截图/精选截图**；网页采集与视觉验收**不绑死任何特定浏览器**，用户环境有什么浏览器控制工具就用什么（都没有就走截图喂料或系统浏览器预览）。默认排除支付宝与银行/支付账单。
> 3. **固定电影底盘：全幕次实拍浅景深河流 + 真连贯滚动（绝不出现纯白 PPT 墙！）**：
>    - **Act 01（开屏）**为深邃生成式艺术画布（零照片，严禁空洞纯白/纯米白底）；
>    - **Act 02 至终章每一幕**必须铺满一张**各不相同的清晰可辨的用户实拍浅景深底图**，幕与幕之间直接由景深实拍溶解推进（严禁亮白与暗黑之间来回硬闪切！），配合真正的滚动联动空间动效，确保如电影长卷般连贯。
> 4. **跨库自由混搭（告别盲猜纯文字选模板！）+ 守住四大原生招牌**：
>    - **不逼用户看纯文字盲猜 A/B/C 模板**，也不把整站锁死在 1 套方框风格里！Agent 运行 `scripts/inspiration_hub.py --mode moodboard --visual-sheet ...` 从 SpaceDesign 四大库**跨幕抽取互不重复的视觉形态与真实交互代码片段**；
>    - **Tier 1 四大原生平台（飞书 / B站 / 微信朋友圈 / 微博）**强制按 [references/native-app-blueprints.md](./references/native-app-blueprints.md) 高还原（含真实实拍头像，严禁黑圆单字丑头像或偷懒文字表格！）。
> 5. **先减法编剧与跨源侦探，再去 AI 味强验收**：文案严禁报菜名、伪文艺鸡汤与编造事实；写入前必须跑通 `check_copy.py` 零硬违规。
> 6. **强制「美术总监自审迭代闭环（V1→挑刺→V2）」+ 先本地预览、后按需发布妙搭**：**绝不把第一版草稿直接丢给用户！** 做完 V1 必须双端截屏、用 `read_file` 亲眼按 10 条审美红线逐屏挑刺写入 `critique-v1.md`、强制重修 V2 并复验通过后，才交出本地预览地址，并顺便询问是否发布到飞书妙搭看手机版。

---

## 阶段总览（严格按顺序推进，守住 3 个轻量闸门）

```text
Stage 1: 极简选源与按需就绪    ──(闸门 1: 只问年份 + 勾选数据源，绝不多问！完成后按需就绪)
Stage 2: 采集、融合与跨源侦探   ──(各 Collector 写入 runs/<YEAR>/raw/ → fuse_timeline.py + 峰值/深夜跨源溯源)
Stage 3: 自由补充切口          ──(闸门 2: 汇报摸底摘要与侦探线索，让用户补充线下故事/照片/不想露出的内容)
Stage 4: 跨库灵感策划与去味     ──(闸门 3: 确认分幕大纲与脱敏清单，不逼用户文字盲选模板 → check_copy.py 零硬违规)
Stage 5: V1渲染 → 强制自审修V2 → 交付 ──(optimize_media.py → V1定制HTML → 10条红线自审挑刺写critique → 修出V2复验 → 本地预览 + 可选妙搭发布)
```

---

## Stage 1 · 极简选源与按需就绪（交互闸门 1）

1. **只问一件事：目标年份 + 逐项勾选数据源（严禁默认勾选，也严禁多问无关选择题！）**：
   - **目标年份**：默认当前年份（如 `2026`，不必单独占一题）。
   - **逐项勾选数据源**（**无默认必选项**，以下全部由用户显式挑选）：
     - 本机直连：`Apple 照片与视频`、`AI Agent 本地记录（Claude Code / Codex / Antigravity / Cursor / WorkBuddy）`、`Apple Notes（备忘录）`、`浏览器历史（Chrome / Arc / Edge / Brave / Safari）`、`微信聊天与朋友圈`
     - 协作与代码：`飞书（消息 / 文档 / 日历 / 会议 / OKR / 任务）`、`GitHub`
     - 社交与文娱：`微博`、`豆瓣`、`B站`、`YouTube`、`微信读书`、`网易云音乐`
     - 运动与健康：`iPhone 健康（Apple Health）`
   - **极简铁律**：**严禁**问「公开分享版 vs 个人珍藏版」「想要什么视觉风格」「要不要发布/分享」；**空选直接停止流程**。
2. **仅对用户明确勾选的来源做环境体检（严禁传入 `--all` 或未选源）**：
   ```bash
   python3 <SKILL_DIR>/scripts/check_env.py --sources <仅含用户勾选的source列表>
   ```
3. **透明告知依赖与风险 + 按需引导就绪（绝不静默安装！）**：
   - 读取 [references/data-sources.md](./references/data-sources.md)，**仅针对用户已勾选且需要安装、授权或手动导出的项**，先一次性说清「需装什么工具/开什么权限、有没有安全或风控风险、以及零风险替代方案」，等用户点头后再执行；
   - **微信特别提醒**：若用户勾选了微信，主动告知本地数据库解密工具（如 `yichen-wechat-local-vault`）操作复杂且有一定隐私/风控风险，**优先推荐零风险方式——直接把想放进总结的朋友圈长截图/单条截图或文案发给 Agent**；仅在用户明确知情并自愿要求时才只读调用本机已安装的本地微信读取工具，绝不静默帮用户下载安装；
   - **浏览器控制不绑死特定工具**：微博 / B站 / 豆瓣 / 微信读书 / 网易云等网页源，优先使用**当前环境已有的任意浏览器控制能力**（内置 browser 工具、Playwright、Chrome DevTools MCP、Puppeteer 或用户已装的 `ego-browser` 等）只读抓取；若无任何浏览器控制工具，直接请用户发年度报告/歌单/主页截图替代。

---

## Stage 2 · 模块化采集、时空融合与跨源侦探

创建目录 `runs/<YEAR>/raw/` 与 `runs/<YEAR>/fused/`：
1. **运行自动化本地采集器**（仅传入用户勾选且已就绪的来源）：
   ```bash
   python3 <SKILL_DIR>/scripts/collect_local.py \
     --year <YEAR> --out-dir runs/<YEAR>/raw --sources <已就绪本地源>
   ```
2. **采集独立 Skill / 登录态来源**（飞书 / 微信 / 微博 / 豆瓣 / B站 / YouTube / 微信读书 / 网易云），按 [references/data-sources.md](./references/data-sources.md) 写入 `runs/<YEAR>/raw/<source>.jsonl`。
3. **运行统一时空融合脚本**：
   ```bash
   python3 <SKILL_DIR>/scripts/fuse_timeline.py --year <YEAR> --run-dir runs/<YEAR>
   ```
4. **跨源时间戳侦探（Cross-Source Detective）**：检索全年最晚未睡（`00:00–05:00`）、全年最忙一日与最反差一周，回查所有已选源在该时间点 `±30 分钟` 内的真实动作，还原有血有肉的生活现场。

---

## Stage 3 · 自由补充切口（交互闸门 2 · 强制暂停）

展示克制精炼的摸底摘要（各源条目数与缺口、城市跨度、最忙/最松弛月份、深夜侦探实况、反差品味），并暂停询问：
> 以上是从你选的渠道里挖到的线索。在开始编排分幕前，**今年还有没有没落在这些数据里的事，或者你特别想放进来的照片、视频、线下故事、转折点，都可以现在直接塞给我**（打字、贴链接、拖图片都行）。顺便也可以提一句：哪几件事算今年真正的主角？有没有不想露出来的人名、项目名或片段？

将补充文字存入 `runs/<YEAR>/raw/manual_notes.md`，额外媒体存入 `runs/<YEAR>/raw/manual_media/`。

---

## Stage 4 · 跨库灵感策划、素材精挑与去 AI 味（交互闸门 3）

动手编排前，**必须完整读取**：
- [references/native-app-blueprints.md](./references/native-app-blueprints.md)（Tier 1 四大原生平台像素级高还原蓝图与禁用黑圆单字头像红线）
- [references/inspiration-library.md](./references/inspiration-library.md)（SpaceDesign 四大素材库跨幕融合策略与挑好去坏法则）
- [references/cinema-craft-playbook.md](./references/cinema-craft-playbook.md)（连续实拍电影底盘铁律 + 场景灵感菜单 + 工程避坑清单）
- [references/editorial-and-deai.md](./references/editorial-and-deai.md)（减法编剧 + 去 AI 味双闸门 + 脱敏红线）
- [references/schema-and-fusion.md](./references/schema-and-fusion.md)（数据结构规范）

### 4.0 运行动态灵感引擎 + 生成可视化灵感拼板（绝不逼用户看纯文字盲猜模板！）
```bash
# 生成跨库混搭简报 + 真实缩略图可视化拼板 HTML（零依赖，直接带 SpaceDesign 真实缩略图、色板与预览链接）
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode moodboard \
  --sources <用户实际勾选的source列表> \
  --visual-sheet runs/<YEAR>/moodboard-sheet.html

# 对选中的风格与多个微交互元素，提取完整 guide 与可改造 CSS/HTML snippet 代码：
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode inspect --lib <styles|elements|skills|signature> --slug <slug>

# 若用户口述了某幕具体想法（如音乐/时钟/AI 幕脑洞），实时双语寻宝：
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode search --query "<关键词>" --limit 8
```
- **亲眼看一眼 `runs/<YEAR>/moodboard-sheet.html`**（`read_file`），把真正高审美的不同风格 DNA、动效代码片段与灵感火花**拆开融入到不同篇章里**——**严禁**只挑 1 套风格然后让 12 幕全套同一种纯白方框模板！

### 4.1 语感对齐与精选实拍照片（严禁导出全库！）
1. 按优先级加载个人语感基线（`./voice-baseline.md` → `~/.huoren-polish/profile.md` → 现场采样自 `runs/<YEAR>/fused/voice_samples.md`）。
2. 从 `runs/<YEAR>/raw/photos.jsonl`（或用户手动提供的照片目录）筛选 **15–28 张高光照片**，确保**每一幕都有一张各不相同、色彩明朗有辨识度的实拍底图**，**且同幕背景图与前景主图严格错开不撞车（`bg !== heroImg`）**，外加 1 张讨喜的实拍图作用户原生头像！仅导出选中 ID：
   ```bash
   python3 <SKILL_DIR>/scripts/collect_local.py \
     --year <YEAR> --out-dir runs/<YEAR>/raw \
     --export-photo-ids <id1,id2,...> --media-out runs/<YEAR>/media_raw
   ```
3. **亲眼视觉抽检**：用 `read_file` 查看全部候选照片，淘汰糊片、死黑看不清轮廓的图、杂乱截图与含他人正脸的照片。

### 4.2 分幕导演大纲与脱敏确认（交互闸门 3 · 不做纯文字风格盲选！）
向用户呈交精炼的 `runs/<YEAR>/story-outline.md`（对话内直接展示要点，同时附上已生成的视觉参考拼板 `runs/<YEAR>/moodboard-sheet.html` 路径）：
- **无需让用户做抽象的 A/B/C 纯文字风格盲选**！直接给出你为 TA 跨库策划好的 **6–12 幕动态分幕方案**：每幕配哪张实拍底图、跨源数据锚点、采用哪种互不重复的视觉语法与 SpaceDesign 交互元素（标明 Tier 1 四大原生还原、Tier 2 参考或新玩法、Tier 3 创新玩法与终章「一幕一图 + 一幕一动效 GIF」导出台）；
- **脱敏清单**：默认隐去同事/朋友真名、工作机密、精确住址与私密片段；
- 告诉用户：*「看看分幕重点和脱敏清单有没有要增删的；如果某一幕你想冲更惊艳的大招交互或指定某个氛围，直接告诉我一起细调，没问题我就先开做并按 12 条审美红线自审打磨两轮再给你看成品！」*

### 4.3 强制去 AI 味机器质检（不可跳过！）
全部面向用户的中文文案在渲染前必须跑通 `check_copy.py` 归零：
```bash
python3 <SKILL_DIR>/scripts/check_copy.py --story runs/<YEAR>/story.json --text
# 或校验导出文案文件：
python3 <SKILL_DIR>/scripts/check_copy.py --file runs/<YEAR>/copy_draft.md --text
```

---

## Stage 5 · V1 定制渲染 → 强制美术总监自审修 V2 → 本地预览与可选妙搭发布

完整读取 [references/html-and-share.md](./references/html-and-share.md)、[references/native-app-blueprints.md](./references/native-app-blueprints.md) 与 [references/cinema-craft-playbook.md](./references/cinema-craft-playbook.md)。

### 5.1 优化媒体
```bash
python3 <SKILL_DIR>/scripts/optimize_media.py \
  --story runs/<YEAR>/story.json --media-in runs/<YEAR>/media_raw \
  --media-out runs/<YEAR>/media_opt --make-reel
```

### 5.2 构建 V1 定制电影级互动长卷 HTML
- **路径 A（默认推荐）**：在 `runs/<YEAR>/` 下编写专属渲染构建脚本，生成离线单文件 `runs/<YEAR>/dist/index.html`（图片全内嵌 Data URI、零外部 CDN、绝不热链外部灵感图）：
  - 守住**固定电影底盘**（`#cinemaStage` + `damp` + Act 01 深色生成式艺术画 + Act 02–终章每幕各不相同的明朗实拍浅景深底图 + 真实滚动联动转场）；
  - 守住 **Tier 1 四大原生蓝图**（飞书双端原生窗口、B站弹幕影院、微信朋友圈纵向刷屏、微博原生流，全实拍头像）；
  - **跨幕融合**已 `inspect` 的多个 SpaceDesign 元素代码片段，保证相邻两幕绝不雷同、绝不方框套到底；
  - 终章内嵌**「一幕一独立实拍 PNG + 一幕一独立交互动效 GIF」多选导出台**（统一 `renderChapterFrame(ctx, chapter, t)` 动画引擎 + 零依赖 GIF89a 编码器，零系统权限）；
  - **终章与分享页固定开源同款入口（必保，不可省略！）**：在终章页的**独立非正文边缘区**（桌面端悬浮在**右下角**或底部边缘栏，手机端固定在**最底部非正文区**，严禁藏在正文按钮堆里！）放置高辨识度暖金描边磨砂铭牌（`.finale-skill-dock`），固定包含：`前往 GitHub ↗`（`https://github.com/modelzen/what-i-did-this-year`）、`复制链接`、`复制 npx 命令`（`npx skills@latest add modelzen/what-i-did-this-year`）；**外链防拦截硬规范**：飞书妙搭等平台的外层 iframe 默认启用 `sandbox="allow-scripts allow-same-origin"`（**不含 `allow-popups`**），直接 `<a target="_blank">` 会被浏览器静默拦截！因此点击外链必须先尝试 `window.open(url, '_blank')`（勿传 `'noopener'` 特性串以免成功也返回 `null`），若返回 `null` 则**立刻自动复制 GitHub 地址并弹出清晰指引浮层**（含可一键复制的仓库链接与 `npx` 命令），彻底杜绝点击无反应；同时在导出台底部及终章导出画报（PNG/GIF）内保留同款开源落款。
- **路径 B（极速兜底）**：仅当用户只选了 1–2 个轻量源或只要最简预览时，才使用 `scripts/render_html.py`。

### 5.3 强制「美术总监自审迭代闭环」（绝不把 V1 草稿直接交给用户！）
**这是本 Skill 一次出精品的核心机制，绝对不可跳过！**
1. 起本地静态 HTTP 服务指向 `runs/<YEAR>/dist/`，使用当前环境**任意可用的浏览器控制工具**（内置 browser 工具、Playwright、Chrome DevTools MCP、Puppeteer 或已装的 `ego-browser` 等；若当前环境无任何自动化浏览器工具，则至少做严格代码与静态结构自审并明确提示用户在系统浏览器打开核验）分别在 **桌面端 `1440×900`** 与 **手机端 `390×844`（`3× DPR`）** 逐幕截屏，同时实测点击交互与**导出台单幕 PNG + 单幕动效 GIF（含手机竖版/电脑横版切换）预览**；
2. **用 `read_file` 亲眼逐张审视全部截图**，以挑剔的**美术总监视角**对照下方 **12 条一票否决红线** 写出坦诚自审报告 `runs/<YEAR>/critique-v1.md`（**强制至少揪出 3–5 处真实可优化的视觉/细节缺陷**）：
   - **红线 1（纯白 PPT 底必杀）**：Act 02–终章有任何一幕用了纯白/纯米白/死黑无图背景，或亮暗来回闪切？→ **立即返工铺满明朗实拍底图！**
   - **红线 2（同幕照片撞车必杀）**：除全屏单图凝视幕外，有幕次把同一张照片同时当浅景深底图又当前景封面/主卡图（“自己套自己”）？→ **立即替换为两张不同实拍！**
   - **红线 3（方框模板重复必杀）**：超过 2 幕长得像相似方框/黑边表格/静态数据卡？→ **立即重设计该幕视觉形态！**
   - **红线 4（丑陋占位图必杀）**：微博/朋友圈/飞书/B站出现黑圆单字头像（如黑底白字「A」「李」）或音乐幕出现纯色文字假封面？→ **立即换为用户真实实拍裁剪图或精致材质图形！**
   - **红线 5（四大原生平台降级必杀）**：飞书变成干瘪日志表、B站变成普通卡片、朋友圈不能随滚轮纵向刷屏、手机端飞书不能列表↔聊天切换？→ **立即按 `native-app-blueprints.md` 重做！**
   - **红线 6（滚动连贯感必杀）**：滚动只是生硬切幕、缺少滚动联动空间推进（粒子加速、快门裁切、纵向滑行、3D 抽拉）？→ **立即补足连贯动效！**
   - **红线 7（SpaceDesign 器物级工艺红线）**：借鉴 SpaceDesign 的翻页时钟、CD 盒、声波光球等幕次是否沦为扁平纯色简笔画，而不是金属折痕/玻璃折射/立体光影的器物级质感？→ **立即拉满光影与交互细节！**
   - **红线 8（分享页 1:1 忠实还原 + 非正文区固定开源入口与外链防拦截红线）**：导出台里的微信、微博、深夜时钟等单幕画报，是否与主滚动展示页长得两张皮（漏顶栏、漏配图、漏时间轴或乱加假封面）？终章页是否在**独立的非正文边缘区**（桌面右下角 / 手机最底部，与主体内容零重叠）醒目固定了开源同款铭牌（`https://github.com/modelzen/what-i-did-this-year` + `npx skills@latest add modelzen/what-i-did-this-year`），且点击外链在妙搭无 `allow-popups` 沙箱下会**自动复制并弹指引浮层**而非静默失效？导出台底部与终章分享画报是否也保留了同款落款？→ **任一缺失立即补齐！**
   - **红线 9（前景慢电影 GIF + 横竖版切换 + 手机飞书真机存图红线）**：导出台是否把多幕错拼成 1 个静态幻灯片 GIF？GIF 是否只靠背景图来回缩放闪动凑数，或总周期 `< 3.5s` 动得太快看不清文字/照片（必须控制在 `4.8s–6.0s` 慢节奏并与实时预览 1:1 同速）？是否醒目置顶单行「手机竖版（3:4 / 9:16）↔ 电脑横版（16:9）」并真双端重排？手机/飞书/微信端是否用真实 `data:image/...`（严禁仅给 `blob:` 下载链接导致手机点击无效/无法长按存相册！）并在导出后自动弹出无遮挡「全屏长按保存台」？→ **任一不达标立即返工！**
   - **红线 10（移动端适配红线）**：`390×844` 下任何横向溢出、底部裁切、手机右上角 `#bgmDock` 盖住文字？
   - **红线 11（细节工艺红线）**：3D 胶片有无斜线/竖缝？弹幕有无撞车或压住标题？热力图/地图标签是否清晰自解释？
   - **红线 12（运行零报错）**：控制台 `console.error` / `pageerror` 为 `0`，无破图，文案 `check_copy.py` 硬违规为 `0`。
3. **强制执行 V2 精修并复验**：把 `critique-v1.md` 揪出的问题**全部修净**，重跑构建，再次双端截屏并用 `read_file` 亲眼确认 **12 条红线全部归零**后，关闭临时浏览器任务空间，才进入 5.4 交付！

### 5.4 先交付本地预览，再询问是否发布到飞书妙搭（可选尾步）
1. **立即交付本地预览**：
   - 给出离线单文件 `runs/<YEAR>/dist/index.html` 路径与一个**可直接点开的本地预览地址**（并简述我们在自审闭环里自己发现并修掉了哪些细节）；
   - 提醒用户：滑到终章点击「**挑选篇章保存图片 / 动效 GIF**」，可醒目切换**手机竖版（3:4 / 9:16）**或**电脑横版（16:9）**，自由多选任意几幕，每一幕都 1:1 忠实还原展示页，可单独存成干净可修的实拍画报 PNG，或单独导出演出本幕真实前景交互特效的循环 GIF 动图（纯浏览器本地生成，零系统权限）。
2. **顺便询问是否发布到飞书妙搭（手机同步预览 & 分享链接）**：
   - 在同一条交付回复末尾问一句：
     > 「本地版已经自审打磨完可以直接预览啦！如果你想在**手机上同步点开看效果**、或者拿个链接之后发给朋友，要不要顺手帮你**发布到飞书妙搭**？（不用飞书的话，也可以选 GitHub Pages / Cloudflare Pages 等静态托管。）」
3. **若用户选择发布到飞书妙搭**：
   - 自动按需检查并经用户同意后引导安装官方 [`@larksuite/cli`](https://github.com/larksuite/cli)（`npm install -g @larksuite/cli@latest` + `lark-cli config init` + `lark-cli auth login --domain apps`，可选配套 Skills：`npx skills@latest add larksuite/cli`）；
   - 将照片按新应用隔离存储规则重新上传为妙搭托管资源 URL（严禁跨 `app_id` 复用旧应用存储链接！主 HTML 控在 `~1–2 MB`），推代码、触发 `+release-create` 并轮询至 `status: "finished"`；
   - **线上真域复测（不可省略）**：发布完成后在真实妙搭运行域下核验图片 100% 无跨域污染（`safeTrue` 全绿）及模拟手机飞书 UA 下导出台真实 `data:image/...` 全屏保存台与慢节奏 GIF 生成正常；
   - 交付妙搭链接并**明确提醒**：
     > 「妙搭链接已生成，现在你可以直接在电脑和手机里点开看效果！**觉得 OK 的话，可以在妙搭页面里自己设置为「互联网可见」再分享出去；如果哪里还不满意，直接告诉我继续改！**」
