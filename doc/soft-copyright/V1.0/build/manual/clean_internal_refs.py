"""Rewrite section 9.2 from a user's perspective and remove section 9.3.

Uses regex on section boundaries so Chinese quote marks need not be matched
literally.  Every step asserts exactly one match before writing.
"""
import re
from pathlib import Path

P = Path(__file__).resolve().parent / "manual_content.md"
s = P.read_text(encoding="utf-8")

# 1. Table of contents: drop 9.3 entry, rename 9.4 -> 9.3, rename 9.2 title.
old_toc = "9.2 权属声明\n9.3 证据来源与口径说明\n9.4 常见问题排查"
new_toc = "9.2 功能范围\n9.3 常见问题排查"
assert s.count(old_toc) == 1, f"TOC count={s.count(old_toc)}"
s = s.replace(old_toc, new_toc)

# 2. Body: replace 9.2 body + remove 9.3 whole section + renumber 9.4 -> 9.3.
pattern = (
    r"## 9\.2 权属声明\n\n.*?\n\n"
    r"## 9\.3 证据来源与口径说明\n\n.*?\n\n"
    r"## 9\.4 常见问题排查"
)
new_body = (
    "## 9.2 功能范围\n\n"
    "本软件面向使用者提供的功能包括配置管理、安全指标计算、分层决策执行、"
    "Reach-Avoid 策略训练、训练日志解析、走行回放、离线评测与图表输出。"
    "这些功能集中在同一套工作流中，通过训练控制台及结果查看界面完成；"
    "产生的日志、检查点与导出文件保留在运行目录内，可按运行名称与迭代编号逐项核对。\n\n"
    "## 9.3 常见问题排查"
)
s, n = re.subn(pattern, new_body, s, flags=re.S)
assert n == 1, f"body sub count={n}"

P.write_text(s, encoding="utf-8")
print("OK: 9.2 rewritten, 9.3 removed, 9.4 -> 9.3 (TOC + body)")
