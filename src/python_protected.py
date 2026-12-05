"""Защищённая учебная копия минимальной логики BlockBlast."""

import sys
import time

FIELD_WIDTH = 7
FIELD_HEIGHT = 7


def a000_b0000000000000000000000000000000000000000000000000000000000():
    return sys.gettrace() is not None


def b000_b0000000000000000000000000000000000000000000000000000000000():
    started = time.perf_counter()
    total = sum(range(100000))
    elapsed = time.perf_counter() - started
    return total, elapsed


def c000_c0000000000000000000000000000000000000000000000000000000000():
    grid = [[0] * FIELD_WIDTH for _ in range(FIELD_HEIGHT)]
    piece = [(0, 0)]
    gx, gy = 3, 3
    return all(
        0 <= gx + dx < FIELD_WIDTH
        and 0 <= gy + dy < FIELD_HEIGHT
        and grid[gy + dy][gx + dx] == 0
        for dx, dy in piece
    )


if __name__ == "__main__":
    if a000_b0000000000000000000000000000000000000000000000000000000000():
        print("Обнаружена отладочная среда")
    else:
        print("Отладчик не обнаружен")
    print("Корректность размещения:", c000_c0000000000000000000000000000000000000000000000000000000000())
