"""Solver The Knight's Tour.

Menggunakan heuristik Warnsdorff dengan backtracking dan beberapa
strategi tie-breaking. Mendukung open tour dan closed tour untuk
papan berukuran bebas (default 8 x 8).
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Callable

MAX_REPEATS = 2000  # batas rute berulang saat mencari rute lain

MOVES = (
    (2, 1),
    (1, 2),
    (-2, 1),
    (-1, 2),
    (2, -1),
    (1, -2),
    (-2, -1),
    (-1, -2),
)


@dataclass
class TourResult:
    success: bool
    path: list[tuple[int, int]]
    size: int
    start: tuple[int, int]
    closed: bool
    nodes: int
    elapsed: float
    strategy: str
    message: str = ""


class _Abort(Exception):
    pass


def is_knight_move(a: tuple[int, int], b: tuple[int, int]) -> bool:
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return (dr, dc) in ((1, 2), (2, 1))


def validate_tour(
    path: list[tuple[int, int]], size: int, closed: bool
) -> tuple[bool, str]:
    if len(path) != size * size:
        return False, f"Rute memuat {len(path)} dari {size * size} kotak."
    seen: set[tuple[int, int]] = set()
    for i, (r, c) in enumerate(path):
        if not (0 <= r < size and 0 <= c < size):
            return False, f"Langkah {i + 1} berada di luar papan."
        if (r, c) in seen:
            return False, f"Kotak ({r}, {c}) dikunjungi lebih dari sekali."
        seen.add((r, c))
        if i > 0 and not is_knight_move(path[i - 1], (r, c)):
            return False, f"Langkah {i + 1} bukan gerakan kuda."
    if closed and not is_knight_move(path[-1], path[0]):
        return False, "Rute tidak kembali bertetangga dengan kotak awal."
    return True, "Rute valid."


def _neighbors_table(size: int) -> list[list[list[tuple[int, int]]]]:
    table: list[list[list[tuple[int, int]]]] = []
    for r in range(size):
        row = []
        for c in range(size):
            row.append(
                [
                    (r + dr, c + dc)
                    for dr, dc in MOVES
                    if 0 <= r + dr < size and 0 <= c + dc < size
                ]
            )
        table.append(row)
    return table


def _strategy_list(variant: int = 0) -> list[tuple[str, str, int]]:
    """Urutan strategi. Varian 1 ke atas hanya memakai urutan acak lain."""
    if variant:
        return [
            ("Warnsdorff acak", "random", variant * 1000 + seed)
            for seed in range(1, 25)
        ]
    strategies: list[tuple[str, str, int]] = [
        ("Warnsdorff + pusat", "center", 0),
        ("Warnsdorff + pusat (jauh)", "center_far", 0),
        ("Warnsdorff + titik awal", "start", 0),
        ("Warnsdorff + titik awal (jauh)", "start_far", 0),
    ]
    strategies.extend(
        ("Warnsdorff acak", "random", seed) for seed in range(1, 25)
    )
    return strategies


def _closed_search_starts(
    size: int, preferred: tuple[int, int], limit: int = 4
) -> list[tuple[int, int]]:
    center = (size - 1) / 2.0
    cells = [(r, c) for r in range(size) for c in range(size)]
    cells.sort(key=lambda cell: (cell[0] - center) ** 2 + (cell[1] - center) ** 2)
    starts = cells[:limit]
    if preferred not in starts:
        starts.append(preferred)
    rng = random.Random(size * 1000 + 7)
    pool = [cell for cell in cells if cell not in starts]
    rng.shuffle(pool)
    starts.extend(pool[:2])
    return starts


def _rotate_to_start(
    path: list[tuple[int, int]], start: tuple[int, int]
) -> list[tuple[int, int]]:
    index = path.index(start)
    return path[index:] + path[:index]


def _attempt(
    size: int,
    start: tuple[int, int],
    closed: bool,
    strategy: tuple[str, str, int],
    deadline: float,
    node_cap: int,
    cancel: Callable[[], bool] | None,
) -> TourResult:
    name, tie_mode, seed = strategy
    rng = random.Random(seed)
    neighbors = _neighbors_table(size)
    visited = [[False] * size for _ in range(size)]
    path: list[tuple[int, int]] = [start]
    visited[start[0]][start[1]] = True
    nodes = 0
    started = time.monotonic()

    center = (size - 1) / 2.0

    def tie_break(nr: int, nc: int) -> float:
        if tie_mode == "center":
            return (nr - center) ** 2 + (nc - center) ** 2
        if tie_mode == "center_far":
            return -((nr - center) ** 2 + (nc - center) ** 2)
        if tie_mode == "start":
            return (nr - start[0]) ** 2 + (nc - start[1]) ** 2
        if tie_mode == "start_far":
            return -((nr - start[0]) ** 2 + (nc - start[1]) ** 2)
        return rng.random()

    def degree(r: int, c: int) -> int:
        count = 0
        for nr, nc in neighbors[r][c]:
            if not visited[nr][nc]:
                count += 1
        return count

    def ordered_moves(r: int, c: int) -> list[tuple[int, int]]:
        candidates = []
        for nr, nc in neighbors[r][c]:
            if visited[nr][nc]:
                continue
            candidates.append((degree(nr, nc), tie_break(nr, nc), nr, nc))
        candidates.sort(key=lambda item: (item[0], item[1]))
        return [(nr, nc) for _, _, nr, nc in candidates]

    def dfs(r: int, c: int) -> bool:
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            raise _Abort("Batas jumlah node tercapai.")
        if nodes % 128 == 0:
            if time.monotonic() > deadline:
                raise _Abort("Batas waktu tercapai.")
            if cancel is not None and cancel():
                raise _Abort("Pencarian dibatalkan.")

        if len(path) == size * size:
            return not closed or is_knight_move(path[-1], start)

        outgoing = ordered_moves(r, c)
        if not outgoing:
            return False

        for nr, nc in outgoing:
            visited[nr][nc] = True
            path.append((nr, nc))
            if dfs(nr, nc):
                return True
            path.pop()
            visited[nr][nc] = False
        return False

    try:
        success = dfs(start[0], start[1])
        message = "Rute ditemukan." if success else "Tidak ada rute pada percobaan ini."
    except _Abort as exc:
        success = False
        message = str(exc)

    return TourResult(
        success=success,
        path=list(path) if success else [],
        size=size,
        start=start,
        closed=closed,
        nodes=nodes,
        elapsed=time.monotonic() - started,
        strategy=name,
        message=message,
    )


def find_tour(
    size: int = 8,
    start: tuple[int, int] = (0, 0),
    closed: bool = False,
    time_limit: float = 10.0,
    cancel: Callable[[], bool] | None = None,
    variant: int = 0,
) -> TourResult:
    started = time.monotonic()
    if not (0 <= start[0] < size and 0 <= start[1] < size):
        return TourResult(
            False, [], size, start, closed, 0, 0.0, "-", "Posisi awal di luar papan."
        )
    if size < 5:
        return TourResult(
            False,
            [],
            size,
            start,
            closed,
            0,
            0.0,
            "-",
            "Knight's Tour membutuhkan papan minimal 5 x 5.",
        )
    if closed and size % 2 == 1:
        return TourResult(
            False,
            [],
            size,
            start,
            closed,
            0,
            0.0,
            "-",
            "Closed tour tidak mungkin pada papan berukuran ganjil.",
        )

    # Kuda selalu berpindah warna. Pada papan ganjil, warna kotak sudut lebih
    # banyak satu, sehingga rute harus dimulai dari warna tersebut.
    if size % 2 == 1 and (start[0] + start[1]) % 2 == 1:
        return TourResult(
            False,
            [],
            size,
            start,
            closed,
            0,
            0.0,
            "-",
            "Tidak ada rute dari kotak ini. Pada papan ganjil, kuda harus mulai "
            "dari kotak yang sewarna dengan kotak sudut.",
        )

    deadline = started + time_limit
    total_nodes = 0
    last_message = "Tidak ditemukan rute."
    last_strategy = "-"
    node_cap = 250_000 if size <= 8 else 400_000
    search_starts = _closed_search_starts(size, start) if closed else [start]

    for search_start in search_starts:
        for strategy in _strategy_list(variant):
            remaining = deadline - time.monotonic()
            if remaining <= 0.05:
                break
            attempt = _attempt(
                size,
                search_start,
                closed,
                strategy,
                min(deadline, time.monotonic() + max(0.8, time_limit / 6)),
                node_cap,
                cancel,
            )
            total_nodes += attempt.nodes
            last_message = attempt.message
            last_strategy = attempt.strategy
            if attempt.success:
                path = attempt.path
                if closed and search_start != start:
                    path = _rotate_to_start(path, start)
                return TourResult(
                    True,
                    path,
                    size,
                    start,
                    closed,
                    total_nodes,
                    time.monotonic() - started,
                    attempt.strategy,
                    "Rute ditemukan.",
                )
            if cancel is not None and cancel():
                last_message = "Pencarian dibatalkan."
                break
        if cancel is not None and cancel():
            break
        if time.monotonic() >= deadline:
            break

    return TourResult(
        False,
        [],
        size,
        start,
        closed,
        total_nodes,
        time.monotonic() - started,
        last_strategy,
        last_message,
    )


def _route_key(path: list[tuple[int, int]], closed: bool) -> tuple:
    """Closed tour yang dibaca terbalik tetap dianggap rute yang sama."""
    if closed:
        path = min(path, [path[0]] + path[:0:-1])
    return tuple(path)


def find_another_tour(
    size: int,
    start: tuple[int, int],
    closed: bool,
    known: list[list[tuple[int, int]]],
    time_limit: float = 10.0,
    cancel: Callable[[], bool] | None = None,
) -> TourResult:
    """Cari rute yang belum ada di `known` dari kotak awal yang sama."""
    started = time.monotonic()
    keys = {_route_key(path, closed) for path in known}
    nodes = 0
    first = max(1, len(known))
    for variant in range(first, first + MAX_REPEATS):
        remaining = time_limit - (time.monotonic() - started)
        result = find_tour(size, start, closed, max(0.0, remaining), cancel, variant)
        nodes += result.nodes
        result.nodes = nodes
        result.elapsed = time.monotonic() - started
        if not result.success or _route_key(result.path, closed) not in keys:
            return result
        if cancel is not None and cancel():
            break
    result.success, result.path = False, []
    result.message = "Rute lain tidak ditemukan."
    return result
