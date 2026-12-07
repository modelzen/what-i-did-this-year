# 今年干了啥 · `what-i-did-this-year`

<p align="center">
  <strong>把你散落在各处的真实一年，编排成一部电影级滚动互动长卷 HTML</strong><br/>
  <sub>桌面宽屏 + 手机原生双端体验 · 全篇章高清 PNG & 慢节奏动效 GIF 本地导出 · 零默认采集源、零云端上传</sub>
</p>

<p align="center">
  <a href="https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf"><strong>🎬 在线效果示例（Live Demo）</strong></a> ·
  <a href="./README_EN.md">English</a> ·
  <a href="#快速安装与使用">快速安装</a> ·
  <a href="#工作流程与数据采集方式">工作流与依赖</a> ·
  <a href="#最终会生成一个什么样的作品">成品长什么样</a> ·
  <a href="#隐私边界风险提示与免责声明">风险与免责声明</a>
</p>

---

**`what-i-did-this-year`** 是一个面向 AI Coding Agent（Claude Code、Codex、Antigravity、Cursor、OpenCode 等）的开源 Agent Skill。

单个 App 的年度报告只能看到你在那一个平台里的碎片；而你真实的一年，是白天在飞书里开会、晚上和 AI 写代码、周末飞去另一座城拍照、半夜边刷 B 站边推下最后一次提交。这个 Skill 会把你**主动勾选**的多渠道生活切片融合成一条跨源时间线，由 Agent 定制编排成一部**离线单文件电影级互动网页 HTML**。

> **在线效果示例**：👉 [点击体验完整成品示例（2026 年度互动长卷）](https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf)（支持电脑宽屏与手机端直接滚动体验，滑到终章可打开全篇章 PNG / 动效 GIF 导出台）

---

## 快速安装与使用

```bash
# 使用 skills CLI 一键安装（推荐）
npx skills@latest add modelzen/what-i-did-this-year

# 全局安装（所有项目可用）
npx skills@latest add modelzen/what-i-did-this-year -g

# 或手动克隆到你的 Agent Skill 目录
git clone https://github.com/modelzen/what-i-did-this-year.git ~/.agents/skills/what-i-did-this-year
```

安装完成后，打开你的 AI Agent 直接说：

```text
用 what-i-did-this-year 帮我看看我今年干了啥
```

