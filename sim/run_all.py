"""Run E0, then the baseline and diagnostics if E0 passes."""

import argparse
from pathlib import Path
from time import perf_counter

from .config import BASELINE_MODE, DOOR_ENDPOINTS, RESULTS, UNKNOWN_MODE_LABELS
from .experiments import configurations, run_e0, run_experiment, suite_starts, write_csv
from .report import e0_lines, write_figures, write_summary
from .starts import save_starts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--e0-only", action="store_true", help="Stop after the three sanity checks")
    parser.add_argument("--door", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"),
                        help="Map-frame door endpoints in metres for E3")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--jobs", type=int, default=1, help="Worker processes for tracking and experiment trials")
    parser.add_argument("--e1-mode", choices=UNKNOWN_MODE_LABELS,
                        help="Run E0 and E1 for one mode, skipping E2 and E3")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    started = perf_counter()
    output = args.output or (RESULTS / args.e1_mode if args.e1_mode else RESULTS)
    output.mkdir(parents=True, exist_ok=True)
    e0 = {}
    for mode in (args.e1_mode,) if args.e1_mode else UNKNOWN_MODE_LABELS:
        print(f"Running E0 · {mode}", flush=True)
        result = run_e0(mode, jobs=args.jobs)
        e0[mode] = result
        filename = "runs_E0.csv" if mode == BASELINE_MODE else f"runs_E0_{mode}.csv"
        write_csv(output / filename, result.rows)
        for line in e0_lines(result):
            print(line, flush=True)
    passed = all(result.passed for result in e0.values())
    write_summary(output, e0, [])
    results = []
    if not args.e0_only and passed:
        door = (tuple(args.door[:2]), tuple(args.door[2:])) if args.door else DOOR_ENDPOINTS
        starts = suite_starts(door)
        save_starts(output / "starts.csv", starts)
        for experiment in configurations(door):
            if args.e1_mode and (experiment.mode != args.e1_mode or not experiment.name.startswith("E1_")):
                continue
            print(f"Running {experiment.name}", flush=True)
            results.append((experiment, run_experiment(experiment, starts, output, jobs=args.jobs)))
    write_summary(output, e0, results)
    if results and not args.e1_mode:
        write_figures(output, starts, results)
    print(f"Total runtime: {perf_counter() - started:.2f} s")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
