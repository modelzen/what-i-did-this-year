# 统一时空事件流与渲染数据协议（Schema & Fusion）

## 1. 原始采集事件流：`runs/<YEAR>/raw/<source>.jsonl`

每个 Collector 产出的每一行是一个 JSON 对象，遵守以下最小公共字段：

```json
{
  "id": "photos:ABC123",
  "source": "photos",
  "category": "media",
  "timestamp": "2026-03-14T22:41:00+08:00",
  "date": "2026-03-14",
  "hour": 22,
  "title": "IMG_4821.HEIC",
  "summary": "收藏照片 · 宽 4032 × 高 3024",
  "location": {
    "lat": 30.5728,
    "lon": 104.0668,
    "name": "成都"
  },
  "metrics": {
    "favorite": true,
    "media_type": "photo"
  },
  "tags": ["travel"],
  "raw_ref": "ABC123",
  "privacy": "normal"
}
```

字段说明：
- `source`：`photos` | `ai_agents` | `notes` | `browser` | `github` | `feishu` | `wechat` | `weibo` | `apple_health` | `douban` | `bilibili` | `youtube` | `weread` | `netease` | `manual`
- `category`：`media` | `work` | `code` | `ai` | `life` | `travel` | `reading` | `watch` | `music` | `health` | `thought`
- `location`：可选，无地理坐标时为 `null`。
- `privacy`：`normal`（可用于公开版）| `sensitive`（仅用于内部线索或珍藏版，禁止进公开版）。

---

## 2. 融合阶段产物：`runs/<YEAR>/fused/`

由 `fuse_timeline.py` 自动生成：
1. `events.jsonl`：全源合并并按 `timestamp` 升序排列。
2. `stats.json`：按来源计数、按月分布、深夜活跃统计、高频主题词与各源聚合指标（健康步数、GitHub 总提交、AI 对话轮数等）。
3. `geo_stops.json`：按时间聚合的地理停留点序列（自动过滤原地抖动，保留跨城或关键停留节点，含 `start_date`、`end_date`、`lat`、`lon`、`name`、`photo_count`）。
4. `daily_heatmap.json`：全年 365/366 天数组，每天含 `{ "date": "2026-01-01", "score": 0..4, "counts": { ... }, "highlight": "" }`。
5. `voice_samples.md`：抽取 20–30 条来自本人备忘录、朋友圈、AI 提问的短句样本，用于反推语感基线。

---

## 3. 最终故事配置：`runs/<YEAR>/story.json`

由 Agent 在 Stage 4 完成时空编排、经用户确认大纲并通过 `check_copy.py` 验收后落盘，直接驱动 `optimize_media.py` 与 `render_html.py`。

```json
{
  "meta": {
    "year": 2026,
    "author": "林默",
    "edition": "public",
    "generated_at": "2026-12-03",
    "sources_used": ["photos", "ai_agents", "github", "feishu", "notes", "browser", "apple_health"]
  },
  "hero": {
    "eyebrow": "2026 · ARCHIVE NO.01",
    "title": "写完五千行代码那周，我跑去吃了一顿生腌",
    "subtitle": "六座城，两万四千张底片，和凌晨两点的终端光标。",
    "cover_media": "cover.jpg",
    "video_loop": null,
    "highlights": [
      { "value": "6", "unit": "座城", "label": "跨城停留" },
      { "value": "1,482", "unit": "次", "label": "代码与 AI 协作" },
      { "value": "2,140", "unit": "km", "label": "年度步行" }
    ]
  },
  "home_base": {
    "name": "深圳",
    "lat": 22.5431,
    "lon": 114.0579
  },
  "chapters": [
    {
      "id": "ch-01",
      "index": "01",
      "month_label": "01 — 02 月",
      "date_anchor": "2026-01-18",
      "location": { "name": "深圳", "lat": 22.5431, "lon": 114.0579 },
      "title": "开年把旧仓库全推倒重写了一遍",
      "narrative": "一月下过两天冷雨。白天在飞书里排会，晚上回家给新机器人写调度脚本。最晚一次提交在凌晨两点十七分，窗外楼下大排档刚好收摊。",
      "quote": "花了半天优化启动速度，最后发现真正拖慢节奏的是我自己总想多加一个按钮。",
      "quote_source": "Apple Notes · 02.09",
      "media": [
        { "file": "ch01_a.jpg", "type": "image", "caption": "2026.01.24 · 深夜书桌", "aspect": "landscape" }
      ],
      "telemetry": [
        { "label": "GitHub", "value": "114 commits" },
        { "label": "AI 深夜局", "value": "02:17 最晚" }
      ]
    }
  ],
  "heatmap": {
    "title": "365 天的活跃心跳",
    "summary": "三月和九月密度最高，七月中旬整整空了五天，刚好在海边发呆。",
    "peak_day": { "date": "2026-09-18", "note": "版本发布日 · 42 次提交 + 86 张现场照" },
    "quiet_day": { "date": "2026-07-14", "note": "断网看海，零提交" },
    "days": [
      { "date": "2026-01-01", "level": 1, "note": "新年的第一张照片" }
    ]
  },
  "shelf": {
    "title": "今年塞进脑子里的东西",
    "subtitle": "点击翻开每张卡片背面。",
    "items": [
      {
        "kind": "电影 · 豆瓣",
        "front": "《低俗小说》重看",
        "meta": "2026.04 · ★★★★★",
        "back": "又看了一遍开头那段关于法国麦当劳的废话。越正经聊蠢事越好看。"
      }
    ]
  },
  "finale": {
    "title": "这一年跑完的路线",
    "summary": "从一月的雨夜到十二月的海风，六个坐标连成一张不怎么规则的网。大部分时间还是坐在同一张椅子上，只是屏幕里的东西换了两轮。",
    "persona_tag": "深夜工具人 × 临时出逃者",
    "signoff": "2026 记完了，明年继续。",
    "share_reel": "share-reel.mp4"
  },
  "share_cards": {
    "cover_line": "六座城，两轮重写，和几次临时起意的出逃。",
    "footprint_note": "从深圳出发，全年经过六个坐标，最远飞到三千公里外。",
    "creator_note": "白天开会写文档，半夜和 AI 改代码，两头都没耽误吃宵夜。",
    "shelf_note": "看了 24 部片子，翻完 11 本书，收藏夹里攒了一堆还没学的教程。",
    "closing_quote": "大部分日子其实挺平常的，挑出来的这几十个瞬间，刚好证明我没白过。"
  },
  "fact_lock": [
    "6 座城：来自 photos.jsonl GPS 聚类与 manual_notes.md",
    "114 commits：来自 github.jsonl 1–2 月统计",
    "02:17 最晚：来自 ai_agents.jsonl 2026-01-24 记录"
  ]
}
```
