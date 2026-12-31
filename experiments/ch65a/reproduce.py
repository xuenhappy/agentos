"""Run from any directory with Python 3.10+ and NumPy. No network or GPU needed."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import numpy as np
import baseline as b
import discovery as d


def run(number):
    out = {}
    for strength in (0, .15, .25, .55):
        for idx, row in enumerate(b.run_world(82103 + number, strength).values()):
            for key, value in zip(("purity", "offered", "correct_fit", "acc"), row):
                if np.isfinite(value) and (idx != 2 or key == "acc"):
                    out[f"base_{strength:.2f}_{idx}_{key}"] = value
    for scenario in d.SCENARIOS:
        values = d.run_world(191000 + number, scenario)
        for key, value in zip(d.METRICS, values):
            out[scenario[0] + "_" + key] = value
    for cue in (0, .15, .25):
        for key, value in d.route_trial(191000 + number, cue).items():
            out[f"route_{cue:.2f}_{key}"] = value
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--worlds", type=int, default=20)
    p.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / 'runs')
    args = p.parse_args()
    if args.jobs < 1 or args.worlds < 2:
        p.error("Use at least one process and two worlds")
    args.output.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, range(args.worlds)))
    names = list(results[0])
    with (args.output / "worlds.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["world"] + names)
        for j, row in enumerate(results):
            writer.writerow([j]+[f"{row[k]:.12f}" for k in names])
    with (args.output / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["metric", "mean", "population_sd", "sample_se"])
        for k in names:
            values = np.array([r[k] for r in results])
            writer.writerow([k, f"{values.mean():.10f}", f"{values.std():.10f}",
                             f"{values.std(ddof=1)/np.sqrt(len(values)):.10f}"])
    print(f"Completed {args.worlds} worlds per configuration. Output in {args.output}")


if __name__ == "__main__":
    main()
