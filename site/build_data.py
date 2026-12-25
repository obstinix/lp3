"""Collects the numbers shown on the results page into site/data.json.

python site/build_data.py           writes the file
python site/build_data.py --check   fails if the file is out of date

The study results come from results/. The algorithm counts come from running the compiled programs
(set LP3_BIN if they are not in algorithms/build)."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "site" / "data.json"
BIN = Path(os.environ.get("LP3_BIN", ROOT / "algorithms" / "build"))


def program(name, *arguments):
    path = shutil.which(name, path=str(BIN)) or sys.exit(f"{name} is not built in {BIN}")
    return subprocess.run([path, *map(str, arguments)], capture_output=True, text=True, check=True).stdout


def quicksort(n):
    lines = program("quicksort", n).splitlines()[1:4]
    return {"n": n, "rows": [{"input": line[:16].strip(), "last": int(line[16:30]), "random": int(line[30:])} for line in lines]}


def fibonacci(n):
    return {"n": n, "calls": int(re.search(r"Recursion: (\d+) calls", program("fibonacci", n)).group(1))}


def collect():
    names = ("fares", "spam", "churn", "diabetes", "orders")
    studies = {name: json.loads((ROOT / "results" / f"{name}.json").read_text(encoding="utf-8")) for name in names}
    return {**studies, "quicksort": quicksort(10_000), "fibonacci": [fibonacci(n) for n in (10, 20, 30, 40)]}


if __name__ == "__main__":
    collected = collect()
    if "--check" in sys.argv:
        sys.exit(0 if json.loads(OUTPUT.read_text(encoding="utf-8")) == collected else "site/data.json is out of date. Run: python site/build_data.py")
    OUTPUT.write_text(json.dumps(collected, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
