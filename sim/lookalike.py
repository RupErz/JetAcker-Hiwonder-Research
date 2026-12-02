"""Run the look-alike map checks and analyze the saved E1 failure endpoints."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import partial
from math import degrees
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, label
from scipy.stats import binomtest
import yaml

from .config import RESULTS, RUN_SEED, START_SEED, TRACKING_RUNS, WORLD
from .experiments import (
    E0Result, checkpoint_csv, raycast_check, run_one, write_csv,
)
from .mapio import load_map
from .metrics import lock_in
from .report import e0_lines
from .show_map import draw_map
from .starts import make_starts, save_starts

RESOLUTION = 0.05
PARTICLES = 3000
GEOMETRIES = {
    "rectangle": "6 m × 4 m rectangle with a centered 0.90 m door gap",
    "corridor": "12 m × 1.20 m corridor with closed ends",
    "mirror_rooms": "Two mirrored 4 m × 3 m rooms and a 6 m × 1.20 m hallway",
}
FILTERS = ("unknown_unknown", "footprint")


def synthetic_pixels():
    # Raster coordinates increase from the bottom left. Each wall is one cell thick.
    rectangle = np.zeros((82, 122), dtype=np.uint8)
    rectangle[1:-1, 1:-1] = 254
    rectangle[0, 52:70] = 254

    corridor = np.zeros((26, 242), dtype=np.uint8)
    corridor[1:-1, 1:-1] = 254

    free = np.zeros((62, 282), dtype=bool)
    free[1:61, 1:81] = True
    free[19:43, 81:201] = True
    free[1:61, 201:281] = True
    mirrors = np.full(free.shape, 205, dtype=np.uint8)
    mirrors[binary_dilation(free, structure=np.ones((3, 3), dtype=bool))] = 0
    mirrors[free] = 254
    return {"rectangle": rectangle, "corridor": corridor, "mirror_rooms": mirrors}


def save_maps(folder):
    folder.mkdir(exist_ok=True)
    for name, pixels in synthetic_pixels().items():
        image = folder / f"{name}.pgm"
        Image.fromarray(np.flipud(pixels)).save(image)
        (folder / f"{name}.yaml").write_text(yaml.safe_dump({
            "image": image.name, "mode": "trinary", "resolution": RESOLUTION,
            "origin": [0.0, 0.0, 0.0], "negate": 0, "occupied_thresh": 0.65,
            "free_thresh": 0.19,
        }, sort_keys=False))


def analyze_failure_endpoints(output, *, source=RESULTS):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.lines import Line2D

    with (source / "runs_E1_3000_unknown_free.csv").open() as stream:
        finals = [row for row in csv.DictReader(stream) if float(row["distance_m"]) == 10]
    assert len(finals) == len({row["run_id"] for row in finals}) == 200
    failures = [row for row in finals if row["outcome"] != "correct"]
    if not failures:
        raise ValueError("No baseline failures at 10 m to map")
    left = sum(float(row["estimate_x"]) < 3.0 for row in failures)
    true_left = sum(float(row["true_x"]) < 3.0 for row in failures)
    csv_path = output / "failure_endpoints.csv"
    with csv_path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(failures[0]))
        writer.writeheader()
        writer.writerows(failures)
    lines = [
        "# E1 free baseline failure endpoints",
        "",
        f"At 10 m, **{left} of {len(failures)} failed estimates** were left of x = 3.0 m. "
        f"{true_left} of the corresponding true endpoints were left of that line. "
        "The x-coordinate cutoff is the bedroom proxy used for this count.",
        "",
        "Coordinates are in map-frame meters and headings are in degrees.",
        "",
        "| Start | Outcome | True x | True y | True heading | Estimated x | Estimated y | Estimated heading | Heading error |",
        "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    endpoints = []
    for row in failures:
        true = tuple(float(row[k]) for k in ("true_x", "true_y"))
        estimated = tuple(float(row[k]) for k in ("estimate_x", "estimate_y"))
        true_heading = (degrees(float(row["true_heading_rad"])) + 180) % 360 - 180
        estimated_heading = degrees(float(row["estimate_heading_rad"]))
        heading_error = float(row["heading_error_deg"])
        assert abs(abs((estimated_heading - true_heading + 180) % 360 - 180) - heading_error) < 1e-9
        endpoints.append((true, estimated))
        lines.append(
            f"| {row['run_id']} | {row['outcome'].replace('_', ' ')} | {true[0]:.3f} | {true[1]:.3f} | "
            f"{true_heading:.2f} | {estimated[0]:.3f} | {estimated[1]:.3f} | "
            f"{estimated_heading:.2f} | {heading_error:.2f} |"
        )
    (output / "failure_endpoints.md").write_text("\n".join(lines) + "\n")

    figures = output / "figures"
    figures.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 7.4))
    fig.subplots_adjust(left=.065, right=.985, top=.90, bottom=.16)
    draw_map(ax, load_map())
    ax.add_collection(LineCollection(endpoints, colors="#687283", linewidths=1.1, alpha=0.38))
    points = np.asarray(endpoints)
    ax.scatter(*points[:, 0].T, s=28, marker="o", c="#116866", edgecolor="white",
               linewidth=0.5, label="True pose", zorder=4)
    ax.scatter(*points[:, 1].T, s=37, marker="x", c="#a02e50", linewidth=1.6,
               label="Filter estimate", zorder=5)
    ax.axvline(3.0, color="#785514", ls="--", lw=1.25, label="Bedroom cutoff (x = 3.0 m)")
    ax.update_datalim(points.reshape(-1, 2))
    x, y = points.reshape(-1, 2).T
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    ax.set(xlim=(min(xlim[0], x.min() - .12), max(xlim[1], x.max() + .12)),
           ylim=(min(ylim[0], y.min() - .12), max(ylim[1], y.max() + .12)))
    handles, _ = ax.get_legend_handles_labels()
    handles.append(Line2D([], [], color="#687283", lw=1, label="Matched failure endpoint"))
    fig.legend(handles=handles, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 0.02),
               frameon=False)
    fig.suptitle(f"E1 free · {len(failures)} failures at 10 m · {left} estimates left of x = 3.0 m",
                 y=0.966)
    fig.savefig(figures / "failure_endpoints.png", dpi=150)
    plt.close(fig)
    return left, true_left


def trial(world, field, tracking, indexed_start):
    run_id, start = indexed_start
    return run_one(world, field, start, PARTICLES, "front", RUN_SEED + run_id,
                   tracking=tracking, run_id=run_id)


def run_trials(pool, world, field, starts, *, tracking=False):
    task = partial(trial, world, field, tracking)
    return list(pool.map(task, enumerate(starts), chunksize=4))


def e0_map(pool, world, field, starts, target):
    trials = run_trials(pool, world, field, starts, tracking=True)
    finished = [rows for rows in trials if rows[-1].distance_m == WORLD.drive_length]
    correct = sum(all(row.outcome == "correct" for row in rows) for rows in finished)
    flat = [row for rows in trials for row in rows]
    write_csv(target, flat)
    replay = trial(world, field, True, (0, starts[0]))
    return E0Result(raycast_check(), correct, len(finished), len(starts),
                    checkpoint_csv(trials[0]) == checkpoint_csv(replay), flat)


def result_table(trials):
    lines = [
        "| Distance (m) | Correct | Wrong place | Wrong direction | Flip | Confident-wrong | Incomplete |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for distance in (2, 4, 6, 10):
        rows = [row for record in trials for row in record
                if row.distance_m == distance and not row.reason]
        counts = Counter(row.outcome for row in rows)
        values = (distance, counts["correct"], counts["wrong_place"], counts["wrong_direction"],
                  sum(row.flip for row in rows), sum(row.confident_wrong for row in rows),
                  len(trials) - len(rows))
        lines.append("| " + " | ".join(map(str, values)) + " |")
    locks = [lock_in([(row.distance_m, row.outcome) for row in record])
             for record in trials if record[-1].distance_m == WORLD.drive_length]
    locks = [distance for distance in locks if distance is not None]
    median = f"{np.median(locks):g} m" if locks else "never"
    lines.extend(["", f"Median distance among runs that locked in: {median}. "
                  f"Never locked in: {len(trials) - len(locks)}/{len(trials)}."])
    return lines


def paired_test(before, after):
    a, b = [], []
    for left, right in zip(before, after):
        assert [(p.run_id, p.distance_m, p.true_x, p.true_y, p.true_heading_rad) for p in left] == [
            (p.run_id, p.distance_m, p.true_x, p.true_y, p.true_heading_rad) for p in right]
        if left[-1].distance_m == right[-1].distance_m == WORLD.drive_length:
            a.append(left[-1].outcome == "correct")
            b.append(right[-1].outcome == "correct")
    improved = sum(not x and y for x, y in zip(a, b))
    regressed = sum(x and not y for x, y in zip(a, b))
    discordant = improved + regressed
    p = binomtest(improved, discordant, p=0.5).pvalue if discordant else (1.0 if a else None)
    return len(a), improved, regressed, p


def run_suite(output, jobs):
    output.mkdir(parents=True, exist_ok=True)
    left, true_left = analyze_failure_endpoints(output)
    print(f"Endpoints left of x=3.0 m: {left} estimates and {true_left} true poses.", flush=True)
    maps = output / "maps"
    save_maps(maps)
    summary = [
        "# Look-alike localization test",
        "",
        f"[E1 free failure endpoints](failure_endpoints.md) · {left} estimates left of x = 3.0 m "
        f"({true_left} true endpoints). [Endpoint map](figures/failure_endpoints.png).",
        "",
        "Maps have 0.05 m cells, one-cell black walls, and white traversable interiors. "
        "Dimensions are clear inside dimensions. The rectangle doorway opens at the raster edge. "
        "Lidar rays may leave through it, while the existing simulator boundary limits robot movement. "
        "Gray outside the mirrored-room walls stays unknown.",
        "",
        "Each map gets 50 separate E0 tracking starts with the Nav2 filter. A map needs at least "
        "95% correct for all checkpoints and a passing ray-cast and determinism check before E1. "
        "E1 uses 3,000 particles and 200 matched starts per passing map. The second filter adds "
        "the existing footprint check against black cells. Both filters use all black cells as "
        "likelihood seeds. McNemar p-values are two-sided exact tests of paired 10 m outcomes.",
        "",
        "Flip is a subset of wrong direction. Confident-wrong overlaps the wrong outcomes.",
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        prepared = {}
        for name, geometry in GEOMETRIES.items():
            path = maps / f"{name}.yaml"
            world = load_map(path, mode="unknown_unknown")
            field = load_map(path, mode="unknown_unknown", footprint_check=True)
            assert label(world.true_free)[1] == 1
            assert np.array_equal(world.occ, field.occ) and np.array_equal(world.dist, field.dist)
            folder = output / name
            folder.mkdir(exist_ok=True)
            tracking = make_starts(world, n=TRACKING_RUNS, seed=START_SEED + 1, closed_world=world)
            save_starts(folder / "starts_E0.csv", tracking)
            gate = e0_map(pool, world, world, tracking, folder / "runs_E0.csv")
            print(f"{name} E0: {gate.tracking_correct}/{gate.tracking_runs} correct, "
                  f"{gate.tracking_completed}/{gate.tracking_runs} completed, "
                  f"gate {'PASS' if gate.passed else 'FAIL'}", flush=True)
            prepared[name] = geometry, world, field, folder, gate

        for name, (geometry, world, field, folder, gate) in prepared.items():
            summary.extend(["", f"## {geometry}", "", "### E0 tracking", ""])
            summary.extend(f"- {line}" for line in e0_lines(gate))
            if not gate.passed:
                summary.extend(["", "E1 was skipped because this map failed the E0 gate."])
                (output / "summary.md").write_text("\n".join(summary) + "\n")
                continue
            starts = make_starts(world, closed_world=world)
            save_starts(folder / "starts_E1.csv", starts)
            paired = []
            for key, grid in zip(FILTERS, (world, field)):
                print(f"Running {name} E1 {key}", flush=True)
                runs = run_trials(pool, world, grid, starts)
                write_csv(folder / f"runs_E1_{key}.csv", (row for rows in runs for row in rows))
                paired.append(runs)
                title = "Nav2 (unknown_unknown)" if key == "unknown_unknown" else "Footprint check (proposed)"
                summary.extend(["", f"### E1 · {title}", "", *result_table(runs)])
            pairs, improved, regressed, p = paired_test(*paired)
            p_value = "unavailable" if p is None else f"{p:.6g}"
            summary.extend([
                "", "### Paired comparison at 10 m", "",
                "| Complete pairs | Wrong → correct | Correct → wrong | Exact McNemar p |",
                "| ---: | ---: | ---: | ---: |",
                f"| {pairs}/200 | {improved} | {regressed} | {p_value} |",
            ])
            (output / "summary.md").write_text("\n".join(summary) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS / "lookalike")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    run_suite(args.output, args.jobs)
