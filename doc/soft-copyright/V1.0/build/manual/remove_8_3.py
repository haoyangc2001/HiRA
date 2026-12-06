"""Remove section 8.3 from TOC and body. Exact-match assertions prevent partial edits."""
from pathlib import Path

P = Path(__file__).resolve().parent / "manual_content.md"
s = P.read_text(encoding="utf-8")

# TOC line
old_toc = "8.2 场景布局绘制\n8.3 静态网页成果展示\n"
new_toc = "8.2 场景布局绘制\n"
assert s.count(old_toc) == 1, f"toc count={s.count(old_toc)}"
s = s.replace(old_toc, new_toc)

# Body section 8.3 (heading + paragraph + trailing blank)
section = (
    "## 8.3 静态网页成果展示\n\n"
    "软件通过静态网页汇总场地配置、训练统计与图表，便于成果查阅与分享。"
    "网页内容由平台生成的图表与训练汇总文本组成，展示项包括场景俯视图、训练曲线、末轮成功率与执行成本。"
    "网页展示与运行目录中的原始产物保持一致，引用图表时注明其来源日志或配置，确保展示内容与训练记录可相互印证。"
    "静态网页用于呈现结论，原始日志、检查点与导出轨迹仍是核对的最终依据。\n\n"
)
assert s.count(section) == 1, f"body count={s.count(section)}"
s = s.replace(section, "")

P.write_text(s, encoding="utf-8")
print("OK: 8.3 removed from TOC and body")
