#!/usr/bin/env python3
"""
check_copy.py — Deterministic Chinese De-AI & Editorial Copy Gate for `what-i-did-this-year` (今年干了啥).
Combines hard bans from `moment-editorial/references/de-ai-checklist.md`,
`huoren-polish/scripts/ai_smell_check.py`, and `human-writing/scripts/check_prose.py`.
Pure Python 3.9+ stdlib (zero external dependencies).

Usage:
  python3 check_copy.py --story runs/2026/story.json --text
  python3 check_copy.py --file draft.md --text
  python3 check_copy.py --story runs/2026/story.json --json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
NUM_GROUP_RE = re.compile(r"\d+(?:[.,]\d+)?")

# ---------------------------------------------------------------------------
# Hard Ban Rules: (category, name, regex, tip)
# Any hit sets hard_violations > 0 and exits with status 1.
# ---------------------------------------------------------------------------
HARD_RULES: List[Tuple[str, str, re.Pattern[str], str]] = [
    # 1. 伪文艺年终总结鸡汤词
    (
        "fake_lyric",
        "伪文艺鸡汤词",
        re.compile(
            r"安放|抵达|微光|褶皱|丰盈|滚烫|救赎|温柔以待|烟火气|松弛感|治愈|"
            r"星辰大海|奔赴山海|不负韶华|双向奔赴|闪闪发光|人间值得|岁岁年年|向阳而生"
        ),
        "删掉伪文艺抒情词，改写具体动作、物件或事实",
    ),
    (
        "fake_lyric",
        "抽象名词配具体动词抒情",
        re.compile(
            r"(?:时间|岁月|时光|生活|焦虑|孤独|回忆)(?:悄悄|默默|轻轻|温柔地)?(?:保管|收藏|磨平|抚平|长出|写下|刻下|留住)"
        ),
        "删掉抽象抒情比喻，直接写具体发生过的事",
    ),
    # 2. 官腔、黑话与宏大开场
    (
        "cliche_jargon",
        "官腔过渡与结语",
        re.compile(
            r"总而言之|综上所述|值得注意的是|需要指出的是|不可否认|毋庸置疑|众所周知|"
            r"不难发现|显而易见|归根结底|毫无疑问|从长远来看|先说结论|说白了|说穿了"
        ),
        "砍掉官腔过渡词，直接陈述事实",
    ),
    (
        "cliche_jargon",
        "宏大开场与模板词",
        re.compile(
            r"在当今[^，。！？\n]{0,16}(?:时代|社会|世界)|"
            r"随着[^，。！？\n]{1,18}的(?:不断|快速|持续)?(?:发展|普及|演进|兴起)|"
            r"开启[^，。！？\n]{0,8}新篇章|迈入新阶段|打开[^，。！？\n]{0,8}新大门"
        ),
        "删掉作文式宏大铺垫，冷启动切入具体场景",
    ),
    (
        "cliche_jargon",
        "职场与互联网黑话",
        re.compile(
            r"赋能|抓手|闭环|底层逻辑|顶层设计|全链路|颗粒度|组合拳|降本增效|"
            r"认知升级|认知跃迁|方法论|体系化|多维度|全方位|立体化|深度沉淀|高效协同|迭代升级|破局"
        ),
        "把黑话翻译成具体动作和结果",
    ),
    # 3. 翻案腔与欧化对举
    (
        "pivot_template",
        "翻案腔/欧化对举",
        re.compile(
            r"(?:并不是|并非|不再是|不是)[^。！？\n]{1,42}[，,、]?\s*而是|"
            r"不(?:仅仅|仅|只|单)是[^。！？\n]{1,42}[，,、]?\s*(?:更|而)是|"
            r"不在于[^。！？\n]{1,42}[，,、]?\s*而在于|"
            r"与其说[^。！？\n]{1,36}[，,、]?\s*(?:倒)?不如(?:说)?|"
            r"(?:看似|表面上?)[^。！？\n]{1,36}[，,、]?\s*(?:实则|其实|实际)|"
            r"[^，。！？\n]{1,12}不重要[，,]?\s*(?:重要|要紧)的是|"
            r"说到底"
        ),
        "删掉翻案腔结构，直接说出真正想表达的判断",
    ),
    (
        "pivot_template",
        "机械并列/端水结构",
        re.compile(
            r"一方面[^。！？\n]{1,45}另一方面|"
            r"不仅[^，。！？\n]{1,28}[，,、]?\s*而且|"
            r"扮演着[^，。！？\n]{1,14}角色"
        ),
        "拆成干净直陈短句，避免端水句型与翻译腔",
    ),
    # 4. 自媒体口播说书腔与模型口头禅
    (
        "oral_hype",
        "自媒体口播说书词",
        re.compile(
            r"正听得飘|反手就是|照头就是|居然|竟然|简直|偏偏|尴尬的是|"
            r"更离谱的是|更意外的是|让人没想到的是|情绪价值|正反馈拉满|"
            r"夸到心坎里|被精准接住|还顺手|一时分不清|唯一美中不足的是"
        ),
        "清掉口播评书腔与廉价测评词，改用平静白描",
    ),
    # 5. 标点与结尾禁令
    (
        "punctuation_structure",
        "戏剧化破折号",
        re.compile(r"——|—{2,}|(?<=[\u4e00-\u9fff])—(?=[\u4e00-\u9fff])"),
        "正文禁用破折号，改用逗号、句号或直接断句",
    ),
    (
        "punctuation_structure",
        "结论提示冒号",
        re.compile(
            r"(?:真相是|现实是|关键在于|核心在于|核心是|重点是|答案是|结果是|问题是|秘密在于)\s*[：:]"
        ),
        "删掉预告冒号，直接把结论说出来",
    ),
    (
        "punctuation_structure",
        "号召/互动式结尾",
        re.compile(r"让我们[^。！？\n]{0,28}吧|你觉得呢[？?]?|评论区告诉我|欢迎留言"),
        "删掉强行号召或互动尾巴，停在事实或淡淡一句自白上",
    ),
    (
        "punctuation_structure",
        "绕口双重否定",
        re.compile(r"根本谈不上不|未尝不是没有|不得不说不|无不体现"),
        "改用正面直白口语",
    ),
]


def extract_story_segments(story: Dict[str, Any]) -> List[Tuple[str, str, str]]:
    """
    Return list of (field_path, text, kind) from story.json.
    kind: 'prose' | 'title' | 'short'
    Note: Direct user verbatim quotes (`chapters[].quote`) are skipped from hard bans
    because authentic user quotes must not be rewritten.
    """
    segs: List[Tuple[str, str, str]] = []

    def add(path: str, val: Any, kind: str = "prose") -> None:
        if isinstance(val, str) and val.strip():
            segs.append((path, val.strip(), kind))

    hero = story.get("hero") or {}
    add("hero.title", hero.get("title"), "title")
    add("hero.subtitle", hero.get("subtitle"), "short")

    for i, ch in enumerate(story.get("chapters") or []):
        cid = ch.get("id") or f"ch-{i+1}"
        add(f"chapters[{cid}].title", ch.get("title"), "title")
        add(f"chapters[{cid}].narrative", ch.get("narrative"), "prose")
        for j, m in enumerate(ch.get("media") or []):
            add(f"chapters[{cid}].media[{j}].caption", m.get("caption"), "short")

    heatmap = story.get("heatmap") or {}
    add("heatmap.title", heatmap.get("title"), "title")
    add("heatmap.summary", heatmap.get("summary"), "prose")

    shelf = story.get("shelf") or {}
    add("shelf.title", shelf.get("title"), "title")
    add("shelf.subtitle", shelf.get("subtitle"), "short")
    for j, item in enumerate(shelf.get("items") or []):
        add(f"shelf.items[{j}].back", item.get("back"), "prose")

    finale = story.get("finale") or {}
    add("finale.title", finale.get("title"), "title")
    add("finale.summary", finale.get("summary"), "prose")
    add("finale.persona_tag", finale.get("persona_tag"), "short")
    add("finale.signoff", finale.get("signoff"), "short")

    cards = story.get("share_cards") or {}
    for k, v in cards.items():
        add(f"share_cards.{k}", v, "short")

    return segs


def check_segments(segments: List[Tuple[str, str, str]]) -> Dict[str, Any]:
    hard_hits: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    all_sentence_lens: List[int] = []

    for field, text, kind in segments:
        # Hard rules
        for cat, name, pat, tip in HARD_RULES:
            for m in pat.finditer(text):
                hard_hits.append({
                    "field": field,
                    "category": cat,
                    "rule": name,
                    "match": m.group(0),
                    "tip": tip,
                    "context": text[max(0, m.start() - 14) : min(len(text), m.end() + 14)],
                })

        # Symmetric 3-clause parallelism check
        clauses = [c.strip() for c in re.split(r"[，,；;、。！？!?]", text) if len(CJK_RE.findall(c)) >= 4]
        if len(clauses) >= 3:
            for i in range(len(clauses) - 2):
                trip = clauses[i : i + 3]
                lens = [len(CJK_RE.findall(c)) for c in trip]
                same_prefix2 = len({c[:2] for c in trip}) == 1
                identical_long = len(set(lens)) == 1 and lens[0] >= 6
                if same_prefix2 or identical_long:
                    hard_hits.append({
                        "field": field,
                        "category": "punctuation_structure",
                        "rule": "工整三项排比",
                        "match": " / ".join(trip),
                        "tip": "打破工整三连排比，保留最有力的 1–2 个具体细节",
                        "context": text[:60],
                    })
                    break

        # Soft warnings for prose paragraphs
        if kind == "prose":
            # Breathless clause check (> 34 CJK chars without punctuation)
            for c in clauses:
                cjk_n = len(CJK_RE.findall(c))
                if cjk_n > 34:
                    warnings.append({
                        "field": field,
                        "rule": "超长憋气分句",
                        "detail": f"无标点分句达 {cjk_n} 字（建议 <= 34 字）：{c[:32]}…",
                    })
            # Numeric density check (let telemetry cards carry numbers!)
            nums = NUM_GROUP_RE.findall(text)
            if len(nums) >= 4:
                warnings.append({
                    "field": field,
                    "rule": "正文数字过密",
                    "detail": f"单段正文出现 {len(nums)} 组数字（{', '.join(nums[:5])}），建议把过程数字移到 telemetry 角标，正文只留 1–2 组反差数字",
                })
            # Collect sentence lengths for rhythm variance
            sents = [s.strip() for s in re.split(r"[。！？!?]+", text) if len(CJK_RE.findall(s)) >= 3]
            for s in sents:
                all_sentence_lens.append(len(CJK_RE.findall(s)))

    # Global sentence length rhythm check
    if len(all_sentence_lens) >= 6:
        mean = sum(all_sentence_lens) / len(all_sentence_lens)
        std = math.sqrt(sum((x - mean) ** 2 for x in all_sentence_lens) / len(all_sentence_lens))
        if std < 4.0 and 16 <= mean <= 36:
            warnings.append({
                "field": "_global",
                "rule": "句长过于均匀",
                "detail": f"全篇正文句长标准差仅 {std:.1f}（均值 {mean:.1f} 字），建议穿插 4–8 字短停顿句拉出节奏感",
            })

    return {
        "passed": len(hard_hits) == 0,
        "segments_checked": len(segments),
        "hard_violations": len(hard_hits),
        "warnings_count": len(warnings),
        "hard_hits": hard_hits,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="De-AI copy gate for what-i-did-this-year.")
    ap.add_argument("--story", type=Path, help="Path to story.json")
    ap.add_argument("--file", type=Path, help="Path to plain text or markdown file")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    ap.add_argument("--text", action="store_true", help="Output readable report (default)")
    args = ap.parse_args()

    if not args.story and not args.file:
        ap.error("Provide --story <story.json> or --file <draft.md>")

    if args.story:
        story = json.loads(args.story.read_text(encoding="utf-8"))
        segments = extract_story_segments(story)
    else:
        raw = args.file.read_text(encoding="utf-8")
        segments = [
            (f"line:{i}", line.strip(), "prose")
            for i, line in enumerate(raw.splitlines(), start=1)
            if line.strip() and not line.strip().startswith("#")
        ]

    report = check_segments(segments)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS (0 硬违规)" if report["passed"] else f"FAIL ({report['hard_violations']} 处硬违规)"
        print(f"=== 去 AI 味文案质检结果：{status} ===")
        print(f"检查字段数：{report['segments_checked']} | 硬违规：{report['hard_violations']} | 节奏提醒：{report['warnings_count']}")
        if report["hard_hits"]:
            print("\n[硬违规 — 必须修改清零]")
            for idx, h in enumerate(report["hard_hits"], start=1):
                print(f"  {idx}. [{h['field']}] {h['rule']} -> 命中「{h['match']}」")
                print(f"     上下文：{h['context']}")
                print(f"     改法：{h['tip']}")
        if report["warnings"]:
            print("\n[节奏与密度提醒]")
            for idx, w in enumerate(report["warnings"], start=1):
                print(f"  {idx}. [{w['field']}] {w['rule']}：{w['detail']}")

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
