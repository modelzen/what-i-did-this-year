# 今年干了啥 · `what-i-did-this-year`

<p align="center">
  <strong>把你散落在各处的真实一年，编排成一部电影级滚动互动长卷 HTML</strong><br/>
  <sub>支持桌面宽屏 + 手机原生双端体验 · 全篇章高清 PNG & 慢节奏前景动效 GIF 纯本地导出 · 零默认采集源、零数据上传</sub>
</p>

<p align="center">
  <a href="./README_EN.md">English</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#支持的数据源全部按需自选">支持的数据源</a> ·
  <a href="#核心工艺与特色">核心工艺与特色</a> ·
  <a href="#5-阶段协作流程">工作流</a> ·
  <a href="./SKILL.md">完整 Skill 规范 (v3.2)</a>
</p>

---

**`what-i-did-this-year`** 是一个面向 AI Coding Agent（Claude Code、Codex、Antigravity、Cursor、OpenCode 等）的开源 Agent Skill。

大多数 App 的年度报告只看得见你在单个平台里的碎片；而你真实的一年，是白天在飞书里开会、晚上和 AI 写代码、周末飞去另一座城拍照、凌晨三点边看 B 站边敲下最后一次 `git push`。

这个 Skill 会先让你**显式勾选**想纳入的渠道，把照片、AI 对话记录、代码提交、飞书、浏览器历史、备忘录、社交动态与影音足迹融合成一条跨源时间线，再由 Agent 为你量身编排一部**离线单文件电影级互动网页 HTML**，并附带**全篇章独立 PNG / 动效 GIF 导出台**（手机与电脑都能直接存图分享）。

---

## 快速安装

### 方式一：使用 `skills` CLI 一键安装（推荐）

```bash
npx skills@latest add modelzen/what-i-did-this-year
```

按需指定全局安装或特定 Agent：

```bash
# 全局安装，所有项目可用
npx skills@latest add modelzen/what-i-did-this-year -g

# 仅安装到指定客户端（如 claude-code / codex / cursor）
npx skills@latest add modelzen/what-i-did-this-year -a claude-code
```

### 方式二：手动克隆到 Skill 目录

```bash
# 通用 .agents 目录（Antigravity / Codex / 多客户端通用）
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.agents/skills/what-i-did-this-year

# 或 Claude Code
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.claude/skills/what-i-did-this-year
```

