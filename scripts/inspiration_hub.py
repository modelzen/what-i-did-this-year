#!/usr/bin/env python3
"""SpaceDesign + Signature Inspiration Hub for `what-i-did-this-year`.

Connects the skill to SpaceDesign's 4 public Agent-ready libraries
(https://spacedesign.art):
  1. 风格库 (styles)        - full visual design systems with swatches, previewUrl & agentText
  2. 元素库 (elements)      - interactive motions, components, palettes, fonts & icons with guide + CSS/HTML snippets
  3. 灵感库 (inspirations)  - curated Motion / Web / Product / Branding / 3D / Illustration / Print sparks
  4. Skill 库 (skills)      - design-taste & motion engineering rules (+ Design Daily journal)

Combined with the skill's built-in 3-Tier Creative Architecture (v3.0):
  - Fixed Cinema River          : Continuous dark-atmosphere scroll stage (`#cinemaStage`) + Act 01 deep generative art canvas + Acts 02–Finale EACH on a distinct, recognizable shallow-DoF user photo backdrop (NEVER plain solid white/beige PPT walls!)
  - Tier 1 (locked_default)     : 4 proven native-app recreations (Feishu dual-client, Bilibili danmaku theater, WeChat Moments vertical feed, Weibo feed)
  - Tier 2 (signature_candidate): 3 optional bespoke references alongside SpaceDesign alternatives (3D film strip, GitHub 52×7 heatmap, non-AI-blue interactive map)
  - Tier 3 (open_freestyle)     : Cross-library SpaceDesign remix across DIFFERENT acts — NEVER apply 1 flat monochrome template to every screen! Covers Accent DNA, Hero, Music, AI companions, Late-night/rhythm, Finale & Per-Chapter PNG / Animated-GIF Export Studio

Pure Python 3 standard library (optional Pillow for `--visual-sheet` visual collage).
Live-first with 24h local cache and automatic fallback to `references/spacedesign-index.json`.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
OFFLINE_SNAPSHOT = SKILL_ROOT / "references" / "spacedesign-index.json"
CACHE_TTL_SECONDS = 24 * 3600

SPACEDESIGN_ENDPOINTS = {
    "styles": "https://spacedesign.art/catalog/styles",
    "elements": "https://spacedesign.art/catalog/elements",
    "inspirations": "https://spacedesign.art/catalog/inspirations",
    "skills": "https://spacedesign.art/assets/data/skills.json",
    "daily": "https://spacedesign.art/api/daily",
}

# ---------------------------------------------------------------------------
# Built-in 3-Tier Signature Library (our craft is ONE asset pool, not a cage!)
# ---------------------------------------------------------------------------
SIGNATURE_LIBRARY: list[dict[str, Any]] = [
    # === TIER 1: Proven Native-App Defaults (沿用成熟原生还原，除非用户明确换风格) ===
    {
        "slug": "sig-bilibili-theater",
        "tier": 1,
        "tier_label": "Tier 1 · 平台原生招牌（默认沿用）",
        "sources": ["bilibili"],
        "name": "B站弹幕播放器影院",
        "summary": "浅粉白原生 B 站播放器顶栏 + 上方安全天空区防碰撞滚动弹幕（点击可 +1）+ 可点亮一键三连 + 365 天高能曲线进度条 + 带清晰说明标题的最爱片单胶囊。",
        "tags": ["B站", "弹幕", "视频", "原生还原", "bilibili", "video"],
        "space_alternatives": ["letterboxd-film-app", "a24-cinema-web", "motion-like-burst"],
        "guide": [
            "用户勾选 B 站源时默认优先采用此成熟原生剧场形态，彻底去掉普通圆角卡片感。",
            "弹幕严格限制在播放器上方 42%–48% 天空区，按真实宽度排轨保证同轨间距 >= 88px 零碰撞。",
            "底部最常看/收藏标签区必须配简短标题直接点破含义（如「⭐ 你今年最常看 & 收藏的片单 · 点标签看故事」）。",
        ],
    },
    {
        "slug": "sig-wechat-moments",
        "tier": 1,
        "tier_label": "Tier 1 · 平台原生招牌（默认沿用）",
        "sources": ["wechat"],
        "name": "浅色原生微信朋友圈垂直刷屏流",
        "summary": "在暗调电影舞台上浮起高还原浅色原生微信朋友圈：顶部封面与头像、随页面滚动真实垂直刷屏（translate3d 驱动 + 滚动条滑块）、九宫格实拍点开灯箱、真实互动点赞评论区。",
        "tags": ["微信", "朋友圈", "社交", "原生还原", "wechat", "moments"],
        "space_alternatives": ["weui-miniapp", "instagram-photo-app", "xiaohongshu-feed-app"],
        "guide": [
            "用户勾选微信/朋友圈源时默认优先沿用此浅色原生垂直刷屏形态。",
            "必须随主页面滚动真正纵向滑行，严禁用横向翻页卡替代；公开版隐去敏感人名。",
        ],
    },
    {
        "slug": "sig-weibo-feed",
        "tier": 1,
        "tier_label": "Tier 1 · 平台原生招牌（默认沿用）",
        "sources": ["weibo"],
        "name": "浅色原生微博动态卡片流",
        "summary": "高还原浅色原生微博动态界面：顶栏标签、时间线排版、话题高亮胶囊、实拍配图与评论互动区，与微信朋友圈共同形成轻重交错的真实生活切面。",
        "tags": ["微博", "社交", "动态", "原生还原", "weibo", "social"],
        "space_alternatives": ["sspai-content-miniapp", "xiaohongshu-feed-app", "motion-stagger"],
        "guide": [
            "用户勾选微博源时默认优先沿用此浅色原生信息流形态，保持平台一眼可辨的视觉基因。",
        ],
    },
    {
        "slug": "sig-feishu-dual-client",
        "tier": 1,
        "tier_label": "Tier 1 · 平台原生招牌（默认沿用，详见 native-app-blueprints.md）",
        "sources": ["feishu", "lark"],
        "name": "飞书双端原生客户端高还原窗口",
        "summary": "桌面端标准 4:3 浅色三栏原生飞书窗口（左蓝/灰导航轨 + 标志飞书蓝 #3370FF 选中会话列表 + 主对话气泡与文档卡片，实拍头像）；手机端自动切为真实手机飞书（「消息列表 + 底部四栏 Tab」点击无缝切进「聊天详情 + 返回键 + 语音输入栏」）。",
        "tags": ["飞书", "办公", "协作", "聊天", "双端原生", "feishu", "lark", "work"],
        "space_alternatives": [
            "linear-site-web",
            "notion-site-web",
            "craft-docs-app",
            "superhuman-indigo-web",
            "motion-notify-stack",
            "motion-island-expand",
        ],
        "guide": [
            "用户勾选飞书源时默认优先采用高还原双端原生飞书窗口（悬浮在用户浅景深实拍底图上），严禁偷懒降级为 6 行纯文字日志表！",
            "头像必须使用用户真实实拍裁剪图，严禁使用黑底单字占位圆；桌面端锁定 4:3 合理比例，手机端必须实现列表↔聊天真切换。",
        ],
    },
    # === TIER 2: Optional Bespoke References (仅作灵感池备选之一：可沿用，也可换 SpaceDesign 风格！) ===
    {
        "slug": "sig-3d-serpentine-film",
        "tier": 2,
        "tier_label": "Tier 2 · 招牌候选素材（可沿用，也可换 SpaceDesign 风格）",
        "sources": ["photos"],
        "name": "3D 连续 S 形盘旋抽拉胶卷（三遍零接缝版）",
        "summary": "镜头固定最前方，12 个月照片组成一根连续 C∞ 3D 蛇形盘绕胶片随滚动向前抽拉：看过画面向左下角离屏渐隐，后方尾巴越抽越短直到最后一帧；采用三遍单次仿射渲染，iPhone 3× 屏零斜纹零黑缝。",
        "tags": ["照片", "胶卷", "相册", "3D", "电影", "photos", "film", "gallery"],
        "space_alternatives": [
            "dazz-film-camera-app",
            "leica-camera-web",
            "a24-cinema-web",
            "pinterest-gallery-app",
            "motion-card-split",
            "motion-card-flip-3d",
        ],
        "guide": [
            "此方案适合照片贯穿全年的电影叙事；也可以换成 SpaceDesign 的「暗房胶片相机 / Leica 画廊 / A24 剧照墙 / 卡片扇形展开 / 拍立得散落台」等不同视觉语法。",
        ],
    },
    {
        "slug": "sig-github-geek-heatmap",
        "tier": 2,
        "tier_label": "Tier 2 · 招牌候选素材（可沿用，也可换 SpaceDesign 风格）",
        "sources": ["github"],
        "name": "极客终端 + 52×7 真实贡献绿格热力图",
        "summary": "暗色玻璃 macOS 终端框 + 真实 52 周 × 7 天 GitHub 贡献热力方块（单日峰值高亮、点按读精确提交数）+ 紧凑月度柱状图 + 极淡代码雨底效。",
        "tags": ["代码", "GitHub", "热力图", "终端", "极客", "code", "heatmap"],
        "space_alternatives": [
            "resend-site-web",
            "vercel-site-web",
            "linear-site-web",
            "nothing-tech-web",
            "teenage-hardware-web",
            "motion-number-roll",
        ],
        "guide": [
            "开发者用户辨识度极高；也可结合 SpaceDesign 的 Resend 黑曜石 API、Vercel 黑白网格或 Teenage 瑞士工程参数表做完全不同风格的演变。",
        ],
    },
    {
        "slug": "sig-editorial-interactive-map",
        "tier": 2,
        "tier_label": "Tier 2 · 招牌候选素材（可沿用，也可换 SpaceDesign 风格）",
        "sources": ["geo_stops", "travel", "photos"],
        "name": "编辑感交互矢量地图（告别廉价 AI 蓝黑）",
        "summary": "离线内嵌 GeoJSON，色彩完全随本次主视觉基调定制（如暖陶纸媒、航空夜航雷达、极简银白建筑或山野等高线），每个省份可悬停/点击点亮并弹出对应城市实拍登机牌卡（未去过省份显示留给明年的彩蛋）。",
        "tags": ["地图", "旅行", "足迹", "纸媒", "map", "travel", "monocle"],
        "space_alternatives": [
            "flighty-radar-app",
            "apple-maps-app",
            "alltrails-hike-app",
            "monocle-magazine-web",
            "rimowa-luggage-web",
        ],
        "guide": [
            "核心保留「离线矢量地图 + 省份点亮出实拍 + 拒绝廉价赛博蓝黑」，具体视觉风格完全随本次全局风格联动（航空雷达 / 纸媒编辑 / 户外等高线 / 极简街区）。",
        ],
    },
    # === TIER 3: Open Innovation Zone (优先随机抽签 / 按用户想法从 SpaceDesign 现造！) ===
    {
        "slug": "zone-music-open-canvas",
        "tier": 3,
        "tier_label": "Tier 3 · 强推随机创新区（每次从 SpaceDesign 汲取新设计！）",
        "sources": ["netease", "music"],
        "name": "音乐幕 · 开放创意画布（不绑死黑胶转盘）",
        "summary": "音乐维度天然充满材质与交互想象力，每次优先从 SpaceDesign 灵感库/风格库/元素库随机抽取或按用户喜好现造新设计（如 3D CD 盒翻转、Braun SK 4 极简唱机、盒式磁带随身听、液态声波律动球、暗夜流媒体专辑墙、3D 翻卡单曲故事等），并保证丰富的切歌与单曲故事交互。",
        "tags": ["音乐", "歌单", "唱片", "黑胶", "CD", "声波", "music", "netease", "audio", "spotify"],
        "space_alternatives": [
            "spotify-music-app",
            "semi-dark-app",
            "elevenlabs-voice-web",
            "teenage-hardware-web",
            "motion-voice-orb",
            "motion-card-flip-3d",
            "motion-card-split",
        ],
        "guide": [
            "音乐幕不要每次套同一个普通转盘！先跑 `inspiration_hub.py --mode search --query '音乐 唱片 声波 播放器'` 或直接采用 moodboard 抽到的新鲜音乐视觉隐喻。",
            "务必保留强交互回报：点击封面/唱片/磁带/歌单行即可切歌，并展开该曲的简短真实故事与听歌反差。",
        ],
    },
    {
        "slug": "zone-ai-companions-open-canvas",
        "tier": 3,
        "tier_label": "Tier 3 · 强推随机创新区（每次从 SpaceDesign 汲取新设计！）",
        "sources": ["ai_agents"],
        "name": "AI 搭档幕 · 开放创意画布（不绑定固定星轨）",
        "summary": "每次按全站主视觉和用户性格重新发明 AI 搭档的表现形态（如液态语音光球、Nothing 点阵信号台、Teenage 硬件拨盘、Anthropic 暖纸研究报告卡、3D 翻卡对比、或极简对话节律条），自然融入真实矢量品牌 Logo 与真实对话占比/反差细节。",
        "tags": ["AI", "搭档", "光球", "点阵", "agent", "codex", "claude", "ai_agents"],
        "space_alternatives": [
            "motion-voice-orb",
            "motion-liquid-glass-orb",
            "nothing-tech-web",
            "anthropic-editorial-web",
            "teenage-hardware-web",
            "elevenlabs-voice-web",
            "motion-card-flip-3d",
        ],
        "guide": [
            "不要重复千篇一律的星轨或圆角三连卡；每次按全局风格从 SpaceDesign 重新挑一个高质感交互隐喻，点击每个 AI 搭档给出真实占比与默契故事。",
        ],
    },
    {
        "slug": "zone-midnight-rhythm-open-canvas",
        "tier": 3,
        "tier_label": "Tier 3 · 强推随机创新区（每次从 SpaceDesign 汲取新设计！）",
        "sources": ["midnight", "late_night", "notes", "browser", "github", "feishu"],
        "name": "深夜最晚未睡 / 节律幕 · 开放创意画布（不绑定怀表）",
        "summary": "保留「跨源时间戳侦探」（还原凌晨最晚时刻前后 ±30 分钟到底在干嘛）的灵魂内容，但视觉载体每次从 SpaceDesign 重新挑选（如翻页液态时钟 mdclock-flip-app、瑞士国铁 58.5s+1.5s 站台钟、子夜月相天文星图、Calm 呼吸夜光、或黑金夜航遥测仪表）。",
        "tags": ["深夜", "时钟", "翻页", "月相", "凌晨", "节律", "midnight", "clock", "lunar"],
        "space_alternatives": [
            "mdclock-flip-app",
            "moonlitt-lunar-app",
            "calm-sleep-app",
            "teenage-hardware-web",
            "spacex-mission-web",
            "motion-number-roll",
        ],
        "guide": [
            "不要固定画机械怀表！结合本次主视觉从 SpaceDesign 抽取更贴合的新时钟/夜空/仪表形态，点击任意跨源记录驱动时间显示或光影平滑切换。",
        ],
    },
    {
        "slug": "zone-finale-share-artifact",
        "tier": 3,
        "tier_label": "Tier 3 · 强推高光创新区（重点打磨！一幕一图 + 一幕一动效 GIF）",
        "sources": ["finale", "share", "photos", "github", "netease", "bilibili", "wechat", "weibo", "feishu", "notes", "browser", "ai_agents", "apple_health", "douban", "youtube", "weread"],
        "name": "终章与全篇章独立动静导出台（每幕独立实拍 PNG + 每幕独立交互动效 GIF）",
        "summary": "一幕还是一幕，一张还是一张！终章点击分享打开多选导出台，自由勾选上方任意几幕：选 PNG 时为每勾选的一幕生成 1 张带本幕实拍底图与电影装帧的独立可修高清海报；选 GIF 时严禁把多幕拼成静态幻灯片，而是为每勾选的一幕各自生成 1 张把本幕核心动效/交互演出来的独立循环 GIF（弹幕飘过、胶片/相片滑行、唱片/CD翻转、时钟翻页、热力格逐波点亮、地图航线发射）！纯 Canvas 2D，零系统权限。",
        "tags": ["终章", "分享卡", "导出台", "多选", "海报", "动图", "GIF", "杂志封面", "票根", "finale", "share", "card"],
        "space_alternatives": [
            "motion-card-flip-3d",
            "motion-card-split",
            "motion-confetti-burst",
            "motion-aurora-border",
            "monocle-magazine-web",
            "a24-cinema-web",
            "rimowa-luggage-web",
            "leica-camera-web",
            "teenage-hardware-web",
        ],
        "guide": [
            "每个篇章实现统一 Canvas 动画渲染器 `renderChapterFrame(ctx, chapter, t)` (`t ∈ [0,1)`)，与主滚动展示页 1:1 复用同源真实数据、品牌顶栏、头像、配图与核心版块（严禁另画缩水简版），且同幕背景图与前景主图严格错开不重复。",
            "导出台醒目置顶「手机竖版（3:4 / 9:16）↔ 电脑横版（16:9）」真双端重排切换；GIF 导出时背景图保持稳重静止（严禁背景来回缩放闪动），100% 演出每幕专属的真实前景交互动效；严禁把多幕拼成 1 个静态幻灯片 GIF。",
        ],
    },
]

# Bilingual synonym map for rich interactive intent search
SYNONYMS: dict[str, list[str]] = {
    "音乐": ["music", "audio", "spotify", "cd", "vinyl", "sound", "player", "voice", "wave", "唱片", "黑胶", "声波", "唱机", "播放", "歌单", "耳机", "律动"],
    "胶片": ["film", "camera", "kodak", "leica", "dazz", "cinema", "a24", "photo", "暗房", "相机", "摄影", "电影", "画廊", "影院"],
    "照片": ["photo", "gallery", "film", "camera", "leica", "instagram", "pinterest", "a24", "相册", "胶片", "瀑布流", "画报"],
    "杂志": ["magazine", "editorial", "monocle", "aesop", "anthropic", "serif", "paper", "print", "纸媒", "报刊", "衬线", "宣纸", "暖白", "画册"],
    "极简": ["minimal", "mono", "clean", "apple", "vercel", "ssense", "zara", "rimowa", "留白", "黑白", "克制", "纯粹"],
    "暗黑": ["dark", "noir", "oled", "black", "night", "midnight", "leica", "a24", "linear", "resend", "spacex", "lamborghini", "黑金", "子夜", "暗夜"],
    "工业": ["hardware", "teenage", "nothing", "swiss", "braun", "clock", "dial", "meter", "瑞士", "器械", "点阵", "仪表", "精密", "拟物"],
    "时钟": ["clock", "flip", "watch", "time", "lunar", "moon", "midnight", "翻页", "怀表", "月相", "天文", "深夜", "倒计时"],
    "深夜": ["midnight", "night", "lunar", "moon", "calm", "clock", "sleep", "子夜", "月相", "助眠", "怀表", "翻页"],
    "地图": ["map", "flight", "flighty", "radar", "travel", "trail", "alltrails", "rimowa", "旅行", "航空", "雷达", "足迹", "城市", "户外"],
    "旅行": ["travel", "flight", "flighty", "map", "airbnb", "rimowa", "alltrails", "monocle", "足迹", "地图", "民宿", "徒步", "城市"],
    "代码": ["code", "github", "dev", "terminal", "vercel", "linear", "resend", "raycast", "极客", "终端", "开发者", "热力图"],
    "AI": ["ai", "agent", "orb", "voice", "chatgpt", "claude", "elevenlabs", "星球", "光球", "对话", "智能", "思考"],
    "科技": ["tech", "nothing", "linear", "vercel", "stripe", "raycast", "framer", "spacex", "点阵", "极光", "科幻", "数据"],
    "温暖": ["warm", "paper", "aesop", "anthropic", "claude", "headspace", "espresso", "gentler", "暖白", "暖米", "陶土", "宣纸", "治愈", "奶油"],
    "运动": ["fitness", "sport", "strava", "nike", "apple", "gentler", "health", "健身", "跑步", "户外", "健康", "心率"],
    "动效": ["motion", "animation", "3d", "flip", "spring", "orb", "glass", "particle", "scroll", "shader", "翻转", "液态", "玻璃", "粒子", "弹性"],
    "3D": ["3d", "flip", "orb", "lunar", "spatial", "threejs", "spline", "shader", "立体", "翻转", "星球", "月球", "空间"],
    "液态": ["liquid", "glass", "orb", "water", "wave", "aurora", "折射", "玻璃", "水波", "流光", "极光"],
    "卡片": ["card", "flip", "split", "stack", "bento", "spotlight", "翻卡", "扇形", "堆叠", "聚光灯", "网格"],
    "飞书": ["feishu", "lark", "notion", "craft", "linear", "superhuman", "slack", "chat", "办公", "协作", "聊天", "消息"],
    "B站": ["bilibili", "video", "danmaku", "letterboxd", "cinema", "弹幕", "视频", "影评", "播放器"],
    "微信": ["wechat", "weui", "moments", "social", "朋友圈", "社交"],
    "微博": ["weibo", "feed", "social", "sspai", "xiaohongshu", "动态", "社区"],
    "可爱": ["playful", "toy", "duolingo", "waterllama", "creature", "stamp", "confetti", "趣味", "游戏", "礼花", "印章", "插画"],
    "高级": ["luxury", "editorial", "a24", "leica", "aesop", "rimowa", "monocle", "lamborghini", "画廊", "电影", "奢华", "纸媒"],
}

# Taste-filtered vibe buckets: ONLY high-taste editorial / cinema / gallery / industrial / poetic styles!
# Utilitarian B2B admin, food delivery, ride-hailing, and e-commerce CRUD styles are excluded from random moodboards.
EXCLUDED_FROM_RANDOM_STYLES = {
    "ant-design-web", "cal-schedule-web", "wolt-food-app", "uber-ride-app",
    "revolut-bank-app", "monzo-bank-app", "vant-mobile-app", "weui-miniapp",
    "tdesign-miniapp", "nutui-commerce-miniapp", "clean-booking-miniapp",
    "tea-order-miniapp", "smart-home-miniapp", "ssense-shop-app", "nike-snkrs-app",
    "duolingo-learn-app",
}

STYLE_BUCKETS = {
    "editorial_warm": {
        "aesop-botanical-web", "monocle-magazine-web", "anthropic-editorial-web",
        "claude-site-web", "ink-frost-notes-app", "gentler-streak-app",
        "craft-docs-app", "notion-site-web", "headspace-meditation-app",
        "zara-fashion-app", "alltrails-hike-app",
    },
    "cinema_dark": {
        "a24-cinema-web", "leica-camera-web", "dazz-film-camera-app",
        "moonlitt-lunar-app", "letterboxd-film-app", "calm-sleep-app",
        "spacex-mission-web", "lamborghini-noir-web", "linear-site-web",
        "resend-site-web", "raycast-site-web", "semi-dark-app", "flighty-radar-app",
    },
    "precision_avant": {
        "teenage-hardware-web", "nothing-tech-web", "polestar-ev-web",
        "rimowa-luggage-web", "awwwards-gallery-web", "mdclock-flip-app",
        "apple-gallery-web", "vercel-site-web", "stripe-site-web",
        "elevenlabs-voice-web", "figma-blocks-web", "superhuman-indigo-web",
    },
}

FINALE_CARD_ARCHETYPES = [
    {
        "id": "editorial-magazine-cover",
        "name": "独立杂志特刊封面（Monocle / Kinfolk 气质）",
        "vibe": "暖纸白或深炭底 + 超大衬线刊头 + 满出血年度主照 + 右下角条形码与发行期号",
        "pairs_with": "Aesop / Monocle / Anthropic / 素墨光影 / 暖纸杂志风",
    },
    {
        "id": "flip-3d-collector-card",
        "name": "3D 正反翻卡年度收藏卡（SpaceDesign motion-card-flip-3d）",
        "vibe": "正面高光实拍 + 人格标签 + 金属流光扫面；点击 180° 翻转背面展露 4 个最反差数字与年度收尾短句",
        "pairs_with": "Linear / Superhuman / Framer / 现代极简与先锋交互风",
    },
    {
        "id": "metallic-boarding-tag",
        "name": "金属登机牌 / RIMOWA 铝镁行李签",
        "vibe": "拉丝银铝或暖铜边框 + 始发地→最远城市机场三字码 + 总里程与纪念印章戳",
        "pairs_with": "RIMOWA / Polestar / Flighty / 旅行跨城高频用户",
    },
    {
        "id": "vinyl-sleeve-ticket-stub",
        "name": "12 寸唱片封套 + 烫金锯齿演出票根",
        "vibe": "实拍主图作唱片封面 + 侧面露半张黑胶边 + 锯齿撕口票根刻年度 Top 单曲与反差词",
        "pairs_with": "A24 / Spotify / Semi / ElevenLabs / 音乐演出重度用户",
    },
    {
        "id": "leica-darkroom-polaroid",
        "name": "Leica 暗房拍立得 / 湿版手签画幅",
        "vibe": "极简大留白宽白边 + 极少唯一亮红/琥珀标点 + 实拍镜头焦段/日期坐标 + 底部手写感短句",
        "pairs_with": "Leica / 暗房胶片相机 / Apple Gallery / 摄影爱好者",
    },
    {
        "id": "swiss-hardware-spec-plate",
        "name": "瑞士精密硬件铭牌检验卡（Teenage / Nothing 气质）",
        "vibe": "1px 工程分栏网格 + 等宽数字运行参数 + 信号橙/信号红检验印章，高级极客收藏感",
        "pairs_with": "Teenage Engineering / Nothing / Vercel / Resend / 开发者与极客",
    },
]

SHOWCASE_WORTHY_ELEMENTS = {
    "motion-card-flip-3d", "motion-card-split", "motion-liquid-glass-orb",
    "motion-voice-orb", "motion-number-roll", "motion-blur-text",
    "motion-shiny-text", "motion-spotlight-card", "motion-aurora-border",
    "motion-magnetic-dock", "motion-island-expand", "motion-notify-stack",
    "motion-like-burst", "motion-confetti-burst", "motion-theme-toggle",
    "motion-slider-ticket-pop", "motion-ring-check", "motion-marquee",
    "motion-stagger", "motion-hover-lift", "motion-segmented-pill",
    "motion-live-pulse", "motion-press", "comp-mini-player", "comp-bento-grid",
    "comp-floating-dock", "comp-command-k", "comp-kpi-row", "comp-changelog-card",
}


def _default_cache_path() -> Path:
    base = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
    target = base / "what-i-did-this-year" / "spacedesign_live.json"
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        return target
    except OSError:
        return Path(tempfile.gettempdir()) / "what_i_did_this_year_spacedesign_live.json"


def _fetch_json(url: str, timeout: float = 12.0) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "what-i-did-this-year-skill/2.1 (+https://spacedesign.art)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def load_catalog(offline: bool = False, refresh: bool = False) -> tuple[dict[str, Any], str]:
    """Load SpaceDesign catalogs: live/24h-cache first, offline snapshot fallback."""
    cache_path = _default_cache_path()

    if not offline and not refresh and cache_path.exists():
        age = time.time() - cache_path.stat().st_mtime
        if age < CACHE_TTL_SECONDS:
            try:
                data = json.loads(cache_path.read_text(encoding="utf-8"))
                if data.get("styles") and data.get("elements"):
                    return data, f"live_cache ({int(age // 60)}m old)"
            except Exception:
                pass

    if not offline:
        try:
            styles = _fetch_json(SPACEDESIGN_ENDPOINTS["styles"])
            elements = _fetch_json(SPACEDESIGN_ENDPOINTS["elements"])
            inspirations = _fetch_json(SPACEDESIGN_ENDPOINTS["inspirations"])
            skills = _fetch_json(SPACEDESIGN_ENDPOINTS["skills"])
            daily_raw = _fetch_json(SPACEDESIGN_ENDPOINTS["daily"])
            daily = []
            for d in (daily_raw.get("issues") or []):
                u = d.get("url", "")
                daily.append({
                    "code": d.get("code", ""),
                    "vol": d.get("vol", ""),
                    "title": d.get("title", ""),
                    "summary": d.get("summary", ""),
                    "topics": d.get("topics") or [],
                    "url": ("https://spacedesign.art" + u) if str(u).startswith("/") else u,
                })
            bundle = {
                "source": "https://spacedesign.art",
                "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "styles": styles,
                "elements": elements,
                "inspirations": inspirations,
                "skills": skills,
                "daily": daily,
            }
            try:
                cache_path.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
            return bundle, "live_network"
        except Exception as exc:
            # Graceful fallback to bundled offline snapshot
            if OFFLINE_SNAPSHOT.exists():
                data = json.loads(OFFLINE_SNAPSHOT.read_text(encoding="utf-8"))
                return data, f"offline_snapshot (live fetch skipped: {type(exc).__name__})"
            raise

    if OFFLINE_SNAPSHOT.exists():
        data = json.loads(OFFLINE_SNAPSHOT.read_text(encoding="utf-8"))
        return data, "offline_snapshot (forced --offline)"
    raise FileNotFoundError(f"Offline snapshot not found at {OFFLINE_SNAPSHOT}")


def expand_terms(query: str) -> tuple[list[str], list[str]]:
    """Split user query into raw tokens and bilingual expanded terms."""
    raw = [t.strip().lower() for t in re.split(r"[\s,，、/+|]+", query) if t.strip()]
    expanded: set[str] = set()
    for tok in raw:
        for k, vals in SYNONYMS.items():
            kl = k.lower()
            vlow = [v.lower() for v in vals]
            if tok == kl or tok in kl or kl in tok or any(tok == v for v in vlow):
                expanded.add(kl)
                expanded.update(vlow)
    expanded -= set(raw)
    return raw, sorted(expanded)


def score_text(fields: list[tuple[str, float]], raw_terms: list[str], exp_terms: list[str]) -> float:
    score = 0.0
    for text, weight in fields:
        low = (text or "").lower()
        if not low:
            continue
        for t in raw_terms:
            if t in low:
                score += 4.0 * weight
                if low == t or low.startswith(t):
                    score += 2.0 * weight
        for t in exp_terms:
            if len(t) >= 2 and t in low:
                score += 1.2 * weight
    return round(score, 2)


def search_all(
    data: dict[str, Any],
    query: str,
    lib: str = "all",
    limit: int = 10,
) -> list[dict[str, Any]]:
    raw_terms, exp_terms = expand_terms(query)
    if not raw_terms:
        return []
    hits: list[dict[str, Any]] = []

    if lib in ("all", "signature"):
        for item in SIGNATURE_LIBRARY:
            sc = score_text(
                [
                    (item["name"], 2.2),
                    (" ".join(item["tags"]), 2.0),
                    (" ".join(item["sources"]), 1.8),
                    (item["summary"], 1.2),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "signature",
                    "slug": item["slug"],
                    "name": item["name"],
                    "badge": item["tier_label"],
                    "summary": item["summary"],
                    "alternatives": item.get("space_alternatives", []),
                    "score": sc + (1.5 if item["tier"] == 1 else 0.5),
                })

    if lib in ("all", "styles"):
        for s in data.get("styles", []):
            sc = score_text(
                [
                    (s.get("name", ""), 2.2),
                    (s.get("slug", ""), 1.8),
                    (" ".join(s.get("tags") or []), 2.0),
                    (s.get("subtitle", ""), 1.3),
                    (s.get("platformZh", ""), 0.8),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "styles",
                    "slug": s.get("slug", ""),
                    "name": s.get("name", ""),
                    "badge": f"风格库 · {s.get('platformZh') or s.get('platform')}",
                    "swatches": s.get("swatches") or [],
                    "summary": s.get("subtitle", ""),
                    "previewUrl": s.get("previewUrl", ""),
                    "score": sc,
                })

    if lib in ("all", "elements"):
        for e in data.get("elements", []):
            sc = score_text(
                [
                    (e.get("name", ""), 2.2),
                    (e.get("slug", ""), 1.8),
                    (e.get("kindZh", ""), 1.2),
                    (e.get("summary", ""), 1.3),
                    (" ".join(e.get("guide") or []), 0.9),
                    (e.get("fontFamily", ""), 1.2),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "elements",
                    "slug": e.get("slug", ""),
                    "name": e.get("name", ""),
                    "badge": f"元素库 · {e.get('kindZh') or e.get('kind')}",
                    "swatches": e.get("swatches") or [],
                    "fontFamily": e.get("fontFamily", ""),
                    "summary": e.get("summary", ""),
                    "hasSnippet": bool(e.get("snippet")),
                    "previewUrl": e.get("previewUrl", ""),
                    "score": sc,
                })

    if lib in ("all", "inspirations"):
        for x in data.get("inspirations", []):
            sc = score_text(
                [
                    (x.get("title", ""), 2.2),
                    (x.get("categoryZh", ""), 1.5),
                    (x.get("category", ""), 1.2),
                    (x.get("creator", ""), 0.8),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "inspirations",
                    "slug": x.get("id", ""),
                    "name": x.get("title", ""),
                    "badge": f"灵感库 · {x.get('categoryZh') or x.get('category')} · {x.get('creator','')}",
                    "summary": f"创意视觉参考 ({x.get('categoryZh')}) · 作者 {x.get('creator','')}",
                    "sourceUrl": x.get("sourceUrl", ""),
                    "poster": x.get("poster", ""),
                    "score": sc,
                })

    if lib in ("all", "skills"):
        for sk in data.get("skills", []):
            sc = score_text(
                [
                    (sk.get("name", ""), 2.0),
                    (sk.get("categoryZh", ""), 1.2),
                    (sk.get("summary", ""), 1.4),
                    (sk.get("author", ""), 0.6),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "skills",
                    "slug": sk.get("id", ""),
                    "name": sk.get("name", ""),
                    "badge": f"Skill 库 · {sk.get('categoryZh')}",
                    "summary": sk.get("summary", ""),
                    "sourceUrl": sk.get("url", ""),
                    "score": sc,
                })

    if lib in ("all", "daily"):
        for d in data.get("daily", []):
            sc = score_text(
                [
                    (d.get("title", ""), 2.0),
                    (" ".join(d.get("topics") or []), 2.0),
                    (d.get("summary", ""), 1.3),
                ],
                raw_terms,
                exp_terms,
            )
            if sc > 0:
                hits.append({
                    "lib": "daily",
                    "slug": d.get("code", ""),
                    "name": f"{d.get('vol','')} · {d.get('title','')}",
                    "badge": "设计日刊 · 工业与界面美学",
                    "summary": d.get("summary", ""),
                    "sourceUrl": d.get("url", ""),
                    "score": sc,
                })

    hits.sort(key=lambda h: (-h["score"], h["lib"], h["name"]))
    return hits[:limit]


def build_moodboard(
    data: dict[str, Any],
    sources: list[str],
    vibe: str = "",
    seed: int | None = None,
    style_count: int = 3,
) -> dict[str, Any]:
    """Generate a non-repetitive, 3-Tier-aware creative moodboard."""
    used_seed = seed if seed is not None else random.SystemRandom().randint(1000, 999999)
    rng = random.Random(used_seed)

    styles = data.get("styles", [])
    elements = data.get("elements", [])
    inspirations = data.get("inspirations", [])
    skills = data.get("skills", [])
    daily = data.get("daily", [])

    # 1) Pick distinct Global Art Direction styles (3 diverse directions by default!)
    picked_styles: list[dict[str, Any]] = []
    if vibe.strip():
        matches = search_all(data, vibe, lib="styles", limit=16)
        by_slug = {s["slug"]: s for s in styles}
        top_pool = [
            by_slug[m["slug"]]
            for m in matches
            if m["slug"] in by_slug and m["slug"] not in EXCLUDED_FROM_RANDOM_STYLES
        ]
        # Take top 1-2 directly, randomize remaining from top pool for fresh variety
        if top_pool:
            picked_styles.append(top_pool[0])
            rest = top_pool[1:]
            rng.shuffle(rest)
            picked_styles.extend(rest[: max(0, style_count - 1)])

    if len(picked_styles) < style_count:
        used_slugs = {s["slug"] for s in picked_styles}
        by_slug = {s["slug"]: s for s in styles}
        # Pick 1 from each aesthetic bucket for true variety (Warm Editorial + Cinema Dark + Precision Avant)
        buckets = list(STYLE_BUCKETS.values())
        rng.shuffle(buckets)
        for bset in buckets:
            if len(picked_styles) >= style_count:
                break
            cands = [by_slug[sl] for sl in bset if sl in by_slug and sl not in used_slugs]
            if cands:
                pick = rng.choice(cands)
                picked_styles.append(pick)
                used_slugs.add(pick["slug"])
        # Top up from taste-filtered web/app styles if still needed
        remaining = [
            s for s in styles
            if s["slug"] not in used_slugs
            and s["slug"] not in EXCLUDED_FROM_RANDOM_STYLES
            and s.get("platform") in ("web", "app")
        ]
        rng.shuffle(remaining)
        for s in remaining:
            if len(picked_styles) >= style_count:
                break
            picked_styles.append(s)

    # 2) Pick 1 Font pairing & 1 Accent Palette from Elements library
    fonts = [e for e in elements if e.get("kind") == "font"]
    palettes = [e for e in elements if e.get("kind") == "palette"]
    picked_font = rng.choice(fonts) if fonts else None
    picked_palette = rng.choice(palettes) if palettes else None

    # 3) Pick 4 interactive micro-motion / component elements (prioritize showcase-worthy ones with snippets!)
    motion_pool = [
        e for e in elements
        if e.get("kind") in ("motion", "component") and e.get("snippet")
    ]
    preferred = [e for e in motion_pool if e["slug"] in SHOWCASE_WORTHY_ELEMENTS]
    others = [e for e in motion_pool if e["slug"] not in SHOWCASE_WORTHY_ELEMENTS and e.get("kind") == "motion"]
    rng.shuffle(preferred)
    rng.shuffle(others)
    picked_elements = (preferred + others)[:4]

    # 4) Pick 4 visual sparks from the 738 Inspirations library (covering Motion + Web + 3D + Branding/Print)
    picked_insp: list[dict[str, Any]] = []
    if vibe.strip():
        v_hits = search_all(data, vibe, lib="inspirations", limit=8)
        by_id = {x["id"]: x for x in inspirations}
        pool = [by_id[h["slug"]] for h in v_hits if h["slug"] in by_id]
        rng.shuffle(pool)
        picked_insp.extend(pool[:2])
    used_ids = {x["id"] for x in picked_insp}
    for cat in ("Motion", "Web", "3D", "Branding"):
        if len(picked_insp) >= 4:
            break
        cands = [x for x in inspirations if x.get("category") == cat and x["id"] not in used_ids]
        if cands:
            pick = rng.choice(cands)
            picked_insp.append(pick)
            used_ids.add(pick["id"])

    # 5) Pick 2 Skill craft reminders (1 visual + 1 motion) + 1 Design Daily journal spark
    vis_skills = [sk for sk in skills if sk.get("category") == "visual"]
    mot_skills = [sk for sk in skills if sk.get("category") == "motion"]
    picked_skills = []
    if vis_skills:
        picked_skills.append(rng.choice(vis_skills))
    if mot_skills:
        picked_skills.append(rng.choice(mot_skills))
    picked_daily = rng.choice(daily) if daily else None

    # 6) Build Source-Aware 3-Tier Routing Plan!
    norm_sources = {s.strip().lower() for s in sources if s.strip()}
    # Aliases
    if "lark" in norm_sources:
        norm_sources.add("feishu")
    if "apple_photos" in norm_sources:
        norm_sources.add("photos")
    if "music" in norm_sources:
        norm_sources.add("netease")

    tier1_locked = []
    tier2_candidates = []
    tier3_freestyle = []

    by_style_slug = {s["slug"]: s for s in styles}
    by_elem_slug = {e["slug"]: e for e in elements}

    def resolve_alt(slug: str) -> str:
        if slug in by_style_slug:
            return f"{by_style_slug[slug]['name']} (styles:{slug})"
        if slug in by_elem_slug:
            return f"{by_elem_slug[slug]['name']} (elements:{slug})"
        return slug

    for sig in SIGNATURE_LIBRARY:
        matched = (not norm_sources) or any(src in norm_sources for src in sig["sources"])
        if not matched:
            continue
        alts = [resolve_alt(a) for a in sig.get("space_alternatives", [])]
        entry = {
            "slug": sig["slug"],
            "name": sig["name"],
            "sources": sig["sources"],
            "summary": sig["summary"],
            "space_alternatives": alts,
        }
        if sig["tier"] == 1:
            tier1_locked.append(entry)
        elif sig["tier"] == 2:
            # Suggest 1 randomized fresh SpaceDesign twist alongside our signature module!
            entry["random_fresh_twist"] = rng.choice(alts) if alts else ""
            tier2_candidates.append(entry)
        else:
            # Tier 3 open innovation: draw 3 fresh SpaceDesign directions + 2 visual sparks tailored to that zone!
            entry["fresh_directions"] = rng.sample(alts, k=min(3, len(alts))) if alts else []
            zone_q = " ".join(sig["tags"][:4])
            z_hits = search_all(data, zone_q, lib="inspirations", limit=12)
            rng.shuffle(z_hits)
            entry["fresh_sparks"] = [
                {"title": h["name"], "badge": h["badge"], "sourceUrl": h.get("sourceUrl", "")}
                for h in z_hits[:2]
            ]
            if sig["slug"] == "zone-finale-share-artifact":
                entry["recommended_share_cards"] = rng.sample(FINALE_CARD_ARCHETYPES, k=2)
            tier3_freestyle.append(entry)

    return {
        "seed": used_seed,
        "vibe_query": vibe or "(random creative dice)",
        "requested_sources": sorted(norm_sources),
        "global_art_directions": [
            {
                "slug": s["slug"],
                "name": s["name"],
                "platform": s.get("platformZh") or s.get("platform"),
                "tags": s.get("tags") or [],
                "swatches": s.get("swatches") or [],
                "bg": s.get("bg", ""),
                "primary": s.get("primary", ""),
                "subtitle": s.get("subtitle", ""),
                "cover": s.get("cover") or ((s.get("shots") or [""])[0]),
                "previewUrl": s.get("previewUrl", ""),
            }
            for s in picked_styles
        ],
        "typography_and_palette_bonus": {
            "font": {
                "slug": picked_font["slug"],
                "name": picked_font["name"],
                "fontFamily": picked_font.get("fontFamily", ""),
                "summary": picked_font.get("summary", ""),
            } if picked_font else None,
            "palette": {
                "slug": picked_palette["slug"],
                "name": picked_palette["name"],
                "swatches": picked_palette.get("swatches") or [],
                "summary": picked_palette.get("summary", ""),
            } if picked_palette else None,
        },
        "micro_interaction_pack": [
            {
                "slug": e["slug"],
                "name": e["name"],
                "kind": e.get("kindZh") or e.get("kind"),
                "summary": e.get("summary", ""),
                "guide": e.get("guide") or [],
                "thumb": e.get("thumb", ""),
                "previewUrl": e.get("previewUrl", ""),
                "inspect_cmd": f"python3 scripts/inspiration_hub.py --mode inspect --lib elements --slug {e['slug']}",
            }
            for e in picked_elements
        ],
        "visual_sparks": [
            {
                "id": x["id"],
                "title": x["title"],
                "category": x.get("categoryZh") or x.get("category"),
                "creator": x.get("creator", ""),
                "sourceUrl": x.get("sourceUrl", ""),
                "poster": x.get("poster", ""),
            }
            for x in picked_insp
        ],
        "craft_skills": [
            {
                "id": sk["id"],
                "name": sk["name"],
                "category": sk.get("categoryZh", ""),
                "author": sk.get("author", ""),
                "summary": sk.get("summary", ""),
            }
            for sk in picked_skills
        ],
        "design_journal_spark": picked_daily,
        "three_tier_scene_plan": {
            "tier1_native_defaults": tier1_locked,
            "tier2_signature_or_swap": tier2_candidates,
            "tier3_open_innovation": tier3_freestyle,
        },
    }


def inspect_item(data: dict[str, Any], lib: str, slug: str) -> dict[str, Any] | None:
    slug_l = slug.strip().lower()
    if lib == "signature":
        for item in SIGNATURE_LIBRARY:
            if item["slug"].lower() == slug_l:
                return {"lib": "signature", **item}
    elif lib == "styles":
        for s in data.get("styles", []):
            if str(s.get("slug", "")).lower() == slug_l:
                return {"lib": "styles", **s}
    elif lib == "elements":
        for e in data.get("elements", []):
            if str(e.get("slug", "")).lower() == slug_l:
                return {"lib": "elements", **e}
    elif lib == "skills":
        for sk in data.get("skills", []):
            if str(sk.get("id", "")).lower() == slug_l or str(sk.get("name", "")).lower() == slug_l:
                return {"lib": "skills", **sk}
    elif lib == "inspirations":
        for x in data.get("inspirations", []):
            if str(x.get("id", "")).lower() == slug_l:
                return {"lib": "inspirations", **x}
    elif lib == "daily":
        for d in data.get("daily", []):
            if str(d.get("code", "")).lower() == slug_l:
                return {"lib": "daily", **d}
    return None


def print_catalog(data: dict[str, Any], origin: str) -> None:
    styles = data.get("styles", [])
    elements = data.get("elements", [])
    insp = data.get("inspirations", [])
    skills = data.get("skills", [])
    daily = data.get("daily", [])

    print(f"=== SpaceDesign + Signature 灵感素材库总览 (source: {origin}) ===")
    print("官网: https://spacedesign.art/inspiration\n")
    print(f"1. 风格库 (styles)      : {len(styles)} 套  -> {dict(Counter(s.get('platformZh') for s in styles))}")
    print(f"2. 元素库 (elements)    : {len(elements)} 条  -> {dict(Counter(e.get('kindZh') for e in elements))}")
    print(f"3. 灵感库 (inspirations): {len(insp)} 条 -> {dict(Counter(i.get('categoryZh') for i in insp))}")
    print(f"4. Skill 库 (skills)    : {len(skills)} 条  -> {dict(Counter(k.get('categoryZh') for k in skills))}")
    print(f"5. 设计日刊 (daily)     : {len(daily)} 期")
    t1_n = sum(1 for x in SIGNATURE_LIBRARY if x["tier"] == 1)
    t2_n = sum(1 for x in SIGNATURE_LIBRARY if x["tier"] == 2)
    t3_n = sum(1 for x in SIGNATURE_LIBRARY if x["tier"] == 3)
    print(f"6. 三层创意路由配置 (signature): {len(SIGNATURE_LIBRARY)} 组 (Tier1 默认原生 {t1_n} / Tier2 可选参考 {t2_n} / Tier3 强推创新区 {t3_n})")
    print("\n代表性全站主视觉风格速查 (styles):")
    for bucket_name, slugs in [
        ("暖纸杂志/人文画册", ["aesop-botanical-web", "monocle-magazine-web", "anthropic-editorial-web", "ink-frost-notes-app", "gentler-streak-app"]),
        ("电影暗房/黑金摄影", ["a24-cinema-web", "leica-camera-web", "dazz-film-camera-app", "moonlitt-lunar-app", "linear-site-web"]),
        ("工业精密/先锋交互", ["teenage-hardware-web", "nothing-tech-web", "mdclock-flip-app", "flighty-radar-app", "elevenlabs-voice-web"]),
    ]:
        by_slug = {s["slug"]: s for s in styles}
        names = [f"{by_slug[k]['name']}({k})" for k in slugs if k in by_slug]
        print(f"  - {bucket_name}: {' | '.join(names)}")


def print_moodboard_text(mb: dict[str, Any], origin: str) -> None:
    print(f"=== 动态跨库混搭灵感简报 Moodboard v3.0 (seed={mb['seed']} | vibe={mb['vibe_query']} | data={origin}) ===\n")
    print("【底盘铁律（固定连贯河道，严禁破戒！）】")
    print("  - 全篇走单舞台连续暗景电影滚动引擎 (#cinemaStage + damp)；Act 01 深色生成式艺术画，Act 02–终章每幕必铺一张各不相同的清晰可辨浅景深用户实拍底图！")
    print("  - 严禁把全站锁成一套纯白/纯米白方框 PPT 模板！下面从 SpaceDesign 四大库抽出的风格/元素/灵感，应【跨幕融合】到不同篇章里，让每一幕都有新鲜视觉语法！\n")
    print("【一、本次跨库提取的风格 DNA 拼盘（融合其配色点睛、排版与器物质感，而非整站套死单一背景）】")
    for idx, s in enumerate(mb["global_art_directions"], 1):
        sw = " ".join(s["swatches"][:5])
        print(f"  {idx}. {s['name']} [{s['platform']}]  (slug: {s['slug']})")
        print(f"     色板: {sw}  |  标签: {' · '.join(s['tags'])}")
        print(f"     气质: {s['subtitle']}")
        if s["previewUrl"]:
            print(f"     预览: {s['previewUrl']}")

    tp = mb["typography_and_palette_bonus"]
    if tp.get("font") or tp.get("palette"):
        print("\n【二、字体与辅助色板灵感加料】")
        if tp.get("font"):
            f = tp["font"]
            print(f"  - 字体: {f['name']} (`{f['fontFamily']}`) — {f['summary']}")
        if tp.get("palette"):
            p = tp["palette"]
            print(f"  - 备选色板: {p['name']} ({' '.join(p['swatches'])}) — {p['summary']}")

    print("\n【三、推荐微交互元素包（均含 guide 避坑细则 + 现成 CSS/HTML 代码片段）】")
    for e in mb["micro_interaction_pack"]:
        print(f"  - [{e['kind']}] {e['name']} (`{e['slug']}`): {e['summary']}")
        if e["guide"]:
            print(f"    要点: {e['guide'][0]}")

    print("\n【四、738 灵感库视觉火花（可做动效/构图参考）】")
    for x in mb["visual_sparks"]:
        print(f"  - [{x['category']}] {x['title']} ({x['creator']}) -> {x['sourceUrl']}")

    print("\n【五、按三层架构路由你的数据源】")
    plan = mb["three_tier_scene_plan"]
    if plan["tier1_native_defaults"]:
        print("  ▶ Tier 1 · 经典原生平台还原（默认沿用，已双端打磨成熟）：")
        for it in plan["tier1_native_defaults"]:
            print(f"    · {it['name']} ({'/'.join(it['sources'])}) — {it['summary'][:68]}...")
    if plan["tier2_signature_or_swap"]:
        print("  ▶ Tier 2 · 招牌参考素材之一（可沿用，也可换成右侧 SpaceDesign 新创意）：")
        for it in plan["tier2_signature_or_swap"]:
            print(f"    · {it['name']} ({'/'.join(it['sources'])})")
            print(f"      ↳ 本次随机新思路备选: {it['random_fresh_twist']}")
    if plan["tier3_open_innovation"]:
        print("  ▶ Tier 3 · 强推随机创新区（甩开旧模子、每次从 SpaceDesign 重新发明！）：")
        for it in plan["tier3_open_innovation"]:
            print(f"    · {it['name']}:")
            if it.get("recommended_share_cards"):
                for sc in it["recommended_share_cards"]:
                    print(f"      ★ 分享卡推荐原型: {sc['name']} — {sc['vibe']}")
            if it.get("fresh_directions"):
                print(f"      ↳ 推荐风格/元素混搭: {' | '.join(it['fresh_directions'])}")
            for sp in it.get("fresh_sparks", []):
                print(f"      ↳ 灵感火花: {sp['title']} [{sp['badge']}] {sp['sourceUrl']}")

    if mb.get("craft_skills"):
        print("\n【六、设计审美与动效法则提醒】")
        for sk in mb["craft_skills"]:
            print(f"  - {sk['name']} ({sk['author']}): {sk['summary']}")
    if mb.get("design_journal_spark"):
        dj = mb["design_journal_spark"]
        print(f"  - 设计日刊 {dj.get('vol','')}: {dj.get('title','')} — {dj.get('summary','')[:90]}...")

    print("\n提示：用 `--mode inspect --lib <styles|elements|skills|signature> --slug <slug>` 提取完整 `agentText` 与 CSS/HTML 代码片段！")


def print_search_text(hits: list[dict[str, Any]], query: str, origin: str) -> None:
    print(f"=== 检索结果: \"{query}\" (共命中 {len(hits)} 条 | data={origin}) ===\n")
    if not hits:
        print("未找到直接匹配项，可尝试更宽泛的氛围词（如：胶片、杂志、极简、暗黑、音乐、时钟、地图、液态玻璃、3D、工业）。")
        return
    for idx, h in enumerate(hits, 1):
        sw = f" | 色板: {' '.join(h['swatches'][:5])}" if h.get("swatches") else ""
        snip = " | 含代码片段" if h.get("hasSnippet") else ""
        print(f"{idx:2d}. [{h['badge']}] {h['name']}  (lib={h['lib']}, slug={h['slug']}{snip})")
        print(f"    {h['summary']}{sw}")
        url = h.get("previewUrl") or h.get("sourceUrl")
        if url:
            print(f"    参考: {url}")
        if h["lib"] in ("styles", "elements", "skills", "signature", "daily"):
            print(f"    提取: python3 scripts/inspiration_hub.py --mode inspect --lib {h['lib']} --slug {h['slug']}")


def print_inspect_text(item: dict[str, Any]) -> None:
    print(f"=== 素材详情 [{item['lib']}:{item.get('slug') or item.get('id') or item.get('code')}] ===")
    print(f"名称: {item.get('name') or item.get('title')}")
    if item.get("tier_label"):
        print(f"分层: {item['tier_label']}")
    if item.get("swatches"):
        print(f"色板: {' · '.join(item['swatches'])}")
    if item.get("fontFamily"):
        print(f"字体: {item['fontFamily']}")
    if item.get("previewUrl") or item.get("sourceUrl") or item.get("url"):
        print(f"链接: {item.get('previewUrl') or item.get('sourceUrl') or item.get('url')}")
    if item.get("summary") or item.get("subtitle"):
        print(f"\n说明:\n{item.get('summary') or item.get('subtitle')}")
    if item.get("guide"):
        print("\n工艺要点 (Guide):")
        for g in item["guide"]:
            print(f"  - {g}")
    if item.get("space_alternatives"):
        print(f"\n可替代/混搭的 SpaceDesign 素材: {', '.join(item['space_alternatives'])}")
    if item.get("agentText"):
        print(f"\n--- Agent 风格指令 (agentText) ---\n{item['agentText']}")
    if item.get("snippet"):
        print(f"\n--- 可改造代码片段 (snippet) ---\n{item['snippet']}")


def render_visual_sheet(mb: dict[str, Any], out_path: str, offline: bool = False) -> str | None:
    """Compose a real visual Moodboard (JPG via Pillow if available, else zero-dep HTML visual board!)."""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    def write_html_board(html_path: Path) -> str:
        import html as _h
        styles = mb.get("global_art_directions") or []
        elems = mb.get("micro_interaction_pack") or []
        sparks = mb.get("visual_sparks") or []

        def swatch_bar(swatches: list[str]) -> str:
            return "".join(
                f'<span class="sw" style="background:{_h.escape(c)}" title="{_h.escape(c)}"></span>'
                for c in (swatches or [])[:6]
            )

        def style_card(s: dict[str, Any]) -> str:
            img = f'<img src="{_h.escape(s["cover"])}" alt="" loading="lazy" />' if s.get("cover") and not offline else f'<div class="sw-hero">{swatch_bar(s.get("swatches"))}</div>'
            link = f'<a href="{_h.escape(s["previewUrl"])}" target="_blank">在线预览 ↗</a>' if s.get("previewUrl") else ""
            return f"""<div class="card">
              <div class="media">{img}</div>
              <div class="meta">
                <div class="title">{_h.escape(s['name'])} <code>{_h.escape(s['slug'])}</code></div>
                <div class="desc">{_h.escape(s.get('subtitle','')[:80])}</div>
                <div class="foot"><div class="sws">{swatch_bar(s.get('swatches'))}</div>{link}</div>
              </div>
            </div>"""

        def elem_card(e: dict[str, Any]) -> str:
            img = f'<img src="{_h.escape(e["thumb"])}" alt="" loading="lazy" />' if e.get("thumb") and not offline else '<div class="sw-hero">CODE SNIPPET</div>'
            link = f'<a href="{_h.escape(e["previewUrl"])}" target="_blank">看动效 ↗</a>' if e.get("previewUrl") else ""
            return f"""<div class="card sm">
              <div class="media">{img}</div>
              <div class="meta">
                <div class="title">{_h.escape(e['name'])}</div>
                <div class="desc">{_h.escape(e.get('summary','')[:68])}</div>
                <div class="foot"><code>elements:{_h.escape(e['slug'])}</code>{link}</div>
              </div>
            </div>"""

        def spark_card(sp: dict[str, Any]) -> str:
            img = f'<img src="{_h.escape(sp["poster"])}" alt="" loading="lazy" />' if sp.get("poster") and not offline else '<div class="sw-hero">SPARK</div>'
            link = f'<a href="{_h.escape(sp["sourceUrl"])}" target="_blank">原帖 ↗</a>' if sp.get("sourceUrl") else ""
            return f"""<div class="card sm">
              <div class="media">{img}</div>
              <div class="meta">
                <div class="title">{_h.escape(sp['title'])}</div>
                <div class="foot"><span>{_h.escape(sp.get('category',''))} · {_h.escape(sp.get('creator',''))}</span>{link}</div>
              </div>
            </div>"""

        doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SpaceDesign 跨库混搭视觉灵感板 · seed={mb['seed']}</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#0d0e13;color:#f5f2eb;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;padding:28px 34px 48px}}
  h1{{font-size:24px;font-weight:700;letter-spacing:-.02em}}
  .sub{{margin-top:6px;font-size:13px;color:#9aa3b5}}
  h2{{margin:26px 0 12px;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#f5c26b}}
  .g3{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}}
  .g4{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}
  .card{{background:#161822;border:1px solid rgba(255,255,255,.1);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}}
  .media{{height:190px;background:#101219;overflow:hidden;position:relative}}
  .card.sm .media{{height:150px}}
  .media img{{width:100%;height:100%;object-fit:cover;display:block}}
  .sw-hero{{width:100%;height:100%;display:flex;align-items:center;justify-content:center;gap:8px;font-size:12px;color:#9aa3b5}}
  .meta{{padding:12px 14px;display:flex;flex-direction:column;gap:6px;flex:1}}
  .title{{font-size:14px;font-weight:600;line-height:1.35}}
  .title code,.foot code{{font-size:11px;color:#9aa3b5;background:rgba(255,255,255,.06);padding:2px 6px;border-radius:4px}}
  .desc{{font-size:12px;color:#aeb6c6;line-height:1.45;flex:1}}
  .foot{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:4px;font-size:12px;color:#8e97a8}}
  .sws{{display:flex;gap:5px}}
  .sw{{width:16px;height:16px;border-radius:4px;border:1px solid rgba(255,255,255,.22);display:inline-block}}
  a{{color:#f5c26b;text-decoration:none;white-space:nowrap}}
  a:hover{{text-decoration:underline}}
</style></head><body>
  <h1>SpaceDesign 跨库混搭视觉灵感板 · seed={mb['seed']}</h1>
  <div class="sub">底盘固定：全幕次用户实拍浅景深电影滚动 · 下方风格/元素/灵感跨幕自由融合，告别纯文字盲选与单一方框模板</div>
  <h2>01 · 风格库 DNA（配色 / 材质 / 排版灵感）</h2>
  <div class="g3">{"".join(style_card(s) for s in styles[:3])}</div>
  <h2>02 · 元素库微交互（均含现成 CSS/HTML 代码片段，分幕融入）</h2>
  <div class="g4">{"".join(elem_card(e) for e in elems[:4])}</div>
  <h2>03 · 738 灵感库视觉火花（动效 / 3D / 网页 / 品牌脑洞）</h2>
  <div class="g4">{"".join(spark_card(sp) for sp in sparks[:4])}</div>
</body></html>"""
        html_path.write_text(doc, encoding="utf-8")
        return str(html_path)

    if p.suffix.lower() in (".html", ".htm"):
        return write_html_board(p)

    try:
        import io
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError:
        return write_html_board(p.with_suffix(".html"))

    W, H = 1440, 980
    canvas = Image.new("RGB", (W, H), (14, 15, 20))
    draw = ImageDraw.Draw(canvas)

    # Try macOS/Linux CJK-capable font for crisp labels
    def load_font(sz: int):
        for fp in [
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/Helvetica.ttc",
        ]:
            if os.path.exists(fp):
                try:
                    return ImageFont.truetype(fp, sz)
                except Exception:
                    pass
        return ImageFont.load_default()

    f_title = load_font(22)
    f_sub = load_font(14)
    f_tag = load_font(12)

    def hex_rgb(hx: str, default=(40, 44, 56)) -> tuple[int, int, int]:
        hx = (hx or "").strip().lstrip("#")
        if len(hx) == 6:
            try:
                return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
            except ValueError:
                pass
        return default

    def fetch_img(url: str, tw: int, th: int, swatches: list[str] | None = None) -> Image.Image:
        if url and not offline:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "what-i-did-this-year-skill/3.0"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    im = Image.open(io.BytesIO(r.read())).convert("RGB")
                return ImageOps.fit(im, (tw, th), Image.Resampling.LANCZOS)
            except Exception:
                pass
        # Clean graphic swatch fallback if offline or thumbnail unavailable
        tile = Image.new("RGB", (tw, th), hex_rgb((swatches or ["#1D202A"])[0]))
        td = ImageDraw.Draw(tile)
        cols = [hex_rgb(c) for c in (swatches or ["#2B3040", "#F5B356", "#38BDF8"])[:4]]
        if len(cols) > 1:
            bw = tw // len(cols)
            for idx, col in enumerate(cols):
                td.rectangle([idx * bw, 0, (idx + 1) * bw, th], fill=col)
        return tile

    draw.text((36, 22), f"SpaceDesign 跨库混搭视觉灵感拼板 · seed={mb['seed']}", fill=(248, 245, 238), font=f_title)
    draw.text((36, 54), "底盘固定：全幕次用户实拍浅景深电影滚动  |  下方样式/元素/灵感跨幕融合，绝不整站套死单一方框模板", fill=(166, 174, 190), font=f_sub)

    # Row 1: 3 Style DNA Covers
    draw.text((36, 88), "01 · 风格库 DNA（配色 / 材质 / 排版灵感）", fill=(245, 194, 107), font=f_sub)
    styles = mb.get("global_art_directions") or []
    card_w, card_h, gap = 436, 250, 30
    for i, s in enumerate(styles[:3]):
        x = 36 + i * (card_w + gap)
        y = 114
        img = fetch_img(s.get("cover", ""), card_w, 186, s.get("swatches"))
        canvas.paste(img, (x, y))
        draw.rectangle([x, y, x + card_w, y + card_h], outline=(62, 68, 84), width=1)
        draw.rectangle([x, y + 186, x + card_w, y + card_h], fill=(22, 24, 32))
        draw.text((x + 12, y + 194), f"{s['name']} ({s['slug']})"[:34], fill=(245, 243, 238), font=f_sub)
        # Swatch chips
        for si, sw in enumerate((s.get("swatches") or [])[:5]):
            sx = x + 12 + si * 28
            draw.rounded_rectangle([sx, y + 220, sx + 22, y + 238], radius=4, fill=hex_rgb(sw), outline=(90, 96, 112))

    # Row 2: 4 Micro-Interaction Elements (with CSS/HTML snippets)
    draw.text((36, 386), "02 · 元素库微交互（自带 CSS/HTML 代码片段，分幕融入）", fill=(245, 194, 107), font=f_sub)
    elems = mb.get("micro_interaction_pack") or []
    ew, eh, egap = 322, 214, 26
    for i, e in enumerate(elems[:4]):
        x = 36 + i * (ew + egap)
        y = 412
        img = fetch_img(e.get("thumb", ""), ew, 152, ["#1E2230", "#3B82F6", "#F59E0B"])
        canvas.paste(img, (x, y))
        draw.rectangle([x, y, x + ew, y + eh], outline=(62, 68, 84), width=1)
        draw.rectangle([x, y + 152, x + ew, y + eh], fill=(22, 24, 32))
        draw.text((x + 10, y + 160), f"{e['name']}"[:20], fill=(245, 243, 238), font=f_sub)
        draw.text((x + 10, y + 184), f"elements:{e['slug']}"[:32], fill=(150, 160, 178), font=f_tag)

    # Row 3: 4 Visual Inspiration Sparks (from 738 library)
    draw.text((36, 650), "03 · 738 灵感库视觉火花（动效 / 3D / 网页 / 品牌脑洞）", fill=(245, 194, 107), font=f_sub)
    sparks = mb.get("visual_sparks") or []
    for i, sp in enumerate(sparks[:4]):
        x = 36 + i * (ew + egap)
        y = 676
        img = fetch_img(sp.get("poster", ""), ew, 198, ["#1B1F2E", "#E11D48", "#38BDF8"])
        canvas.paste(img, (x, y))
        draw.rectangle([x, y, x + ew, y + 258], outline=(62, 68, 84), width=1)
        draw.rectangle([x, y + 198, x + ew, y + 258], fill=(22, 24, 32))
        draw.text((x + 10, y + 206), f"{sp['title']}"[:24], fill=(245, 243, 238), font=f_sub)
        draw.text((x + 10, y + 230), f"[{sp.get('category','')}] {sp.get('creator','')}"[:32], fill=(150, 160, 178), font=f_tag)

    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(p, quality=88)
    return str(p)


