"""Runs the compiled programs and checks them against simple, independent answers.

Set LP3_BIN to the folder with the programs if it is not algorithms/build."""

import heapq
import itertools
import os
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

BIN = Path(os.environ.get("LP3_BIN", Path(__file__).parent.parent / "algorithms" / "build"))


def run(program, *arguments, ok=True):
    path = shutil.which(program, path=str(BIN)) or pytest.fail(f"{program} is not built in {BIN}")
    result = subprocess.run([path, *map(str, arguments)], capture_output=True, text=True, timeout=30)
    assert (result.returncode == 0) == ok, result.stderr
    return result.stdout if ok else result.stderr


def test_fibonacci():
    a, b = 0, 1
    for n in range(93):
        assert f"F({n}) = {a}\n" in run("fibonacci", n)
        a, b = b, a + b
        if n == 25:
            break
    assert "F(92) = 7540113804746346429\n" in run("fibonacci", 92)
    assert "Recursion: 177 calls" in run("fibonacci", 10)
    assert "from 0 to 92" in run("fibonacci", 93, ok=False)
    assert "whole number" in run("fibonacci", "ten", ok=False)


def test_knapsack_example():
    assert run("knapsack", 50, "10:60", "20:100", "30:120") == "Value 220, weight 50 of 50\nItems: 2 3\n"


def test_knapsack_counts_items_without_weight():
    assert run("knapsack", 5, "0:10", "5:5").startswith("Value 15,")
    assert run("knapsack", 0, "0:10").startswith("Value 10,")


def test_knapsack_against_every_combination():
    rng = random.Random(3)
    for _ in range(60):
        items = [(rng.randint(0, 12), rng.randint(0, 30)) for _ in range(rng.randint(1, 8))]
        capacity = rng.randint(0, 40)
        best = max(sum(v for _, v in c) for r in range(len(items) + 1) for c in itertools.combinations(items, r) if sum(w for w, _ in c) <= capacity)
        first, second = run("knapsack", capacity, *(f"{w}:{v}" for w, v in items)).splitlines()
        value, weight = map(int, re.match(r"Value (\d+), weight (\d+) of", first).groups())
        chosen = [items[int(i) - 1] for i in second.removeprefix("Items:").replace("none", "").split()]
        assert value == best == sum(v for _, v in chosen)
        assert weight == sum(w for w, _ in chosen) <= capacity


@pytest.mark.parametrize("arguments", [(-3, "5:5"), (5, "x"), (5, "1:"), (5, "-1:4"), ("x", "1:1"), (5,)])
def test_knapsack_rejects_bad_input(arguments):
    assert run("knapsack", *arguments, ok=False)


def codes(output):
    *lines, last = output.splitlines()
    return dict(line.split(" ") for line in lines), int(last.split()[0])


def test_huffman_example():
    found, bits = codes(run("huffman", "a:5", "b:9", "c:12", "d:13", "e:16", "f:45"))
    assert found == {"f": "0", "c": "100", "d": "101", "a": "1100", "b": "1101", "e": "111"}
    assert bits == 224


def test_huffman_is_optimal_and_decodable():
    rng = random.Random(4)
    for _ in range(40):
        counts = {chr(97 + i): rng.randint(1, 50) for i in range(rng.randint(1, 15))}
        found, bits = codes(run("huffman", *(f"{s}:{c}" for s, c in counts.items())))
        assert set(found) == set(counts)
        assert not any(a != b and found[b].startswith(found[a]) for a in found for b in found)
        # The cost of an optimal code is the sum of all merged weights.
        heap, optimal = list(counts.values()), 0
        heapq.heapify(heap)
        while len(heap) > 1:
            merged = heapq.heappop(heap) + heapq.heappop(heap)
            optimal += merged
            heapq.heappush(heap, merged)
        assert bits == sum(counts[s] * len(c) for s, c in found.items()) == (optimal or counts["a"])


def test_huffman_rejects_bad_input():
    assert "listed twice" in run("huffman", "a:1", "a:2", ok=False)
    assert "count of a" in run("huffman", "a:0", ok=False)


def test_nqueens():
    for n, expected in enumerate([1, 0, 0, 2, 10, 4, 40, 92, 352], 1):
        assert run("nqueens", n).startswith(f"{expected} solutions")
    boards = run("nqueens", 6, "--all").strip().split("\n\n")[1:]
    assert len(set(boards)) == 4
    for board in boards:
        columns = [row.split(" ").index("Q") for row in board.splitlines()]
        assert len(columns) == len(set(columns)) == len({r + c for r, c in enumerate(columns)}) == len({r - c for r, c in enumerate(columns)}) == 6
    assert "from 1 to 12" in run("nqueens", 13, ok=False)


def test_quicksort_shows_the_worst_case():
    n = 2000
    rows = {line[:16].strip(): list(map(int, line[16:].split())) for line in run("quicksort", n).splitlines()[1:4]}
    worst = n * (n - 1) // 2
    assert rows["already sorted"][0] == worst
    assert rows["already sorted"][1] < worst / 20
    assert rows["all equal"] == [worst, worst]
    assert max(rows["shuffled"]) < worst / 20
