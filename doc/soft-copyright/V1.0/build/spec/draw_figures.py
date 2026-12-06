"""Draw symbol-labeled figures for the program design specification.

All configuration values are symbolic (L, N, r_g, gamma, lambda, ...).
No concrete numeric parameter values appear in any figure.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["SimSun", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = True
OUT = Path(__file__).resolve().parents[2] / "internal/spec-figures"
OUT.mkdir(parents=True, exist_ok=True)

C_BOX = "#EAF1F8"
C_BOX2 = "#F5E6D6"
C_EDGE = "#40628A"
C_TXT = "#1B2733"
C_HL = "#B23A2B"


def box(ax, x, y, w, h, text, fc=C_BOX, fs=10, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                       linewidth=1.2, edgecolor=C_EDGE, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=C_TXT, fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, text=None, fs=9):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                        mutation_scale=13, linewidth=1.2, color=C_EDGE)
    ax.add_patch(a)
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, text,
                ha="center", va="bottom", fontsize=fs, color=C_TXT)


def finish(ax, name, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    p = OUT / name
    plt.tight_layout()
    plt.savefig(p, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print("saved", p)


# ---------- 图1 分层决策架构 ----------
fig, ax = plt.subplots(figsize=(9, 5.4))
box(ax, 0.3, 3.4, 2.6, 1.1, "环境状态\ns_t", C_BOX)
box(ax, 3.4, 3.4, 3.2, 1.1, "高层观测构造\no_t = Φ(s_t)", C_BOX)
box(ax, 7.1, 3.4, 2.3, 1.1, "高层策略\nπ_θ(a|o)", C_BOX2)
arrow(ax, 2.9, 3.95, 3.4, 3.95)
arrow(ax, 6.6, 3.95, 7.1, 3.95, "o_t")

box(ax, 7.1, 1.4, 2.3, 1.1, "速度命令\na_t=[v_x,v_y,ω_z]", C_BOX2)
arrow(ax, 8.25, 3.4, 8.25, 2.5, "a_t")

box(ax, 3.4, 1.4, 3.2, 1.1, "底层步态策略\n(冻结)", C_BOX)
arrow(ax, 7.1, 1.95, 6.6, 1.95, "K 个底层步")

box(ax, 0.3, 1.4, 2.6, 1.1, "关节动作\n与仿真推进", C_BOX)
arrow(ax, 3.4, 1.95, 2.9, 1.95)

# feedback loop
ax.plot([1.6, 1.6, 1.6], [1.4, 0.55, 0.55], color=C_EDGE, lw=1.2)
ax.plot([1.6, 9.6], [0.55, 0.55], color=C_EDGE, lw=1.2)
a = FancyArrowPatch((9.6, 0.55), (9.6, 3.4), arrowstyle="-|>",
                    mutation_scale=13, linewidth=1.2, color=C_EDGE)
ax.add_patch(a)
ax.text(5.6, 0.2, "新一轮状态 s_{t+1}，到达信号 g_t 与安全信号 h_t",
        ha="center", fontsize=10, color=C_HL)
ax.set_title("图1　分层决策与执行架构（高层每步对应 K 个底层步）", fontsize=11, pad=10)
finish(ax, "fig1_hierarchy.png", (0, 10), (0, 5.2))

# ---------- 图2 g/h 分段函数 ----------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
ax = axes[0]
# g: distance from boundary d = rho - r_g
ax.plot([-1, 0], [0, 0], color=C_EDGE, lw=2)
ax.plot([0, 4], [0, 4], color=C_EDGE, lw=2)
ax.axvline(0, color="gray", ls="--", lw=1)
ax.scatter([0], [0], color=C_HL, s=30, zorder=5)
ax.text(-0.9, 0.25, "g_G < 0", fontsize=10, color=C_TXT)
ax.text(1.8, 2.4, "α_g · d", fontsize=10, color=C_TXT)
ax.set_xlabel("到目标边界距离 d = ρ_t − r_g", fontsize=10)
ax.set_ylabel("到达信号 g_t", fontsize=10)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("到达信号 g(s)", fontsize=11)

ax = axes[1]
ax.plot([-2, 0], [-1, -1], color=C_EDGE, lw=2)
ax.plot([0, 2], [1.4, 1.4], color=C_HL, lw=2)
ax.axvline(0, color="gray", ls="--", lw=1)
ax.scatter([0], [-1], color=C_EDGE, s=30, zorder=5)
ax.scatter([0], [1.4], color=C_HL, s=30, zorder=5)
ax.text(-1.9, -1.5, "h_S < 0（安全）", fontsize=10, color=C_TXT)
ax.text(0.2, 1.7, "h_U ≥ 0（违规）", fontsize=10, color=C_HL)
ax.set_xlabel("规避度量 φ_t（>0 表示进入不安全区）", fontsize=10)
ax.set_ylabel("安全信号 h_t", fontsize=10)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("安全信号 h(s)", fontsize=11)
fig.suptitle("图2　到达信号与安全信号的分段构造（符号示意）", fontsize=11, y=1.02)
plt.tight_layout()
p = OUT / "fig2_gh.png"
plt.savefig(p, dpi=200, bbox_inches="tight", facecolor="white")
plt.close()
print("saved", p)

# ---------- 图3 价值回传与GAE ----------
fig, ax = plt.subplots(figsize=(9.5, 4.8))
box(ax, 0.2, 3.0, 2.4, 0.9, "价值表 V\n(滚动写入)", C_BOX)
box(ax, 3.1, 3.0, 3.0, 0.9, "候选 Q_t^(k)=\nmax(h_t,min(g_t,γV))", C_BOX2)
box(ax, 6.6, 3.0, 2.8, 0.9, "GAE 系数 c_{t,k}\n(衰减/终止清零)", C_BOX)
arrow(ax, 2.6, 3.45, 3.1, 3.45)
arrow(ax, 6.1, 3.45, 6.6, 3.45)

box(ax, 3.1, 1.2, 3.0, 0.9, "归一化权 w_{t,k}\n= c/Σc", C_BOX)
arrow(ax, 8.0, 3.0, 8.0, 1.65)
arrow(ax, 8.0, 1.65, 6.1, 1.65)
box(ax, 0.2, 1.2, 2.4, 0.9, "目标 Q̂_t\n= Σ w Q", C_BOX2)
arrow(ax, 3.1, 1.65, 2.6, 1.65)
box(ax, 6.6, 1.2, 2.8, 0.9, "优势 Â_t\n= Q̂_t − V_φ(s_t)", C_BOX2)
# connect Qhat to advantage via a long line
ax.plot([4.6, 4.6], [1.2, 0.6], color=C_EDGE, lw=1.2)
ax.plot([4.6, 8.0], [0.6, 0.6], color=C_EDGE, lw=1.2)
a = FancyArrowPatch((8.0, 0.6), (8.0, 1.2), arrowstyle="-|>",
                    mutation_scale=13, linewidth=1.2, color=C_EDGE)
ax.add_patch(a)
ax.text(5.0, 4.3, "共享停止时刻 d_t = d^env ∨ (h_t ≥ 0)：终止点清零、回传不跨越边界",
        ha="center", fontsize=10, color=C_HL)
ax.set_title("图3　价值候选构造与 Reach-Avoid GAE 数据流", fontsize=11, pad=10)
finish(ax, "fig3_value_flow.png", (0, 10), (0, 4.8))

# ---------- 图4 场地几何与约束信号 ----------
fig, ax = plt.subplots(figsize=(6.6, 6.0))
L = 5.0
ax.add_patch(Rectangle((-L/2, -L/2), L, L, fill=False,
                       edgecolor=C_EDGE, linewidth=2))
# inner boundary margin
d = 0.45
ax.add_patch(Rectangle((-L/2+d, -L/2+d), L-2*d, L-2*d, fill=False,
                       edgecolor="gray", linewidth=1, linestyle="--"))
# target at origin
ax.add_patch(Circle((0, 0), 0.55, facecolor="#CFE8D0", edgecolor="green", linewidth=1.5))
ax.text(0, 0, "目标区\n(r_g)", ha="center", va="center", fontsize=9)
# obstacles
obs = [(-1.7, 1.6), (1.6, 1.2), (-1.5, -1.5), (1.8, -1.7), (0.2, 2.0)]
for (x, y) in obs:
    ax.add_patch(Circle((x, y), 0.28, facecolor="#F0C8C8", edgecolor=C_HL, linewidth=1.2))
    ax.add_patch(Circle((x, y), 0.5, fill=False, edgecolor=C_HL, linewidth=0.8, linestyle=":"))
ax.text(1.9, 2.2, "障碍及判定阈值 (κ·r_o)", fontsize=9, color=C_HL, ha="center")
# robot
ax.add_patch(Circle((-3.0, -2.6), 0.16, facecolor="#3B6EA8", edgecolor="navy"))
ax.text(-3.0, -2.95, "机身 p_t", ha="center", fontsize=9)
ax.annotate("ρ_t = ‖p_xy − o_g,xy‖", xy=(-1.5, -1.35), xytext=(-3.6, 0.3),
            fontsize=9, arrowprops=dict(arrowstyle="->", color=C_EDGE), color=C_TXT)
# boundary margin label
ax.annotate("边界裕度 δ", xy=(-L/2+d, 0), xytext=(-2.9, 0.9),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="gray"), color=C_TXT)
ax.text(0, L/2+0.35, "场地边长 L（N 个障碍，随机布置）", ha="center", fontsize=10)
ax.set_xlim(-L/2-0.7, L/2+0.7)
ax.set_ylim(-L/2-0.6, L/2+0.8)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("图4　场地几何与约束信号示意图", fontsize=11, pad=10)
p = OUT / "fig4_geometry.png"
plt.savefig(p, dpi=200, bbox_inches="tight", facecolor="white")
plt.close()
print("saved", p)

# ---------- 图5 训练更新流程 ----------
fig, ax = plt.subplots(figsize=(9, 5.6))
items = [
    ("采样 rollout\n(a_t ~ π_θ)", 0.3, 3.8),
    ("记录 g_t,h_t,d_t\n与轨迹", 3.0, 3.8),
    ("边界补全\nV(s_T)", 5.7, 3.8),
    ("compute_advantages\n→ Â_t, Q̂_t", 8.4, 3.8),
]
for t, x, y in items:
    box(ax, x, y, 2.2, 1.0, t, C_BOX, fs=9)
for i in range(3):
    arrow(ax, items[i][1]+2.2, 4.3, items[i+1][1], 4.3)
box(ax, 5.7, 1.6, 2.2, 1.0, "多轮 epoch\nmini-batch", C_BOX2, fs=9)
arrow(ax, 9.5, 3.8, 6.8, 2.6)
box(ax, 2.7, 1.6, 2.2, 1.0, "更新 π_θ 与 V_φ\n(梯度下降)", C_BOX2, fs=9)
arrow(ax, 5.7, 2.1, 4.9, 2.1)
box(ax, 0.3, 1.6, 1.9, 1.0, "记录日志\n与检查点", C_BOX, fs=9)
arrow(ax, 2.7, 2.1, 2.2, 2.1)
# loop back
ax.plot([1.25, 1.25], [1.6, 0.6], color=C_EDGE, lw=1.2)
ax.plot([1.25, 9.5], [0.6, 0.6], color=C_EDGE, lw=1.2)
a = FancyArrowPatch((9.5, 0.6), (9.5, 3.8), arrowstyle="-|>",
                    mutation_scale=13, linewidth=1.2, color=C_EDGE)
ax.add_patch(a)
ax.text(5.0, 0.2, "下一轮迭代，直至达到迭代上限 T 或收敛", ha="center", fontsize=10, color=C_HL)
ax.set_title("图5　一次迭代的训练与更新流程", fontsize=11, pad=10)
finish(ax, "fig5_training.png", (0, 11), (0, 5.2))

print("ALL DONE")
