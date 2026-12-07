#!/usr/bin/env python3
"""
check_env.py — Non-intrusive readiness, dependency & risk checker for explicitly selected
`what-i-did-this-year` (今年干了啥) data sources.
Pure Python 3.9+ stdlib. Never mutates user data or installs dependencies automatically.

Usage:
  python3 check_env.py --sources photos,ai_agents,notes,browser,github,feishu,wechat,apple_health
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

ALL_SOURCES = [
    "photos",
    "ai_agents",
    "notes",
    "browser",
    "github",
    "feishu",
    "wechat",
    "weibo",
    "apple_health",
    "douban",
    "bilibili",
    "youtube",
    "weread",
    "netease",
]


def run_quick(cmd: List[str], timeout: int = 5) -> Dict[str, Any]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return {"ok": r.returncode == 0, "rc": r.returncode, "out": (r.stdout + "\n" + r.stderr).strip()}
    except subprocess.TimeoutExpired:
        return {"ok": False, "rc": -1, "out": "TIMEOUT"}
    except Exception as exc:
        return {"ok": False, "rc": -2, "out": str(exc)}


def detect_browser_tools() -> List[str]:
    """Neutrally detect any locally available browser-automation CLI (never mandates a specific one)."""
    found: List[str] = []
    for tool in ("ego-browser", "playwright", "google-chrome", "chromium"):
        if shutil.which(tool):
            found.append(tool)
    if Path("/Applications/Google Chrome.app").exists() and "Chrome.app" not in found:
        found.append("Chrome.app")
    return found


def check_photos() -> Dict[str, Any]:
    sqlite_path = Path("~/Pictures/Photos Library.photoslibrary/database/Photos.sqlite").expanduser()
    direct_ok = False
    if sqlite_path.exists():
        try:
            with open(sqlite_path, "rb") as f:
                f.read(16)
            direct_ok = True
        except PermissionError:
            direct_ok = False

    if direct_ok:
        return {
            "status": "READY",
            "mode": "direct_sqlite",
            "risk": "low",
            "detail": "已具备完全磁盘访问权限，可直接高速只读 Photos.sqlite（零外部依赖）",
            "action": None,
            "fallback": "也可直接把 15–28 张精选照片拖入对话或放进 runs/<YEAR>/raw/manual_media/",
        }

    if shutil.which("osascript"):
        r = run_quick(
            [
                "osascript",
                "-e",
                "with timeout of 4 seconds",
                "-e",
                'tell application "Photos" to count of albums',
                "-e",
                "end timeout",
            ],
            timeout=6,
        )
        if r["ok"]:
            return {
                "status": "READY",
                "mode": "applescript",
                "risk": "low",
                "detail": f"已获 macOS「照片」自动化权限（检测到 {r['out'].strip()} 个相册，零外部依赖）",
                "action": None,
                "fallback": "也可直接提供精选照片文件夹",
            }
        return {
            "status": "NEED_AUTH",
            "mode": "applescript_or_fda",
            "risk": "low",
            "detail": "尚未获得 macOS「照片」自动化权限（纯本机只读，无需安装任何软件）",
            "action": "先向用户说明只读用途，再触发一次「照片」系统授权弹窗请用户点允许；或改用手动选图",
            "fallback": "不想开系统权限？直接把 15–28 张精选照片拖进 runs/<YEAR>/raw/manual_media/ 即可",
        }

    return {
        "status": "MANUAL_READY",
        "mode": "manual_folder",
        "risk": "low",
        "detail": "非 macOS 照片库环境，无需安装依赖",
        "action": "请将今年精选的 15–28 张照片放进 runs/<YEAR>/raw/manual_media/ 或直接发给 Agent",
        "fallback": "零风险纯本地选图",
    }


def check_ai_agents() -> Dict[str, Any]:
    candidates = {
        "claude_code": Path("~/.claude/projects").expanduser(),
        "codex": Path("~/.codex/sessions").expanduser(),
        "antigravity": Path("~/.gemini/antigravity/brain").expanduser(),
        "cursor": Path("~/Library/Application Support/Cursor/User/workspaceStorage").expanduser(),
        "cursor_win_linux": Path("~/.config/Cursor/User/workspaceStorage").expanduser(),
        "workbuddy_dot": Path("~/.workbuddy").expanduser(),
        "workbuddy_app": Path("~/Library/Application Support/WorkBuddy").expanduser(),
    }
    found = []
    for name, p in candidates.items():
        if p.exists():
            try:
                cnt = len(list(p.iterdir())) if p.is_dir() else 1
                if cnt > 0:
                    found.append(f"{name}({cnt})")
            except PermissionError:
                pass
    if found:
        return {
            "status": "READY",
            "risk": "low",
            "detail": "已发现本地只读会话目录（零外部依赖，自动过滤密钥）：" + ", ".join(found),
            "action": "若还有其他 AI 工具日志目录，可用 --extra-agent-dir 追加",
            "fallback": "也可直接发 AI 年度统计截图或口述常用工具",
        }
    return {
        "status": "MISSING",
        "risk": "low",
        "detail": "默认路径下未发现 AI Agent 本地会话日志（无需安装依赖）",
        "action": "请告知你的 AI 工具本地日志路径、直接发统计截图，或跳过此源",
        "fallback": "手动提供统计截图或跳过",
    }


def check_notes() -> Dict[str, Any]:
    db = Path("~/Library/Group Containers/group.com.apple.notes/NoteStore.sqlite").expanduser()
    if db.exists():
        try:
            with open(db, "rb") as f:
                f.read(16)
            return {
                "status": "READY",
                "mode": "direct_sqlite",
                "risk": "low",
                "detail": "Apple Notes 数据库可直接只读（零外部依赖，跳过上锁与敏感笔记）",
                "action": None,
                "fallback": "也可直接复制几条年度备忘录发给 Agent",
            }
        except PermissionError:
            pass

    if shutil.which("osascript"):
        r = run_quick(
            [
                "osascript",
                "-e",
                "with timeout of 4 seconds",
                "-e",
                'tell application "Notes" to count of folders',
                "-e",
                "end timeout",
            ],
            timeout=6,
        )
        if r["ok"]:
            return {
                "status": "READY",
                "mode": "applescript",
                "risk": "low",
                "detail": f"已获 macOS「备忘录」自动化权限（{r['out'].strip()} 个文件夹，纯本机只读）",
                "action": None,
                "fallback": "也可直接复制精选备忘录文本",
            }
        return {
            "status": "NEED_AUTH",
            "mode": "applescript",
            "risk": "low",
            "detail": "尚未获得 macOS「备忘录」自动化权限（无需安装软件，纯本机只读）",
            "action": "告知用户后触发一次 Notes 系统授权弹窗，或改由用户手动粘贴精选备忘录",
            "fallback": "直接复制 3–5 篇想展示的备忘录发给 Agent（零权限）",
        }

    return {
        "status": "MANUAL_READY",
        "risk": "low",
        "detail": "非 macOS 备忘录环境，无需安装依赖",
        "action": "直接粘贴想纳入总结的备忘录/日记片段即可",
        "fallback": "手动粘贴",
    }


def check_browser() -> Dict[str, Any]:
    dbs = {
        "Chrome": "~/Library/Application Support/Google/Chrome/Default/History",
        "Chrome_Linux": "~/.config/google-chrome/Default/History",
        "Arc": "~/Library/Application Support/Arc/User Data/Default/History",
        "Edge": "~/Library/Application Support/Microsoft Edge/Default/History",
        "Brave": "~/Library/Application Support/BraveSoftware/Brave-Browser/Default/History",
        "Safari": "~/Library/Safari/History.db",
    }
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        dbs["Chrome_Win"] = str(Path(local_app) / "Google/Chrome/User Data/Default/History")
        dbs["Edge_Win"] = str(Path(local_app) / "Microsoft/Edge/User Data/Default/History")
        dbs["Brave_Win"] = str(Path(local_app) / "BraveSoftware/Brave-Browser/User Data/Default/History")
    readable, blocked = [], []
    for name, raw in dbs.items():
        p = Path(raw).expanduser()
        if not p.exists():
            continue
        try:
            with open(p, "rb") as f:
                f.read(16)
            readable.append(name)
        except PermissionError:
            blocked.append(name)
    if readable:
        note = f"（未获权限跳过：{', '.join(blocked)}）" if blocked else ""
        return {
            "status": "READY",
            "risk": "low",
            "detail": f"可读本地浏览器历史副本（零依赖、不锁库）：{', '.join(readable)}{note}",
            "action": None,
            "fallback": "随时可跳过此源",
        }
    if blocked:
        return {
            "status": "NEED_AUTH",
            "risk": "low",
            "detail": f"仅检测到 {', '.join(blocked)}，需完全磁盘访问权限",
            "action": "告知用户是否愿意授权完全磁盘访问，或直接跳过此源",
            "fallback": "跳过即可",
        }
    return {"status": "MISSING", "risk": "low", "detail": "未发现主流浏览器历史库", "action": "跳过此源", "fallback": "跳过"}


def check_github() -> Dict[str, Any]:
    if not shutil.which("gh"):
        return {
            "status": "NEED_INSTALL",
            "risk": "low_official_cli",
            "detail": "未安装官方 GitHub CLI (gh)（仅用于只读拉取年度贡献热力图与 PR 统计）",
            "action": "经用户同意后安装：macOS `brew install gh` / Windows `winget install GitHub.cli`，再 `gh auth login`",
            "fallback": "不想装 CLI？直接发你的 GitHub 主页热力图截图 + 2–3 个代表项目名即可",
        }
    r = run_quick(["gh", "auth", "status"], timeout=6)
    if r["ok"]:
        first = next((ln.strip() for ln in r["out"].splitlines() if "Logged in" in ln), "已登录")
        return {
            "status": "READY",
            "risk": "low_official_cli",
            "detail": f"官方 gh CLI 已就绪：{first}",
            "action": None,
            "fallback": "也可直接发主页截图",
        }
    return {
        "status": "NEED_AUTH",
        "risk": "low_official_cli",
        "detail": "官方 gh CLI 已安装但尚未登录",
        "action": "请用户确认后运行 `gh auth login` 完成只读授权，或改发 GitHub 主页截图",
        "fallback": "直接发 GitHub 主页截图",
    }


def check_feishu() -> Dict[str, Any]:
    if not shutil.which("lark-cli"):
        return {
            "status": "NEED_INSTALL",
            "risk": "low_official_cli",
            "detail": "未安装官方飞书 CLI (@larksuite/cli / lark-cli)（用于只读拉取日历/文档/协作摘要，需飞书账号 OAuth 登录）",
            "action": (
                "经用户同意后安装：npm install -g @larksuite/cli@latest && lark-cli config init && lark-cli auth login --recommend"
                "（官方仓库 https://github.com/larksuite/cli ；可选装飞书 Skills：npx skills@latest add larksuite/cli）"
            ),
            "fallback": "不想装 CLI？可不选此源，或直接发今年关键项目/日程清单、飞书截图给 Agent",
        }
    r = run_quick(["lark-cli", "auth", "status"], timeout=6)
    if r["ok"] and ("appId" in r["out"] or "user" in r["out"].lower() or "ok" in r["out"].lower()):
        return {
            "status": "READY",
            "risk": "low_official_cli",
            "detail": "lark-cli 已就绪（将只读提取脱敏后的日历/文档/协作里程碑）",
            "action": None,
            "fallback": "也可手动补充飞书里程碑",
        }
    return {
        "status": "NEED_AUTH",
        "risk": "low_official_cli",
        "detail": "lark-cli 已安装，需完成或刷新飞书用户 OAuth 登录",
        "action": "先告知用户仅做只读拉取，经同意后运行 `lark-cli auth login`",
        "fallback": "直接口述或发飞书年度里程碑截图",
    }


def check_wechat() -> Dict[str, Any]:
    """WeChat carries local-DB decryption risks & complexity; default to zero-risk screenshot feeding!"""
    skill_candidates = [
        Path.cwd() / ".agents/skills/yichen-wechat-local-vault/scripts/vault_cli.py",
        Path("~/.agents/skills/yichen-wechat-local-vault/scripts/vault_cli.py").expanduser(),
        Path("~/.gemini/config/skills/yichen-wechat-local-vault/scripts/vault_cli.py").expanduser(),
    ]
    found_cli = next((p for p in skill_candidates if p.exists()), None)
    if found_cli:
        r = run_quick(["python3", str(found_cli), "status", "--format", "text"], timeout=8)
        return {
            "status": "CAUTION_CONFIRM",
            "risk": "high_caution",
            "cli_path": str(found_cli),
            "detail": (
                "检测到本机已有第三方微信本地读取 Skill（yichen-wechat-local-vault），"
                + ("状态可读" if r["ok"] else "尚未完成解密初始化")
                + "；注意此类本地解库方案操作较复杂且存在一定隐私/风控风险"
            ),
            "action": (
                "【务必先向用户说明风险并让用户二选一】：① 零风险推荐——直接把想展示的朋友圈长截图/单条截图或文案发给 Agent；"
                "② 仅在用户明确了解风险并同意后，再只读调用已安装的本地微信 Skill"
            ),
            "fallback": "⭐ 推荐默认：直接发朋友圈长截图 / 精选截图给 Agent（0 风险、0 复杂配置、隐私全自控）",
        }
    return {
        "status": "MANUAL_PREFERRED",
        "risk": "high_caution_if_local_db",
        "detail": "微信无官方只读导出接口；第三方本地数据库解密 Skill（如 mcncarl/yichen-skills 的 yichen-wechat-local-vault）配置复杂且有一定隐私/风控风险，严禁静默安装",
        "action": (
            "⭐ 强烈推荐零风险做法：让用户直接把想放进总结的朋友圈长截图/单条截图或复制文案发给 Agent（或直接不选此源）；"
            "仅当进阶用户明确知悉风险并主动要求时，才提供手动安装命令：npx skills@latest add mcncarl/yichen-skills --skill yichen-wechat-local-vault"
        ),
        "fallback": "直接发朋友圈长截图或复制文案，或跳过此源（0 依赖、0 风险）",
    }


def check_apple_health() -> Dict[str, Any]:
    dl = Path("~/Downloads").expanduser()
    matches = sorted(
        [Path(p) for pat in ("export*.zip", "导出*.zip") for p in glob.glob(str(dl / pat))],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if matches:
        latest = matches[0]
        size_mb = latest.stat().st_size / (1024 * 1024)
        return {
            "status": "READY",
            "risk": "low",
            "zip_path": str(latest),
            "detail": f"在下载目录发现 iPhone 官方健康导出包：{latest.name}（{size_mb:.1f} MB，纯本机离线解析）",
            "action": "确认是否使用该压缩包，或重新从 iPhone 导出最新数据",
            "fallback": "也可直接发健康 App 年度汇总截图",
        }
    return {
        "status": "NEED_EXPORT",
        "risk": "low",
        "detail": "尚未检测到 iPhone 健康官方导出包（无需安装任何软件，零风险）",
        "action": "引导用户：iPhone「健康」App → 点右上角头像 → 滑到底部「导出所有健康数据」→ AirDrop 发送到电脑；或直接发健康汇总截图",
        "fallback": "直接发健康 App 年度步数/运动截图",
    }


def check_web_platform(name: str, guide: str, fallback: str) -> Dict[str, Any]:
    # Never probe unselected sources behind the user's back; never lock into one specific browser tool.
    return {
        "status": "BROWSER_OR_MANUAL",
        "risk": "medium_readonly_session",
        "detail": f"{name} 可使用当前环境任意可用的已登录浏览器控制工具只读提取（不索要密码、不绑死特定浏览器），也完全支持截图喂料",
        "action": guide,
        "fallback": fallback,
    }


CHECKERS = {
    "photos": check_photos,
    "ai_agents": check_ai_agents,
    "notes": check_notes,
    "browser": check_browser,
    "github": check_github,
    "feishu": check_feishu,
    "wechat": check_wechat,
    "weibo": lambda: check_web_platform(
        "微博",
        "使用当前环境可用的浏览器工具在用户已登录的微博主页只读提取本年原创动态与点赞",
        "⭐ 零工具替代：直接把今年想展示的微博主页/动态截长图发给 Agent",
    ),
    "apple_health": check_apple_health,
    "douban": lambda: check_web_platform(
        "豆瓣",
        "读取公开豆瓣 ID、使用当前可用已登录浏览器只读提取本年书影音，或导入豆伴导出文件",
        "⭐ 零工具替代：直接发豆瓣年度报告或「看过/读过」截图给 Agent",
    ),
    "bilibili": lambda: check_web_platform(
        "B站",
        "使用当前可用已登录浏览器只读提取本年观看历史（带时间戳）、收藏夹与常看 UP 主",
        "⭐ 零工具替代：直接发 B 站年度报告 / 收藏夹 / 历史记录截图给 Agent",
    ),
    "youtube": lambda: check_web_platform(
        "YouTube",
        "推荐 Google Takeout 官方导出 watch-history.json（零风险），或用当前可用已登录浏览器只读查看订阅与记录",
        "⭐ 零工具替代：发 YouTube 订阅/年度回顾截图给 Agent",
    ),
    "weread": lambda: check_web_platform(
        "微信读书",
        "使用当前可用已登录浏览器在 weread.qq.com 只读提取本年书单、时长与划线笔记",
        "⭐ 零工具替代：发微信读书年度报告或书架/笔记截图给 Agent",
    ),
    "netease": lambda: check_web_platform(
        "网易云音乐",
        "使用当前可用已登录浏览器在网页端只读提取累计听歌、最新红心歌单与年度排行",
        "⭐ 零工具替代：发网易云年度报告 / 红心歌单 / 听歌排行截图给 Agent",
    ),
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Check readiness, dependencies & risks of explicitly selected sources.")
    ap.add_argument("--sources", type=str, default="", help="Comma-separated user-selected source keys (no defaults)")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    targets = [s.strip() for s in args.sources.split(",") if s.strip()]
    if not targets:
        msg = "未选择任何数据源（没有默认采集项），无法继续生成。请至少明确勾选 1 个数据源。"
        if args.json:
            print(json.dumps({"error": "NO_SOURCES_SELECTED", "message": msg}, ensure_ascii=False, indent=2))
        else:
            print(f"[BLOCKED] {msg}")
        return 2

    browser_tools = detect_browser_tools()
    results: Dict[str, Any] = {
        "runtime": {
            "python3": sys.version.split()[0],
            "ffmpeg": bool(shutil.which("ffmpeg")),
            "sips": bool(shutil.which("sips")),
            "detected_browser_tools": browser_tools,
        },
        "sources": {},
    }

    for src in targets:
        fn = CHECKERS.get(src)
        if not fn:
            results["sources"][src] = {"status": "UNKNOWN", "risk": "unknown", "detail": f"不支持的来源键：{src}", "action": None}
        else:
            results["sources"][src] = fn()

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print("=== 数据源就绪、依赖与风险体检 ===")
        print(
            f"运行环境：Python {results['runtime']['python3']} | "
            f"ffmpeg={'OK' if results['runtime']['ffmpeg'] else '可选未装(不影响HTML)'} | "
            f"sips={'OK' if results['runtime']['sips'] else 'N/A'} | "
            f"本机探测浏览器工具={', '.join(browser_tools) if browser_tools else '无(可用会话内置浏览器或截图喂料)'}"
        )
        print()
        for src, info in results["sources"].items():
            tag = f"[{info['status']}]"
            risk = info.get("risk", "")
            print(f"- {src:14s} {tag:18s} ({risk}) {info['detail']}")
            if info.get("action"):
                print(f"    -> 下一步：{info['action']}")
            if info.get("fallback"):
                print(f"    -> 零风险替代：{info['fallback']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
