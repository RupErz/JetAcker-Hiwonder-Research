"""Write experiment counts, success curves, start maps, and failure animations."""

from collections import Counter
from statistics import median

import numpy as np

from .config import RUN_SEED, UNKNOWN_MODE_LABELS, WORLD
from .experiments import BASELINE_NAME, experiment_maps, run_one
from .metrics import lock_in
from .show_map import draw_map

COLORS = {"correct": "#198754", "wrong_direction": "#e69f00",
          "wrong_place": "#c73641", "incomplete": "#6f6f6f"}


def e0_lines(result):
    ray = result.raycast
    ray_status = "PASS" if ray.error <= ray.tolerance else "FAIL"
    tracking_status = "PASS" if result.tracking_fraction >= 0.95 else "FAIL"
    incomplete = Counter(row.outcome for row in result.rows if row.reason)
    return [
        f"E0.1 ray cast: expected {ray.expected:.3f} m, measured {ray.measured:.3f} m, "
        f"error {ray.error:.3f} m (tolerance {ray.tolerance:.3f} m) — {ray_status}",
        f"E0.2 tracking: {result.tracking_correct}/{result.tracking_runs} "
        f"({result.tracking_fraction:.1%}) correct at every checkpoint "
        f"(required ≥95%); {result.tracking_completed}/{result.tracking_runs} reached 10 m "
        f"— {tracking_status}. Stuck: {incomplete['stuck']}; "
        f"could not start: {incomplete['cannot_start']}.",
        "E0.3 determinism: " + ("byte-identical checkpoint CSV — PASS" if result.deterministic
                                else "checkpoint CSV differs — FAIL"),
    ]


def write_summary(output, e0, results):
    lines = ["# JetAcker localization simulation"]
    for mode, result in e0.items():
        lines.extend(["", f"## E0 · {mode} · {UNKNOWN_MODE_LABELS[mode]}", ""])
        lines.extend(f"- {line}" for line in e0_lines(result))
    for experiment, trials in results:
        interpretation = ("proposed improvement, not Nav2"
                          if experiment.footprint_check or experiment.boundary_seeds
                          else UNKNOWN_MODE_LABELS[experiment.mode])
        lines.extend([
            "", f"## {experiment.name} · {experiment.mode} · {interpretation}", "",
            f"Counts out of {len(trials)} runs. Flip is a subset of wrong direction. "
            "Confident-wrong can overlap both wrong outcomes.", "",
            "| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ])
        for distance in (2, 4, 6, 10):
            rows = [row for trial in trials for row in trial if row.distance_m == distance
                    and not row.reason]
            counts = Counter(row.outcome for row in rows)
            values = (distance, counts["correct"], counts["wrong_place"], counts["wrong_direction"],
                      sum(row.flip for row in rows), sum(row.confident_wrong for row in rows),
                      len(trials) - len(rows))
            lines.append("| " + " | ".join(map(str, values)) + " |")
        locks = [lock_in([(row.distance_m, row.outcome) for row in trial]) for trial in trials
                 if trial and trial[-1].distance_m == WORLD.drive_length]
        locks = [distance for distance in locks if distance is not None]
        typical = f"{median(locks):g} m" if locks else "never"
        lines.extend(["", f"Median distance among runs that locked in: {typical}. "
                      f"Never locked in: {len(trials) - len(locks)}/{len(trials)}."])
    (output / "summary.md").write_text("\n".join(lines) + "\n")


def _start_map(plt, figures, experiment, world, starts, trials):
    fig, ax = plt.subplots(figsize=(13, 7), layout="constrained")
    draw_map(ax, world)
    labels = np.array([trial[-1].outcome if trial and trial[-1].distance_m == WORLD.drive_length
                       else "incomplete" for trial in trials])
    for outcome, color in COLORS.items():
        x, y, theta = starts[labels == outcome].T
        if len(x):
            ax.quiver(x, y, np.cos(theta) * 0.33, np.sin(theta) * 0.33, color=color,
                      angles="xy", scale_units="xy", scale=1, label=outcome.replace("_", " "))
    ax.set_title(f"{experiment.name} at 10 m")
    ax.legend(loc="upper right")
    fig.savefig(figures / f"start_map_{experiment.name}.png", dpi=140)
    plt.close(fig)


def _failure_gif(plt, target, world, frames):
    from matplotlib.animation import FuncAnimation, PillowWriter

    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    draw_map(ax, world)
    cloud = ax.scatter([], [], s=2, c="#4278d1", alpha=0.25, label="Particles")
    arrows = []
    for color, label in (("#198754", "True pose"), ("#c73641", "AMCL estimate")):
        arrows.append(ax.quiver([0], [0], [0], [0], color=color, angles="xy",
                                scale_units="xy", scale=1, label=label))
    ax.legend(loc="upper right")

    def draw(index):
        frame = frames[index]
        cloud.set_offsets(frame.particles[:, :2])
        for arrow, pose in zip(arrows, (frame.truth, frame.estimate)):
            arrow.set_offsets([pose[:2]])
            arrow.set_UVC(0.4 * np.cos(pose[2]), 0.4 * np.sin(pose[2]))
        ax.set_title(f"{frame.distance:.1f} m driven")

    animation = FuncAnimation(fig, draw, frames=len(frames), repeat=False)
    animation.save(target, writer=PillowWriter(fps=3))
    plt.close(fig)


def write_figures(output, starts, results):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    figures = output / "figures"
    figures.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 6), layout="constrained")
    distances = np.arange(0, WORLD.drive_length + WORLD.checkpoint, WORLD.checkpoint)
    for experiment, trials in results:
        world, _ = experiment_maps(experiment)
        _start_map(plt, figures, experiment, world, starts, trials)
        counts = Counter(row.distance_m for trial in trials for row in trial
                         if row.outcome == "correct")
        ax.plot(distances, [100 * counts[distance] / len(trials) for distance in distances],
                label=experiment.name)
    ax.set(xlabel="Distance driven (m)", ylabel="Correct (%)", ylim=(0, 100))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.savefig(figures / "success_vs_distance.png", dpi=140)
    plt.close(fig)

    for experiment, trials in results:
        if experiment.name != BASELINE_NAME:
            continue
        world, filter_map = experiment_maps(experiment)
        for name, matches in (("flip", lambda row: row.flip),
                              ("wrong_place", lambda row: row.outcome == "wrong_place")):
            selected = next((i for i, trial in enumerate(trials)
                             if trial and trial[-1].distance_m == WORLD.drive_length
                             and matches(trial[-1])), None)
            if selected is None and name == "flip":
                # Show an observed transient flip if none persists to 10 m.
                flips = [row for trial in trials for row in trial if row.flip]
                if flips:
                    example = max(flips, key=lambda row: row.distance_m)
                    selected = example.run_id
                    print(f"Using baseline flip at {example.distance_m:g} m for the GIF.")
            if selected is None:
                print(f"No baseline {name} example for a GIF.")
                continue
            _, frames = run_one(world, filter_map, starts[selected], experiment.n_particles,
                                experiment.view, RUN_SEED + selected, record=True, run_id=selected)
            _failure_gif(plt, figures / f"{name}.gif", world, frames)
