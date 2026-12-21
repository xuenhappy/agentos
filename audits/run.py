"""Run independent finite checks without importing the implementations under test."""
from pathlib import Path
import subprocess
import sys


SUITES = {
    "concepts": "第 1–19 章",
    "control": "第 20–22、52–76 章",
    "memory": "第 23–51 章（49A 另列）",
    "learning": "第 49A、77–103 章",
    "embodiment": "第 104–131 章及附录 A–H",
    "systems": "第 132–158 章及附录 I–P",
    "development": "第 159–188 章及附录 Q–Y",
}


def main():
    for suite, title in SUITES.items():
        path = Path(__file__).with_name(suite + ".py")
        subprocess.run([sys.executable, "-I", str(path)], check=True)
        print(f"{title}　独立复算通过", flush=True)


if __name__ == "__main__":
    main()
