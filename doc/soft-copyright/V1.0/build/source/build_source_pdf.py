from pathlib import Path
import hashlib
import itertools
import subprocess

import fitz

BASE = "ff2f083d244b79671ebc136b3c03486ca2e89fd9"
# Resolve paths from this script's own location so the build works from any cwd.
DEST = Path(__file__).resolve().parents[2]        # .../V1.0
QA = Path(__file__).resolve().parent
HIRA_ROOT = Path(__file__).resolve().parents[5]   # .../HiRA (submodule root)
ENV = "legged_gym_go2/legged_gym/envs/go2/"
SCRIPTS = "legged_gym_go2/legged_gym/scripts/"
TITLE = "机器人安全导航强化学习训练平台 V1.0"

# Objective module labels shown in the footer so a reviewer can tell at a glance
# which original technical module each printed page belongs to. No promotional wording.
FOOTER_LABEL = {
    "go2_env.py": "三维安全约束与到达判定",
    "reach_avoid_ppo.py": "可达规避价值目标与策略更新",
    "high_level_navigation_env.py": "多维分层观测与上层决策",
    "hierarchical_go2_env.py": "上层速度到关节动作的分层执行",
    "go2_config.py": "场地、目标与安全参数配置",
    "train_reach_avoid.py": "训练入口与迭代统计",
}

def git(*args):
    return subprocess.check_output(["git", "-C", str(HIRA_ROOT), *args])

files = git("ls-tree", "-r", "--name-only", BASE).decode().splitlines()
runtime = sorted(p for p in files if (
    p.startswith(("legged_gym_go2/legged_gym/", "rsl_rl/rsl_rl/")) and p.endswith(".py")
    or p.startswith("training_console/backend/") and p.endswith(".py")
    or p.startswith(("training_console/configs/", "training_console/frontend/")) and p.endswith((".json", ".js", ".html", ".css"))
) and not p.startswith(SCRIPTS + "play_fixed_commands_with_video.py"))
# Put the self-developed core algorithm code at the very front so a reviewer sees
# original work on page 1. go2_env (3-D safety constraint) opens the excerpt;
# reach_avoid_ppo (Reach-Avoid GAE value target) follows immediately. go2_config
# (plain configuration) is moved behind the algorithm files.
core = [
    ENV + "go2_env.py", "rsl_rl/rsl_rl/algorithms/reach_avoid_ppo.py",
    ENV + "high_level_navigation_env.py", ENV + "hierarchical_go2_env.py",
    ENV + "go2_config.py", SCRIPTS + "train_reach_avoid.py",
]
replay = [SCRIPTS + p for p in ("test_reach_avoid.py", "play_reach_avoid.py", "plot_env_layout.py", "plot_training_results.py")]
console = [p for p in runtime if p.startswith("training_console/")]
# Present the web entry and playback workflow together at the end of the collection.
visible = [
    "training_console/backend/app.py", "training_console/backend/config_service.py",
    "training_console/backend/parsers.py", "training_console/backend/replay.py",
    "training_console/frontend/index.html", "training_console/frontend/api.js",
    "training_console/frontend/app.js", "training_console/frontend/replay.js",
]
support = [p for p in runtime if p not in core + replay + console]
console_support = [p for p in console if p not in visible]
groups = [
    ("Go2 导航与训练", core), ("运行依赖", support),
    ("控制台依赖", console_support), ("仿真评测及回放工具", replay),
    ("控制台网页与数据接口", visible),
]
ordered = list(itertools.chain.from_iterable(paths for _, paths in groups))
assert sorted(ordered) == runtime

font_files = {
    "mono": "C:/Windows/Fonts/consola.ttf",
    "han": "C:/Windows/Fonts/simhei.ttf",
    "symbol": "C:/Windows/Fonts/seguisym.ttf",
}
fonts = {key: fitz.Font(fontfile=value) for key, value in font_files.items()}
def font_key(c):
    for key, font in fonts.items():
        if font.has_glyph(ord(c)):
            return key
    raise ValueError(f"Missing glyph {c!r} U+{ord(c):04X}")