def main() -> int:
    ap = argparse.ArgumentParser(description="SpaceDesign + Signature Inspiration Hub for what-i-did-this-year")
    ap.add_argument("--mode", choices=["moodboard", "search", "inspect", "catalog"], default="moodboard")
    ap.add_argument("--sources", default="", help="Comma-separated user opted-in sources (e.g. photos,bilibili,wechat,feishu,netease,github)")
    ap.add_argument("--vibe", default="", help="Optional vibe keywords for moodboard (e.g. '杂志 胶片' or '瑞士 工业')")
    ap.add_argument("--seed", type=int, default=None, help="Optional random seed for reproducible moodboard")
    ap.add_argument("--count", type=int, default=3, help="Number of global style directions in moodboard (default 3)")
    ap.add_argument("--visual-sheet", default="", help="Optional output JPG path to compose a real visual collage of sampled styles/elements/inspirations")
    ap.add_argument("--query", default="", help="Search query for --mode search")
    ap.add_argument("--lib", choices=["all", "styles", "elements", "inspirations", "skills", "signature", "daily"], default="all")
    ap.add_argument("--slug", default="", help="Item slug/id/code for --mode inspect")
    ap.add_argument("--limit", type=int, default=10, help="Max results for --mode search")
    ap.add_argument("--offline", action="store_true", help="Force bundled offline snapshot without network request")
    ap.add_argument("--refresh", action="store_true", help="Bypass 24h local cache and fetch fresh catalogs from spacedesign.art")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = ap.parse_args()

    data, origin = load_catalog(offline=args.offline, refresh=args.refresh)

    if args.mode == "catalog":
        if args.json:
            out = {
                "origin": origin,
                "source": "https://spacedesign.art",
                "counts": {
                    "styles": len(data.get("styles", [])),
                    "elements": len(data.get("elements", [])),
                    "inspirations": len(data.get("inspirations", [])),
                    "skills": len(data.get("skills", [])),
                    "daily": len(data.get("daily", [])),
                    "signature": len(SIGNATURE_LIBRARY),
                },
            }
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print_catalog(data, origin)
        return 0

    if args.mode == "moodboard":
        sources = [s.strip() for s in args.sources.split(",") if s.strip()]
        mb = build_moodboard(data, sources=sources, vibe=args.vibe, seed=args.seed, style_count=max(1, min(args.count, 6)))
        sheet_saved = None
        if args.visual_sheet.strip():
            sheet_saved = render_visual_sheet(mb, args.visual_sheet.strip(), offline=args.offline)
            mb["visual_sheet"] = sheet_saved
        if args.json:
            print(json.dumps({"origin": origin, **mb}, ensure_ascii=False, indent=2))
        else:
            print_moodboard_text(mb, origin)
            if sheet_saved:
                print(f"\n可视化灵感拼板已生成: {sheet_saved}")
        return 0

    if args.mode == "search":
        if not args.query.strip():
            print("ERROR: --mode search requires --query", file=sys.stderr)
            return 2
        hits = search_all(data, query=args.query, lib=args.lib, limit=args.limit)
        if args.json:
            print(json.dumps({"origin": origin, "query": args.query, "hits": hits}, ensure_ascii=False, indent=2))
        else:
            print_search_text(hits, args.query, origin)
        return 0

    if args.mode == "inspect":
        if not args.slug.strip() or args.lib == "all":
            print("ERROR: --mode inspect requires --lib <styles|elements|skills|signature|inspirations|daily> and --slug <id>", file=sys.stderr)
            return 2
        item = inspect_item(data, lib=args.lib, slug=args.slug)
        if not item:
            print(f"ERROR: Item not found: lib={args.lib}, slug={args.slug}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps({"origin": origin, "item": item}, ensure_ascii=False, indent=2))
        else:
            print_inspect_text(item)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