> 也可搭配 [Vonvon Bot](https://github.com/modelzen/vonvon-bot) 直接在飞书里调用本机 Agent 生成与预览。

---

## 工作流程与数据采集方式

### 1. 整体 5 阶段工作流

```text
Stage 1 选源与按需体检   ── 只问目标年份 + 勾选要纳入的数据源（无默认源，空选直接停止）
                            运行 check_env.py 仅检查你勾选的来源，透明列出所需工具、风险与截图替代法
Stage 2 采集与跨源侦探   ── 按所选源只读采集，写入本机 runs/<YEAR>/raw/*.jsonl
                            运行 fuse_timeline.py 合成时空事件流、足迹聚类、365 天热力图，并回溯全年最忙日与最晚未睡现场
Stage 3 自由补充切口     ── 展示摸底摘要，让你塞入数据之外的线下故事、精选照片/视频，以及要隐藏的内容
Stage 4 策划与去 AI 味   ── 运行 inspiration_hub.py 生成可视化灵感拼板，确认分幕大纲与脱敏清单，跑通 check_copy.py 零硬违规
Stage 5 双轮自审与交付   ── 产出 V1 定制 HTML → 桌面 1440×900 & 手机 390×844 双端截屏过 12 条审美红线 → 精修 V2 复验交付
```

### 2. 支持采集哪些数据源、靠什么工具/依赖？

**所有数据源均为按需自选，不勾就不碰。** 任何需要额外安装 CLI 或开启系统权限的项，Agent 都会**先讲清用途与风险、等你同意后再动手，绝不静默安装**。

| 数据源 | 采集方式与所需工具 / 依赖 | 缺失时如何安装（按需） | 零风险 / 零安装替代法 |
| :--- | :--- | :--- | :--- |
| **Apple 照片与视频**（`photos`） | 内置 `scripts/collect_local.py`（通过 macOS `osascript` 或本机只读 `Photos.sqlite` 先扫元数据，选定 15–28 张高光图后才导出） | 无需装软件，首次在弹窗点允许 | 不选，或直接把 15–28 张精选照片拖给 Agent |
| **AI Agent 本地记录**（`ai_agents`） | 内置 `scripts/collect_local.py` 只读扫描 Claude Code / Codex / Antigravity / Cursor / WorkBuddy 本地会话目录（自动过滤密钥） | 零外部依赖 | 不选，或直接发统计截图 / 口述常用工具 |
| **Apple Notes 备忘录**（`notes`） | 内置 `scripts/collect_local.py` 本机只读（自动跳过上锁笔记与疑似密码/证件夹） | 无需装软件，首次在弹窗点允许 | 不选，或复制几篇想展示的文字给 Agent |
| **浏览器历史**（`browser`） | 内置 `scripts/collect_local.py` 复制 Chrome / Arc / Edge / Brave / Safari SQLite 副本后只读统计域占比与高峰时段 | 零外部依赖（Safari 需完全磁盘访问，未授权自动跳过） | 直接不选即可 |
| **GitHub**（`github`） | 内置 `scripts/collect_local.py` 调用官方 GitHub CLI（`gh`）做只读 GraphQL 查询 | `brew install gh`（Win：`winget install GitHub.cli`）→ `gh auth login` | 不选，或直接发 GitHub 主页热力图截图 + 代表仓库名 |
| **飞书**（`feishu`） | 调用官方飞书 CLI [`@larksuite/cli`](https://github.com/larksuite/cli)（`lark-cli`）做只读拉取（日历、文档、会议、任务等脱敏摘要） | `npm install -g @larksuite/cli@latest` → `lark-cli config init` → `lark-cli auth login --recommend`（可选装 Skills：`npx skills@latest add larksuite/cli`） | 不选，或直接把今年关键项目清单、飞书截图或复盘要点发给 Agent |
| **微信与朋友圈**（`wechat`） | **默认推荐直接截图喂料，无需任何工具！**<br>进阶自愿可选：第三方 Skill [`yichen-wechat-local-vault`](https://github.com/mcncarl/yichen-skills) 本地只读解析 | 默认不装；进阶用户知悉风险后自愿手动安装：`npx skills@latest add mcncarl/yichen-skills --skill yichen-wechat-local-vault` | ⭐ **默认推荐**：直接把想展示的朋友圈长截图 / 单条截图或复制的文案发给 Agent |
| **iPhone 健康**（`apple_health`） | 内置 `scripts/collect_local.py` 流式离线解析 iPhone 官方「健康」App 导出的 `export.zip` | 零外部依赖（AirDrop 传到电脑即可） | 不选，或直接发健康 App 年度总结截图 |
| **微博 / B 站 / 豆瓣 / 微信读书 / 网易云** | 使用你当前 Agent 环境**已有的任意浏览器控制工具**（内置 browser、Playwright、Chrome DevTools MCP、Puppeteer 等，不绑死特定浏览器）在已登录页面**纯只读**提取 | 无需额外强装特定浏览器 | ⭐ **零依赖万能法**：直接发各 App 年度报告截图、红心歌单/收藏夹/主页长截图或复制文字给 Agent |
| **YouTube**（`youtube`） | 优先导入 Google Takeout 官方导出的 `watch-history.json`，或用已有已登录浏览器只读提取 | 无需装软件 | 不选，或发观看记录 / 订阅截图 |
| **线下自由补充**（`manual`） | Stage 3 直接在对话里补充照片、短视频、旅行与年度转折点 | 零依赖 | — |
| **可选工具：`ffmpeg`** | 仅用于额外合成 `9:16` 年度快剪 MP4；**生成互动网页与 PNG/GIF 导出台完全不需要** | `brew install ffmpeg` | 不装完全不影响主流程，自动跳过 MP4 |

> **一句话原则：觉得某个源有风险或不方便，直接不选就行；或者用截图、复制粘贴、官方导出文件直接喂给 Agent，同样能做出高质量分幕。**

---

## 最终会生成一个什么样的作品？

收集齐你选中的数据源后，Agent 不会给你吐一份呆板的 Markdown 报表或白底 PPT 卡片，而是按 **V1 定制 → 12 条审美红线双端截屏挑刺 → V2 精修** 闭环，交付三样东西：

1. **一部离线单文件电影级互动长卷 HTML（`runs/<YEAR>/dist/index.html`）**
   - **单舞台阻尼连续滚动**：桌面宽屏（双栏影院构图）与手机端（原生 App 体验）各自独立适配，不是硬缩页面；
   - **全幕次实拍浅景深电影河流**：Act 01 为零照片深色生成式粒子极光开屏，Act 02 至终章每一幕铺满一张互不重复、与前景不撞车的高光实拍浅景深底图，伴随默认静音的无噪 Web Audio 环境配乐；
   - **按你勾选的数据动态编排高还原互动分幕**（缺哪个源自动跳过，绝不硬凑空壳）：
     - **四大原生平台像素还原**：双端原生飞书窗口（桌面三栏 ↔ 手机列表/聊天真切换）、B 站弹幕影院（天空区防碰撞弹幕 + 一键三连 + 365 天高能进度条）、浅色原生微信朋友圈垂直刷屏、浅色原生微博动态流（全实拍头像）；
     - **跨库定制器物与空间动效**：深空 3D 程序化光照 AI 星球、3D 连续 S 形零接缝胶卷、Hi-Fi 金属唱机、机械怀表 + 凌晨跨源侦探时间轴、52×7 真实 GitHub 贡献绿格热力图、2K 快门凝视幕、离线交互足迹矢量地图等；
   - **去 AI 味人话文案**：强制通过 `scripts/check_copy.py` 质检，把冰冷指标改写成有画面、有生活反差的个人纪录片旁白。
2. **终章内置「全篇章独立动静导出台」（纯浏览器 Canvas 2D，零系统权限）**
   - 自由多选任意几幕，顶部醒目切换 **手机竖版（3:4 / 9:16）↔ 电脑横版（16:9）** 并同步真双端重排，1:1 复刻主舞台真实数据与配图；
   - **一幕一高清 PNG + 一幕一前景动效 GIF**：内置零依赖纯 JS GIF89a 编码器，背景稳重静止、前景按 **`4.8s–6.0s` 慢电影节奏**（与预览同速）演出该幕专属交互动效；
   - **手机 / 飞书 / 微信真机存图友好**：全量输出真实 `data:image/...` Base64 图片源，手机端导出后自动弹出无遮挡全屏保存台，长按即可直接存进相册（支持逐张翻页、一键复制图片与系统分享）。
3. **可选云端分享发布**
   - 先交付本地离线成品预览；你确认满意后，可选将照片托管并一键发布到 **飞书妙搭**（或 GitHub Pages / Cloudflare Pages 等静态托管）拿到手机可点开的分享链接，或用本机 `ffmpeg` 附赠一条 9:16 竖屏年度快剪 MP4。

👉 直接点开体验真实生成成品：[2026 年度互动长卷 Live Demo](https://my.feishu.cn/page/XfPEm0rpSdoZTHa1zOsc3qsDnEf)

---

## 隐私边界、风险提示与免责声明

- **本地优先、零默认采集**：本 Skill 没有任何默认数据源；所有采集到的原始片段、照片与生成成品均仅保存在你自己的电脑 `runs/<YEAR>/` 目录内，Skill 本身不会向任何远程服务器上报你的个人数据（仅 `inspiration_hub.py` 会按需拉取 SpaceDesign 公开设计目录，断网自动回退本地离线索引）。默认排除支付宝与银行/支付明细。
- **第三方工具与本地解库风险**：
  - 官方 CLI（如 `gh`、`@larksuite/cli`）需要你本人完成 OAuth 登录授权；已登录浏览器采集仅作只读浏览，严禁输入或索要明文密码。
  - 微信本地数据库解密类第三方工具（如 `yichen-wechat-local-vault`）涉及读取本机加密库与较高系统权限，存在一定的隐私暴露、平台风控及微信客户端版本兼容风险。**本 Skill 默认推荐零风险的截图/复制导入方式，绝不静默安装任何解密工具。**
- **公开发布前的脱敏复核**：尽管流程内置了脱敏清单与隐私过滤，但若你选择将生成的 HTML 发布到飞书妙搭、GitHub Pages 等公开网络，请在设置为公开可见前**务必自行完整通读一遍页面与导出图片**，确认不含同事/亲友真实隐私、精确住址或工作机密。
- **免责声明（Disclaimer）**：本仓库以 [MIT License](./LICENSE) 按「现状（AS IS）」开源提供。是否选择某一数据源、是否安装或授权任何第三方 CLI / Skill / 浏览器工具、以及是否公开分享最终生成的页面，均由用户自行评估并承担全部责任；作者与贡献者不对因使用第三方工具、账号风控或个人数据外泄所产生的任何直接或间接后果承担责任。

---

## 仓库结构与快速自检

```text
what-i-did-this-year/
├── SKILL.md                            # Skill 主入口与 5 阶段协议（v3.2）
├── README.md / README_EN.md            # 中英双语说明
├── LICENSE / NOTICE.md                 # MIT 协议与第三方灵感索引署名
├── references/                         # 数据源、数据协议、去 AI 味、四大原生蓝图、电影工艺、导出台规范
├── scripts/                            # 7 个纯 Python 3 标准库脚本（体检/采集/融合/灵感/质检/媒体/兜底渲染）
└── examples/demo-story.json            # 虚构角色端到端验证样例（无任何真实个人信息）
```

纯 Python 3 标准库即可运行基础验证：

```bash
python3 scripts/check_copy.py --story examples/demo-story.json --text
python3 scripts/render_html.py --story examples/demo-story.json --out /tmp/demo-year.html
```