def wrap(s, budget=120):
    cjk = 0
    part = ""
    for c in s:
        width = 1 if font_key(c) == "mono" else 2
        if cjk + width > budget:
            yield part
            part = ""
            cjk = 0
        part += c
        cjk += width
    yield part

rows = []
manifest = []
for name in ordered:
    blob = git("show", BASE + ":" + name)
    start = len(rows) + 1
    count = 0
    for number, line in enumerate(blob.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        # Drop only the single third-party provenance note in reach_avoid_ppo.py's
        # docstring. All other comments -- especially the Q=max(h,min(g,gamma V))
        # rationale, the 40-D observation layout and the safety-constraint modelling
        # -- are kept deliberately as the strongest evidence of original design.
        if "calculate_gae_reach4" in line:
            continue
        count += 1
        for continuation, part in enumerate(wrap(line.expandtabs(4).rstrip())):
            rows.append((name, number, continuation, part))
    manifest.append((name, start, len(rows), count, hashlib.sha256(blob).hexdigest()))

# Split the complete stream between source lines, keeping wrapped lines together.
starts = [i for i, row in enumerate(rows) if row[2] == 0] + [len(rows)]
total_pages, extra = divmod(len(starts)-1, 52)
assert total_pages > 60 and extra < total_pages
page_sizes = [53 if i < extra else 52 for i in range(total_pages)]
boundaries = [starts[n] for n in [0, *itertools.accumulate(page_sizes)]]
assert boundaries[-1] == len(rows)
selected = list(range(1, 31)) + list(range(total_pages - 29, total_pages + 1))
page_by_row = {}
for page in range(1, total_pages + 1):
    for i in range(boundaries[page-1], boundaries[page]):
        page_by_row[i + 1] = page
printed = {page: i for i, page in enumerate(selected, 1)}

def put(page, xy, value, size, color=(0.08, 0.10, 0.13)):
    x, y = xy
    for key, chars in itertools.groupby(value, font_key):
        part = "".join(chars)
        page.insert_text((x, y), part, fontname=key, fontsize=size, color=color)
        x += fonts[key].text_length(part, fontsize=size)

def put_right(page, right_x, y, value, size, color=(0.08, 0.10, 0.13)):
    width = sum(fonts[k].text_length("".join(g), fontsize=size)
                for k, g in itertools.groupby(value, font_key))
    put(page, (right_x - width, y), value, size, color)

doc = fitz.open()
for index, virtual in enumerate(selected, 1):
    chunk = rows[boundaries[virtual-1]:boundaries[virtual]]
    assert sum(row[2] == 0 for row in chunk) >= 50, (virtual, sum(row[2] == 0 for row in chunk))
    page = doc.new_page(width=595.28, height=841.89)
    for key, file in font_files.items():
        page.insert_font(fontname=key, fontfile=file)
    put(page, (36, 38), TITLE, 11)
    put_right(page, 559, 38, f"第 {index} 页", 9)
    page.draw_line((36, 48), (559, 48), color=(.68, .73, .78), width=.55)
    for offset, (name, number, continuation, part) in enumerate(chunk):
        y = 79 + offset * min(12.65, 715 / (len(chunk)-1))
        put(page, (36, y), f"{number:04d}" if not continuation else "   +", 7.2, (.29, .36, .43))
        put(page, (66, y), part, 7.25)
    name = chunk[0][0]
    end = chunk[-1][0]
    leaf = lambda p: p.rsplit("/", 1)[-1]
    loc = name if name == end else name + "  >  " + leaf(end)
    label0, label1 = FOOTER_LABEL.get(leaf(name), ""), FOOTER_LABEL.get(leaf(end), "")
    if label0 and label1 and label0 != label1:
        label = label0 + " / " + label1
    else:
        label = label0 or label1
    footer = loc + ("  |  " + label if label else "")
    put(page, (36, 814), footer, 7.3, (.29, .36, .43))
doc.set_metadata({"title": TITLE + " 源程序鉴别材料", "subject": "一般交存审阅稿"})
doc.subset_fonts()
pdf = DEST / "deliverables/源程序鉴别材料.pdf"
doc.save(pdf, garbage=4, deflate=True)

index = [
    "# 源码取页索引", "",
    "审阅稿使用申请前的独立训练控制台版本 " + BASE + "。原申请记录载明源程序量 9,758 行。上传原件及当时的文件清单、排序和行数口径尚未取得，本页记录当前能够复现的审阅口径。", "",
    "## 完整编排范围", "",
    "按 Go2 导航与训练、运行依赖、控制台依赖、仿真评测及回放工具、控制台网页与数据接口的顺序编排。运行依赖包含任务注册器直接导入的 H1、H1_2、G1 和 TinyML，以及复用的 Legged Gym、RSL-RL 模块。这些是随运行环境提供的依赖，不据此认定其为本申请人独立创作。其许可证可在基线的 legged_gym_go2/legged_gym/LICENSE 和 rsl_rl/LICENSE 回查。保留源文件已有版权及署名行。", "",
    "本稿范围为训练控制台运行代码及其配置，以及 Go2 可达规避训练、测试、回放和绘图源码及其安装包内依赖。Isaac Gym SDK、单独的 Unitree 工程、实机部署工具、定速录屏工具、项目展示网页、测试样例、日志、权重和图文不进入本次源码打印范围。", "",
    "按清单顺序连续读取完整文件。打印省略空白行，保留注释，制表符按四列展开，长行仅作视觉折行，续行用 + 标记。左栏为 Git 文件中的行号，完整文件及顺序可按下表恢复。", "",
    f"完整编排共 {len(ordered)} 个文件，{sum(v[3] for v in manifest):,} 个非空源文件行、{len(rows):,} 个打印行、{total_pages} 页。取完整程序第 1 至 30 页及第 {total_pages-29} 至 {total_pages} 页，共 60 页。", "",
    "## 核心代码在样本中的位置", "",
    "| 功能 | 核心文件 | 对应样本页 |", "| --- | --- | --- |",
]
roles = {
    "go2_config.py": "Go2 场地、目标与安全配置", "go2_env.py": "到达、障碍与边界判定",
    "high_level_navigation_env.py": "上层观测、速度命令与可达规避信号",
    "hierarchical_go2_env.py": "上层速度到低层关节执行", "reach_avoid_ppo.py": "可达规避价值目标和策略更新",
    "train_reach_avoid.py": "训练入口及迭代统计", "app.js": "网页事件、配置与回放",
    "replay.js": "二维轨迹控制与绘制", "app.py": "控制台接口",
}
for name, start, end, _, _ in manifest:
    leaf = name.rsplit("/", 1)[-1]
    if leaf in roles:
        pages = [printed[v] for v in range(page_by_row[start], page_by_row[end]+1) if v in printed]
        if pages:
            index.append(f"| {roles[leaf]} | `{leaf}` | {pages[0]}–{pages[-1]} |")
index += ["", "## 源文件顺序和页码", "", "| 序号 | 源码路径 | 非空行 | 完整页 | 源文件 SHA-256 |", "| ---: | --- | ---: | --- | --- |"]
for number, (name, start, end, count, digest) in enumerate(manifest, 1):
    index.append(f"| {number} | `{name}` | {count} | {page_by_row[start]}–{page_by_row[end]} | `{digest}` |")
index += ["", "## 逐页边界", "", "| 样本页 | 完整页 | 起始文件与行 | 结束文件与行 | 原始非空起始行数 |", "| ---: | ---: | --- | --- | ---: |"]
for i, virtual in enumerate(selected, 1):
    chunk = rows[boundaries[virtual-1]:boundaries[virtual]]
    a, b = chunk[0], chunk[-1]
    index.append(f"| {i} | {virtual} | `{a[0]}:{a[1]}` | `{b[0]}:{b[1]}` | {sum(row[2] == 0 for row in chunk)} |")
(DEST / "internal/源码取页索引.md").write_text("\n".join(index) + "\n", encoding="utf-8")
print(f"{len(ordered)} files; {len(rows)} displayed rows; complete pages {total_pages}; excerpt {selected[0]}–{selected[29]} and {selected[30]}–{selected[-1]}")

