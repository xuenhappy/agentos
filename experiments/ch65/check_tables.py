"""Check numerical cells in the six experimental tables against the selected run."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAPTER = HERE.parents[1] / "chapters/ch_principle_048fa.tex"


def check(directory):
    tex = CHAPTER.read_text(encoding="utf-8")
    means = json.loads((directory / "summary.json").read_text())
    count = 0

    def compare(label, expected):
        nonlocal count
        table = tex.split(r"\label{tab:r65-" + label + "}", 1)[1]
        middle = table.split(r"\midrule", 1)[1].split(r"\bottomrule", 1)[0]
        rows = [r.split("&")[1:] for r in middle.split(r"\\") if r.strip()]
        if len(rows) != len(expected):
            raise ValueError(f"{label}: expected {len(expected)} rows, found {len(rows)}")
        for i, (cells, names) in enumerate(zip(rows, expected, strict=True)):
            for raw, name in zip(cells, names, strict=True):
                cell = raw.strip()
                if name is None and cell == "---":
                    continue
                mean = means[name]["mean"]
                pct = cell.endswith(r"\%")
                if pct:
                    cell = cell[:-2]
                # All entries in the origin table are expressed in percentage points.
                value = mean * 100 if pct or label == "origin" else mean
                precision = len(cell.partition(".")[2])
                if abs(float(cell) - value) > .5 * 10**(-precision) + 1e-10:
                    raise ValueError(f"{label} row {i+1}: {name} = {value}, manuscript {cell}")
                count += 1
        print(label, len(rows), "rows OK")

    compare("event", [
        [f"scores.{mode}.{m}.f1" for mode in ("normal", "synchronous", "noise")]
        + [f"scores.drift.{m}.{metric}" for metric in ("f1", "center_f1", "tolerant_f1")]
        for m in ("slot", "difference", "fast", "mixed")
    ])
    compare("recall", [
        [None if cue == "wrong" and k == "address" else f"scores.normal.multi_{cue}.{k}"
         for k in ("address", "field", "all3")]
        for cue in ("full", "partial", "source", "tag", "empty", "last", "wrong")
    ])
    compare("confirm", [
        [f"confirm.{mode}.{k}" for k in ("before_f1", "after_f1", "before_exact", "after_exact")]
        for mode in ("normal", "noise", "drift")
    ])
    methods = ["credit.heldout." + m for m in ("random", "recall", "shuffled", "joint", "strong")]
    compare("credit", [
        [f"{method}.{k}" for k in ("old_family_share", "recovery", "loss", "accuracy")]
        for method in methods + ["guard.normal.test"]
    ])
    compare("horizon", [
        [f"life.modes.{method}.{k}" for k in ("mean_particles", "exact2", "exact5", "exact10", "audit")]
        for method in ("fifo", "protected", "protected+sediment", "zoned")
    ])
    compare("origin", [
        [f"life.modes.zoned.{k}{dt}" for k in
         ("direct_exact", "inferred_exact", "direct_wrong", "inferred_wrong", "absent")]
        for dt in (2, 5, 8, 10, 16)
    ])
    print(count, "numeric cells matched at displayed precision")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, nargs="?", default=HERE)
    check(parser.parse_args().results)