> 也支持搭配 [Vonvon Bot](https://github.com/modelzen/vonvon-bot) 直接在飞书里调用本机 Agent 生成并预览。

---

## 怎么用

安装完成后，在任意工作目录打开你的 AI Agent，直接说一句：

```text
用 what-i-did-this-year 帮我看看我今年干了啥
```

或者指定年份：

```text
帮我做一份 2026 年的「今年干了啥」年度互动长卷
```

Agent 会立刻进入 **Stage 1**，只问你一件事：**目标年份 + 要采集哪些数据源**，绝不啰嗦，也不做任何默认采集。

---

## 核心工艺与特色（v3.2）

- **零默认采集 + 隐私边界透明**
  - **没有任何默认采集源**，空选直接停止；所有数据默认仅在本机 `runs/<YEAR>/` 处理，不上传任何第三方服务器。
  - 安装任何依赖或读取本地数据库前，先透明说明风险与零风险截图替代方案（如微信默认推荐直接发朋友圈截图，不强推解库工具）；默认排除支付宝与银行/支付账单。
- **固定电影级连续滚动底盘（彻底告别 PPT 翻页感）**
  - 单舞台阻尼滚动引擎（`#cinemaStage` + `damp`），将自然上下滑动映射为连贯镜头推进。
  - **Act 01** 为零照片深色生成式粒子极光开屏；**Act 02 至终章**每一幕铺满各不相同的清晰用户实拍浅景深底图，且严格保证**同幕背景图与前景主图不撞车**。
  - 默认静音的无噪 Web Audio 环境配乐（手机端固定最右上角安全区，关闭采用纯指数衰减零爆音）。
- **四大原生平台像素级高还原 + 跨库自由混搭**
  - **Tier 1 四大招牌原生蓝图**：飞书（桌面 4:3 三栏 ↔ 手机消息列表/聊天真切换）、B 站弹幕影院（安全天空区防碰撞弹幕 + 一键三连 + 365 天高能进度条）、浅色原生微信朋友圈垂直刷屏、浅色原生微博动态流——一律使用真实实拍头像，拒绝黑圆单字占位图。
  - **跨库灵感混搭**：内置 [SpaceDesign](https://spacedesign.art) 实时 + 离线灵感引擎（`scripts/inspiration_hub.py`）与可视化拼板，支持程序化 3D 星球、3D 连续 S 形零接缝胶卷、Hi-Fi 唱机、机械怀表、52×7 GitHub 绿格热力图、2K 快门凝视幕、离线暖陶交互矢量地图等多样视觉语法。
- **去 AI 味双闸门 + 强制「美术总监 V1 → 挑刺 → V2」自审闭环**
  - 所有中文文案在渲染前必须通过 `scripts/check_copy.py` 机器质检（0 硬违规），拒绝报菜名、伪文艺鸡汤与编造事实。
  - 交付前强制在桌面 `1440×900` 与手机 `390×844`（`3× DPR`）双端截屏自审，按 12 条审美红线输出 `critique-v1.md` 并修净至 V2 复验通过。
- **终章「全篇章独立动静导出台」（纯浏览器 Canvas 2D，零系统权限）**
  - 自由多选任意篇章，顶部一键切换 **手机竖版（3:4 / 9:16）↔ 电脑横版（16:9）** 并同步真双端重排。
  - **一幕一图 + 一幕一前景动效 GIF**：1:1 复刻主舞台同源真实数据与配图；内置纯 JS 零依赖 GIF89a 编码器（Median-Cut 255 色板 + Bayer 抖动 + 差分透明包围盒 LZW），背景稳重静止、前景按 **`4.8s–6.0s` 慢电影节奏**（与预览 1:1 同速）演出该幕专属交互动效。
  - **移动端 / 飞书 / 微信真机存图适配**：导出图全量输出真实 `data:image/...` Base64 大图，手机端自动弹出无遮挡「全屏长按保存台」（支持逐张翻页、一键复制图片、系统浏览器原生分享），并兼容飞书妙搭独立发布与零 Canvas 跨域导出。

---

## 支持的数据源（全部按需自选）

| 类别 | 可选数据源 |
| :--- | :--- |
| **本机直连** | Apple 照片与视频（Photos.app）、AI Agent 本地会话（Claude Code / Codex / Antigravity / Cursor / WorkBuddy）、Apple Notes 备忘录、浏览器历史（Chrome / Arc / Edge / Brave / Safari）、微信聊天与朋友圈（优先推荐零风险截图） |
| **协作与代码** | 飞书（消息 / 文档 / 日历 / 会议 / OKR / 任务）、GitHub |
| **社交与文娱** | 微博、豆瓣、B 站、YouTube、微信读书、网易云音乐 |
| **运动与健康** | iPhone 健康（Apple Health 导出） |
| **线下补充** | 任意手动补充的照片、视频片段、文字故事与年度转折点 |

---

## 5 阶段协作流程

```text
Stage 1: 极简选源与按需就绪      ── 仅问年份 + 勾选数据源，透明告知依赖与零风险替代法
Stage 2: 模块化采集与跨源侦探    ── 统一时空融合 events.jsonl + 峰值日 / 凌晨最晚跨源溯源
Stage 3: 自由补充切口            ── 汇报摸底线索，塞入数据之外的线下故事、照片与隐藏项
Stage 4: 跨库灵感策划与去味质检  ── 生成可视化灵感拼板 + 确认分幕大纲与脱敏清单 + check_copy.py 归零
Stage 5: V1 渲染 → 自审修 V2     ── 双端截屏过 12 条审美红线 → 交付本地离线 HTML & 可选云端发布
```

---

## 仓库结构

```text
what-i-did-this-year/
├── SKILL.md                            # Skill 主入口与 5 阶段协议（v3.2）
├── README.md                           # 中文说明
├── README_EN.md                        # English README
├── LICENSE                             # MIT License
├── NOTICE.md                           # 第三方灵感索引署名说明
├── references/
│   ├── data-sources.md                 # 13+ 数据源按需体检、风控告知与采集手册
│   ├── schema-and-fusion.md            # events.jsonl 与 story.json 统一数据契约
│   ├── editorial-and-deai.md           # 减法编剧、跨源侦探与去 AI 味红线
│   ├── native-app-blueprints.md        # Tier 1 四大原生平台像素级高还原蓝图
│   ├── inspiration-library.md          # SpaceDesign 四大库跨幕融合规范
│   ├── cinema-craft-playbook.md        # 连续电影底盘工艺与 8 条实战避坑清单
│   ├── html-and-share.md               # 单舞台引擎、全篇章慢节奏 GIF 与移动端存图规范
│   └── spacedesign-index.json          # SpaceDesign 公开索引离线回退快照
├── scripts/
│   ├── check_env.py                    # 仅针对已选源做最小依赖体检
│   ├── collect_local.py                # 模块化本地采集与精选照片导出
│   ├── fuse_timeline.py                # 时空融合、城市聚类、365 天热力图与语感采样
│   ├── inspiration_hub.py              # SpaceDesign 实时 + 离线灵感检索与可视化拼板生成
│   ├── check_copy.py                   # 去 AI 味与硬禁令机器质检器
│   ├── optimize_media.py               # 媒体压缩优化与可选 9:16 竖屏年度快剪合成
│   └── render_html.py                  # 轻量兜底 HTML 渲染器
└── examples/
    └── demo-story.json                 # 虚构角色端到端验证样例（无真实个人信息）
```

---

## 本地快速自检脚本

无需任何第三方 Python 包（纯 Python 3 标准库即可运行基础链路）：

```bash
# 1. 验证示例故事文案通过去 AI 味机器质检
python3 scripts/check_copy.py --story examples/demo-story.json --text

# 2. 用示例数据试跑兜底 HTML 渲染器
python3 scripts/render_html.py --story examples/demo-story.json --out /tmp/demo-year.html
```

---

## 开源协议与致谢

- 本仓库代码与规范文档基于 [MIT License](./LICENSE) 开源。
- 灵感检索模块对接并离线缓存了 [SpaceDesign](https://spacedesign.art) 的公开设计索引，详见 [NOTICE.md](./NOTICE.md)。
