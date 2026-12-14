"""Algoritma Largest Monotonically Increasing Subsequence (LMIS).

Mendukung dua metode:
- Dynamic Programming O(n^2)
- Patience sorting O(n log n)

Serta dua arah (increasing/decreasing) dan dua aturan monoton
(strict atau non-strict).
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Step:
    index: int
    value: int
    length: int
    previous: int | None
    note: str


@dataclass
class LmisResult:
    values: list[int]
    indices: list[int]
    subsequence: list[int]
    direction: str
    strict: bool
    method: str
    steps: list[Step] = field(default_factory=list)
    piles: list[list[int]] = field(default_factory=list)

    @property
    def length(self) -> int:
        return len(self.indices)

    @property
    def total(self) -> int:
        return sum(self.subsequence)


def _prepare(values: list[int], direction: str) -> list[int]:
    if direction not in ("increasing", "decreasing"):
        raise ValueError("Arah harus 'increasing' atau 'decreasing'.")
    return list(values) if direction == "increasing" else [-v for v in values]


def _reconstruct(previous: list[int], end: int) -> list[int]:
    indices: list[int] = []
    while end != -1:
        indices.append(end)
        end = previous[end]
    indices.reverse()
    return indices


def _build_result(
    values: list[int],
    previous: list[int],
    end: int,
    direction: str,
    strict: bool,
    method: str,
    steps: list[Step],
    piles: list[list[int]] | None = None,
) -> LmisResult:
    indices = _reconstruct(previous, end)
    return LmisResult(
        values=list(values),
        indices=indices,
        subsequence=[values[i] for i in indices],
        direction=direction,
        strict=strict,
        method=method,
        steps=steps,
        piles=piles or [],
    )


def solve_dp(
    values: list[int],
    direction: str = "increasing",
    strict: bool = True,
) -> LmisResult:
    """LMIS dengan dynamic programming O(n^2)."""
    if not values:
        raise ValueError("Deret tidak boleh kosong.")

    arr = _prepare(values, direction)
    n = len(arr)
    dp = [1] * n
    previous = [-1] * n
    steps: list[Step] = []
    relation = "<" if strict else "≤"

    for i, x in enumerate(arr):
        best_length = 0
        best_prev = -1
        for j in range(i):
            valid = arr[j] < x if strict else arr[j] <= x
            if valid and dp[j] > best_length:
                best_length = dp[j]
                best_prev = j

        dp[i] = best_length + 1
        previous[i] = best_prev
        if best_prev == -1:
            note = "awal subsequence"
        else:
            note = (
                f"{values[best_prev]} {relation} {values[i]} "
                f"→ lanjut dari indeks {best_prev}"
            )
        steps.append(
            Step(
                index=i,
                value=values[i],
                length=dp[i],
                previous=None if best_prev == -1 else best_prev,
                note=note,
            )
        )

    end = max(range(n), key=lambda k: (dp[k], -k))
    return _build_result(
        values, previous, end, direction, strict, "Dynamic Programming O(n²)", steps
    )


def solve_patience(
    values: list[int],
    direction: str = "increasing",
    strict: bool = True,
) -> LmisResult:
    """LMIS dengan patience sorting O(n log n)."""
    if not values:
        raise ValueError("Deret tidak boleh kosong.")

    arr = _prepare(values, direction)
    n = len(arr)
    tails: list[int] = []
    tail_indices: list[int] = []
    previous = [-1] * n
    steps: list[Step] = []
    piles: list[list[int]] = []

    for i, x in enumerate(arr):
        pos = bisect_left(tails, x) if strict else bisect_right(tails, x)
        if pos > 0:
            previous[i] = tail_indices[pos - 1]

        if pos == len(tails):
            tails.append(x)
            tail_indices.append(i)
            piles.append([i])
            note = f"membuka pile {pos + 1}"
        else:
            tails[pos] = x
            tail_indices[pos] = i
            piles[pos].append(i)
            note = f"menggantikan ujung pile {pos + 1}"

        steps.append(
            Step(
                index=i,
                value=values[i],
                length=pos + 1,
                previous=None if previous[i] == -1 else previous[i],
                note=note,
            )
        )

    end = tail_indices[-1]
    return _build_result(
        values, previous, end, direction, strict, "Patience Sorting O(n log n)", steps, piles
    )


def solve(
    values: list[int],
    method: str = "dp",
    direction: str = "increasing",
    strict: bool = True,
) -> LmisResult:
    if method == "patience":
        return solve_patience(values, direction, strict)
    return solve_dp(values, direction, strict)


@dataclass
class Analysis:
    """Semua jawaban LMIS dan ukuran pohon subsequence."""

    solutions: list[list[int]]
    solution_count: int
    subsequence_count: int


@dataclass
class TreeNode:
    index: int | None
    parent: int | None
    depth: int
    children: list[int] = field(default_factory=list)


def _can_follow(arr: list[int], i: int, j: int, strict: bool) -> bool:
    return j > i and (arr[i] < arr[j] if strict else arr[i] <= arr[j])


def analyze(
    values: list[int],
    direction: str = "increasing",
    strict: bool = True,
    limit: int = 200,
) -> Analysis:
    """Cari semua LMIS (dibedakan berdasarkan indeks), maksimal `limit` jawaban.

    longest[i] = panjang terbesar subsequence yang dimulai dari indeks i.
    ways[i]    = banyaknya cara mencapai panjang tersebut.
    total[i]   = banyaknya subsequence monoton yang dimulai dari indeks i.
    """
    if not values:
        raise ValueError("Deret tidak boleh kosong.")
    arr = _prepare(values, direction)
    n = len(arr)
    longest, ways, total = [1] * n, [1] * n, [1] * n
    for i in range(n - 1, -1, -1):
        best, count = 0, 1
        for j in range(i + 1, n):
            if not _can_follow(arr, i, j, strict):
                continue
            total[i] += total[j]
            if longest[j] > best:
                best, count = longest[j], ways[j]
            elif longest[j] == best:
                count += ways[j]
        longest[i], ways[i] = best + 1, count

    length = max(longest)
    starts = [i for i in range(n) if longest[i] == length]
    solutions: list[list[int]] = []
    stack = [[i] for i in reversed(starts)]
    while stack and len(solutions) < limit:
        path = stack.pop()
        if len(path) == length:
            solutions.append(path)
            continue
        last = path[-1]
        following = [
            j
            for j in range(last + 1, n)
            if longest[j] == longest[last] - 1 and _can_follow(arr, last, j, strict)
        ]
        stack.extend(path + [j] for j in reversed(following))
    return Analysis(solutions, sum(ways[i] for i in starts), sum(total))


def build_tree(
    values: list[int], direction: str = "increasing", strict: bool = True
) -> list[TreeNode]:
    """Pohon semua subsequence monoton dengan akar kosong (node 0).

    Setiap jalur dari akar ke sebuah node adalah satu subsequence. Jumlah node
    bisa mencapai 2^n, jadi periksa `Analysis.subsequence_count` lebih dulu.
    """
    arr = _prepare(values, direction)
    nodes = [TreeNode(None, None, 0)]
    stack = [(0, i) for i in range(len(arr) - 1, -1, -1)]
    while stack:
        parent, i = stack.pop()
        nodes.append(TreeNode(i, parent, nodes[parent].depth + 1))
        current = len(nodes) - 1
        nodes[parent].children.append(current)
        stack.extend(
            (current, j)
            for j in range(len(arr) - 1, i, -1)
            if _can_follow(arr, i, j, strict)
        )
    return nodes


def build_solution_tree(solutions: list[list[int]]) -> list[TreeNode]:
    """Pohon yang hanya memuat cabang menuju jawaban LMIS."""
    nodes = [TreeNode(None, None, 0)]
    for path in solutions:
        current = 0
        for i in path:
            child = next(
                (c for c in nodes[current].children if nodes[c].index == i), None
            )
            if child is None:
                nodes.append(TreeNode(i, current, nodes[current].depth + 1))
                child = len(nodes) - 1
                nodes[current].children.append(child)
            current = child
    return nodes


def parse_sequence(text: str) -> list[int]:
    import re

    tokens = [token for token in re.split(r"[\s,;]+", text.strip()) if token]
    if not tokens:
        raise ValueError("Deret masih kosong.")
    try:
        return [int(token) for token in tokens]
    except ValueError as exc:
        raise ValueError("Deret harus berisi bilangan bulat.") from exc
