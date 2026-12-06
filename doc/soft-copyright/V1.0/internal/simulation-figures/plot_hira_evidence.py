"""Draw the HiRA arena and training history from the archived inputs."""

import argparse
import ast
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle


def class_values(parent, name):
    node = next(node for node in parent.body if isinstance(node, ast.ClassDef) and node.name == name)
    values = {}
    for statement in node.body:
        if isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name):
            try:
                values[statement.targets[0].id] = ast.literal_eval(statement.value)
            except ValueError:
                continue
    return node, values


def draw_arena(config_path, output):
    tree = ast.parse(config_path.read_text(encoding="utf-8"))
    config, _ = class_values(tree, "GO2RoughCfg")
    _, rewards = class_values(config, "rewards_ext")
    _, terrain = class_values(config, "terrain")
    half_x = terrain["terrain_length"] / 2
    half_y = terrain["terrain_width"] / 2
    margin = rewards["boundary_margin"]
    physical_radius = rewards["unsafe_sphere_radius"]
    safety_radius = physical_radius * rewards["unsafe_radius_h_eval_scale"]

    fig, ax = plt.subplots(figsize=(7.4, 6.3), layout="constrained")
    ax.add_patch(Rectangle((-half_x, -half_y), 2 * half_x, 2 * half_y, fill=False,
                           edgecolor="#394657", lw=1.4, label="Arena boundary"))
    ax.add_patch(Rectangle((-half_x + margin, -half_y + margin),
                           2 * (half_x - margin), 2 * (half_y - margin),
                           fill=False, ls="--", lw=1, edgecolor="#697988",
                           label=f"Boundary margin: {margin:g} m"))
    for index, (x, y, _) in enumerate(rewards["unsafe_spheres_pos"]):
        ax.add_patch(Circle((x, y), safety_radius, color="#de6b47", alpha=0.23,
                            label="Safety radius projected at sphere center height" if index == 0 else None))
        ax.add_patch(Circle((x, y), physical_radius, color="#a84933",
                            label="Obstacle footprint" if index == 0 else None))
    target = rewards["target_sphere_pos"][:2]
    goal_radius = rewards["target_sphere_radius"]
    ax.add_patch(Circle(target, goal_radius, facecolor="#9adeca", edgecolor="#087859", lw=1.5,
                        label=f"Target region: {goal_radius:g} m radius"))
    ax.set(xlim=(-half_x - 0.25, half_x + 0.25), ylim=(-half_y - 0.25, half_y + 0.25),
           xlabel="X (m)", ylabel="Y (m)", title="HiRA Go2 simulated arena configuration")
    ax.set_aspect("equal")
    ax.set_axisbelow(True)
    ax.grid(alpha=0.18)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=2, fontsize=8, frameon=False)
    fig.savefig(output / "arena-configuration.png", dpi=225)
    plt.close(fig)


def draw_training(log_path, output):
    pattern = re.compile(r"^iter\s+(\d+)\s+\|\s+success\s+([\d.]+)\s+\|\s+cost\s+([\d.]+)", re.M)
    records = [(int(i), float(s), float(c)) for i, s, c in pattern.findall(log_path.read_text(encoding="utf-8"))]
    if not records:
        raise ValueError("No training records in the selected archive")
    iterations, success_rate, arrival_step = zip(*records)
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(7.4, 4.8), layout="constrained")
    fig.suptitle("HiRA Go2 archived training log")
    for ax, values, color, label in (
        (axes[0], [value * 100 for value in success_rate], "#007e78", "Training success (%)"),
        (axes[1], arrival_step, "#335f92", "Mean first-arrival index"),
    ):
        ax.plot(iterations, values, color=color, lw=0.85)
        ax.scatter([iterations[-1]], [values[-1]], color=color, s=23, zorder=3)
        ax.annotate(f"{values[-1]:.1f}", (iterations[-1], values[-1]),
                    xytext=(6, 0), textcoords="offset points", color=color, va="center")
        ax.set_ylabel(label)
        ax.grid(alpha=0.2)
    axes[0].set_ylim(0, 100)
    axes[1].set_xlabel("Training iteration")
    fig.savefig(output / "archived-training.png", dpi=225)
    plt.close(fig)
    print(f"{len(records)} records; first={records[0]}; last={records[-1]}; peak={max(success_rate):.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    draw_arena(args.config, args.output)
    draw_training(args.log, args.output)
