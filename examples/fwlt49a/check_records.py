"""只读校验原下载包的 18 份 CSV 与 6 组跨种子统计。无需导入包中的代码。"""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent / "original"
SEEDS = (13, 37, 71)
METRICS = ("parallel", "sequential", "reopen_first", "reopen_second",
           "no_recall", "flip_conflict")
SCHEMA = {
    "film": (("phase",), METRICS),
    "token": (("phase",), METRICS),
    "none": (("phase",), METRICS),
    "fair": (("phase",), METRICS + ("exact_reverse",)),
    "dynamics": (("kind", "h"), ("mse", "relative")),
    "control": (("policy",), ("success", "use1", "utility")),
}


def verify_files(folder):
    expected = {}
    for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        checksum, name = line.split("  ", 1)
        if Path(name).name != name or name in expected:
            raise ValueError(f"清单路径或重复项目异常：{name}")
        expected[name] = checksum
    if len(expected) != 27 or set(folder.glob("*.csv")) != {
            folder / f"{key}_{seed}.csv" for key in SCHEMA for seed in SEEDS}:
        raise ValueError("源文件或数据文件清单不全")
    for name, checksum in expected.items():
        if sha256((folder / name).read_bytes()).hexdigest() != checksum:
            raise ValueError(f"文件内容改变：{name}")
    return len(expected)


def read_means(folder, prefix):
    grouping, metrics = SCHEMA[prefix]
    rows = defaultdict(dict)
    for seed in SEEDS:
        with (folder / f"{prefix}_{seed}.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                group = "/".join(row[col] for col in grouping)
                if seed != int(row["seed"]) or seed in rows[group]:
                    raise ValueError((prefix, group, seed))
                if prefix != "dynamics" and int(row["n"]) != (16384 if prefix == "control" else 4096):
                    raise ValueError(f"样本计数异常：{prefix}")
                if "mode" in row and row["mode"] != ("film" if prefix == "fair" else prefix):
                    raise ValueError(f"输入通道标记异常：{prefix}")
                rows[group][seed] = {col: float(row[col]) for col in metrics}
    for group, members in rows.items():
        if set(members) != set(SEEDS):
            raise ValueError(f"{prefix} {group} 缺少种子")
        for seed, data in members.items():
            if prefix == "dynamics":
                baseline = rows["copy/" + group.split("/")[1]][seed]["mse"]
                # 记录中用单精度取比，不能要求双精度除法的末位相同。
                if not isclose(data["mse"] / baseline, data["relative"], rel_tol=1e-6):
                    raise ValueError(("relative", group, seed))
            if prefix == "control":
                if not isclose(data["success"] - 0.15 * data["use1"], data["utility"]):
                    raise ValueError(("utility", group, seed))
    return {group: {col: mean(v[col] for v in members.values()) for col in metrics}
            for group, members in rows.items()}


def verify(folder=BASE):
    verify_files(folder)
    ref = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    groups = {prefix: read_means(folder, prefix) for prefix in SCHEMA}
    for prefix, group in groups.items():
        if ref[prefix] != group:
            raise ValueError(f"三种子均值与原汇总不符：{prefix}")
    return groups


if __name__ == "__main__":
    data = verify()
    cases = sum(len(group) for group in data.values())
    means = sum(len(row) for group in data.values() for row in group.values())
    print(f"27 个清单文件均一致。18 份 CSV，{cases * len(SEEDS)} 条数据，{cases} 组，{means} 个均值核对通过。")
    for prefix, groups in data.items():
        for group, row in groups.items():
            print(f"{prefix}/{group}", *(f"{k}={v:.8f}" for k, v in row.items()))
