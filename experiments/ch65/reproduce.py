"""Re-run training in a fresh directory. Does not overwrite the release."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import json

HERE = Path(__file__).resolve().parent
SEEDS = [11, 23, 37, 53, 71]
STAGES = ["fit_events", "fit_reader", "fit_slow", "evaluate", "credit",
          "guard", "graph", "river", "stress", "confirm"]

def execute(out, stage, seed=None):
    args = [] if seed is None else [str(seed)]
    log = out / "logs" / (stage + ("_" + str(seed) if args else "") + ".txt")
    print(stage, *args, flush=True)
    with log.open("w") as f:
        proc = subprocess.run([sys.executable, "-u", str(HERE / (stage+".py")), *args],
                              cwd=out, stdout=f, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise RuntimeError(f"{stage} failed. See {log}\n{log.read_text()[-1000:]}")

def rerun(out, seed):
    for stage in STAGES:
        execute(out, stage, seed)
    original = HERE / "runs" / str(seed)
    if original.exists():
        files = sorted(original.glob("*.json"))
        diff = [p.name for p in files if json.loads(p.read_text()) !=
                json.loads((out / "runs" / str(seed) / p.name).read_text())]
        print(f"{seed}: {len(files)-len(diff)}/{len(files)} matching JSON files. Differences: {diff}",flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--output", type=Path, default=Path("rerun"))
    opt = ap.parse_args()
    if opt.jobs < 1 or len(set(opt.seeds)) != len(opt.seeds):
        ap.error("Choose a positive job count and distinct seeds.")
    out = opt.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "logs").mkdir()
    with ThreadPoolExecutor(opt.jobs) as pool:
        list(pool.map(lambda n: rerun(out, n), opt.seeds))
    if 11 in opt.seeds:
        execute(out, "checks")
        execute(out, "benchmark")
    if set(SEEDS).issubset(opt.seeds):
        execute(out, "summarize")
    print(f"Results saved in {out}")
