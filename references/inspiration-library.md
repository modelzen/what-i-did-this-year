# 动态灵感引擎与跨库融合架构（SpaceDesign Hub v3.0）

> 核心目标：**告别「全站套死一个方框模板」和「让用户看纯文字盲选风格」，用固定连贯的「全幕次用户实拍浅景深电影底盘」托住整部片子，再从 [SpaceDesign](https://spacedesign.art/) 四大公开素材库跨库跨幕混搭各色惊艳元素、器物质感与交互代码！**

---

## 一、三层创作架构（固定电影底盘 × 四大原生招牌 × 跨库跨幕自由混搭）

### 固定底盘（所有版本共享的连贯基因，绝不破戒！）
- **单舞台阻尼滚动引擎**（`#cinemaStage` + `#scrollTrack` + `damp`）+ 真正的滚动联动空间转场；
- **Act 01**：零照片的深邃生成式艺术画布（严禁纯白/纯米白底）；
- **Act 02 至终章每一幕**：**必须铺一张各不相同、清晰可辨的用户实拍浅景深底图**（`blur(2.5–4.5px) brightness(0.76–0.84)`），幕与幕之间直接由一张实拍景深溶解进下一张，彻底杜绝亮白↔暗黑闪切的 PPT 割裂感！

### Tier 1 · 四大原生平台高还原招牌（默认沿用，像素级对齐 [native-app-blueprints.md](./native-app-blueprints.md)）
用户勾选了以下 4 个源时，默认以**浅色原生客户端窗口**悬浮在用户实拍浅景深底图上，**严禁偷懒降级为纯文字表格或用黑圆单字当头像**：
1. **飞书（`feishu`）** → 双端原生飞书窗口（桌面 `4:3` 三栏飞书蓝 `#3370FF` + 实拍头像 ↔ 手机消息列表/4 Tab 与聊天详情真切换）
2. **B站（`bilibili`）** → B 站弹幕播放器影院（安全天空区防碰撞弹幕 `+1` + 一键三连 + 365 天高能进度条 + 自解释片单胶囊）
3. **微信朋友圈（`wechat`）** → 浅色原生微信朋友圈真实纵向连续刷屏流（`translate3d` 随滚动刷屏 + 实拍头像 + 九宫格灯箱）
4. **微博（`weibo`）** → 浅色原生微博动态卡片流（实拍头像 + 微博橙话题胶囊 + 配图灯箱）

### Tier 2 · 可选参考素材之一（精简 3 项，可留可换）
以下 3 个定制方案只是灵感池里的参考候选之一，与 SpaceDesign 备选平权并列：
- **照片集（`photos`）**：3D 连续 S 形零接缝抽拉胶卷 **vs** `暗房胶片相机` / `Leica 徕卡光学画廊` / `A24 宽银幕影廊` / `motion-card-split` 扇形展卡
- **代码 / 创作（`github`）**：极客终端 + 52×7 绿格热力图 **vs** `Resend 黑曜石` / `Vercel 极简几何` / `Teenage 瑞士工程参数表` + `motion-number-roll`
- **旅行足迹（`geo_stops`）**：离线交互矢量地图（告别廉价 AI 蓝黑，省份可点亮出实拍），视觉风格随 SpaceDesign 变幻（`Flighty 航空雷达` / `Monocle 暖陶纸媒` / `Apple 地图浅色抽屉` / `AllTrails 等高线`）

### Tier 3 · 强推跨库创新区（每幕不同玩法，绝不照抄旧套路！）
- **开屏 Hero**：深色生成式光影/星尘/流体波纹 + `motion-blur-text` / `motion-shiny-text` / `motion-liquid-glass-orb`；
- **音乐幕（`netease`）**：告别固定旧转盘！每次从 SpaceDesign 汲取新载体（`SwiftUI CD Flip` 3D 唱片盒翻转、Braun SK 4 唱机、磁带随身听、`Spotify` / `Semi` / `ElevenLabs` 柔光声波 + 真实实拍或精致唱片封面，绝不用纯色文字假方块！）；
- **AI 搭档幕（`ai_agents`）**：不绑死旧星轨！跨库混搭 `motion-voice-orb` 声波光球、`motion-card-flip-3d` 3D 翻卡、`Nothing` 点阵面板、`Teenage` 硬件拨盘 + 真实矢量品牌 Logo；
- **深夜最晚未睡 / 节律幕（`midnight`）**：保留跨源时间戳侦探灵魂，不绑死怀表！改抽 `mdclock-flip-app` 机械翻页时钟、瑞士国铁 58.5s+1.5s 站台钟（日刊 VOL.05）、`moonlitt-lunar-app` 子夜月相天文星图或夜航遥测仪表；
- **终章与全篇章动静导出台（重点强推！）**：终章主卡随风格从 6 大实体原型择一打造，核心内嵌**「一幕一张全出血实拍 PNG + 一幕一个自带本幕交互动效的独立循环 GIF」**多选导出台（详见 [html-and-share.md](./html-and-share.md)）。

---

## 二、SpaceDesign 四大素材库地图（`https://spacedesign.art`）

| 素材库 | 在线入口 | 体量 | 在本 Skill 中的用法（跨幕融合！） |
| :--- | :--- | :--- | :--- |
| **1. 风格库 (`styles`)** | [spacedesign.art/styles](https://spacedesign.art/styles) | 69 套 | 提取**不同幕的器物质感、配色点睛、排版比例与交互结构**（如音乐用 `Semi`/`Spotify`，深夜用 `mdclock`/`moonlitt`，代码用 `Resend`/`Teenage`，旅行用 `Flighty`/`Monocle`）——**绝不是挑 1 套把 12 幕全刷成纯白方框！** |
| **2. 元素库 (`elements`)** | [spacedesign.art/elements](https://spacedesign.art/elements) | 92 条 | 直接通过 `--mode inspect` 拿到经过验证的 **`guide` 工艺细则 + 现成 CSS/HTML `snippet` 代码**（如 `motion-card-flip-3d`、`motion-card-split`、`motion-voice-orb`、`motion-liquid-glass-orb`、`motion-number-roll`、`motion-spotlight-card`、`motion-aurora-border`、`motion-confetti-burst`）并改写进不同幕 |
| **3. 灵感库 (`inspirations`)** | [spacedesign.art/inspiration](https://spacedesign.art/inspiration) | 738 条 | 打破常规页面思维的高级交互与 3D/动效火花（如 `SwiftUI CD Flip`、`Crate-Digging Vinyl App`、`Scattered Photo Gallery`） |
| **4. Skill 库 + 日刊** | [spacedesign.art/skill](https://spacedesign.art/skill) / [daily](https://spacedesign.art/daily) | 50 条 + 5 期 | 反 AI 味与物理动效准则（`scroll-craft`、`animate`、`antislop-ui`）+ 瑞士国铁钟 / Braun SK 4 等经典工业美学故事 |

> **联网与离线双保险**：`scripts/inspiration_hub.py` 优先在线拉取最新数据并缓存 24h，无外网时无缝回落内置快照 `references/spacedesign-index.json`。

---

## 三、工具实操：视觉拼板先行，绝不让用户纯文字盲猜！

```bash
# 1. 自动生成跨库混搭灵感包 + 真实视觉拼板 JPG（Agent 必用 read_file 亲眼看图！）
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode moodboard \
  --sources photos,feishu,bilibili,wechat,weibo,netease,ai_agents,github \
  --visual-sheet runs/<YEAR>/moodboard-sheet.html

# 2. 用户对某一幕提出具体脑洞时，跨四大库中英双语寻宝：
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode search --query "音乐 CD 翻转 声波" --limit 8

# 3. 提取选中风格/元素的完整 agentText、guide 与现成 CSS/HTML snippet 代码：
python3 <SKILL_DIR>/scripts/inspiration_hub.py \
  --mode inspect --lib elements --slug motion-card-flip-3d
```

---

## 四、「挑好去坏」策展法则与跨幕融合护栏

1. **绝不拿纯文字让用户盲猜风格**：Agent 应亲眼审视 `moodboard-sheet.html`，主动给出跨库融合好的分幕策划（若有视觉方向想让用户看，给真实图片或实景预览链接，绝不丢 3 段抽象文字逼用户瞎选！）。
2. **先甄选、不盲用**：脚本随机模式已过滤 B 端后台/外卖/打车/电商模板；Agent 拿到灵感后仍需二次把关——它契合私人年度故事吗？浮在用户实拍浅景深底图上高级吗？纯前端离线能丝滑做出来吗？
3. **器物级工艺上限（把 SpaceDesign 灵感做惊艳，而不是做简笔画！）**：借鉴 SpaceDesign 的翻页时钟、CD 盒、液态玻璃球、瑞士硬件面板或月相仪时，必须花心思打磨**实体材质层次**（金属倒角、立体折痕、真实高光、细腻阴影、平滑物理动效），绝不用两块纯色矩形凑数；若用户希望某一幕冲更极致的大招创意，鼓励多聊一轮点对点用 `--mode search` 找大招方案拉满！
4. **跨幕融合 ≠ 毫无章法的大杂烩**：**统一感由「全幕次用户实拍浅景深暗景电影底盘 + 统一的字体排版层级 + 丝滑的连续滚动节奏」稳稳托住**（且同幕背景与前景主图严格错开不重复），而**新鲜感由「每一幕前景器物与 SpaceDesign 交互元素各不相同」来制造**——既连贯如电影，又每幕都有惊喜！
5. **100% 离线自包含承诺**：SpaceDesign 仅用于创作期提取配色、交互结构与代码模式，最终输出的 `runs/<YEAR>/dist/index.html` **严禁热链 `media.spacedesign.art` 外部图片**。
