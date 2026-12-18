"""Read a puzzle 7 board. Positions are one-based (row, column) pairs."""

from configparser import ConfigParser
from dataclasses import dataclass, field
from pathlib import Path
import sys


# After crossing an edge, move inward from the entry side.
INWARD = {"top": "down", "bottom": "up", "left": "right", "right": "left"}


@dataclass
class Grid:
    rows: int
    columns: int
    walls: set       # ((row, column), side), recorded from both cells
    overflow: dict   # (position, exit side) -> (new position, entry side)
    robots: dict = field(default_factory=dict)
    targets: list = field(default_factory=list)

    def cross_edge(self, position, side):
        """Return the destination and travel direction for a paired edge."""
        destination, entry = self.overflow[position, side]
        return destination, INWARD[entry]


def read_grid(filename):
    config = ConfigParser()
    with open(filename, encoding="utf-8-sig") as f:
        config.read_file(f)

    rows = config.getint("size", "rows")
    columns = config.getint("size", "columns")
    if min(rows, columns) < 1:
        raise ValueError("The board must have at least one cell.")

    # Pair cells in edge order, reversing one edge when specified.
    edges = {
        "left": [(r, 1) for r in range(1, rows + 1)],
        "right": [(r, columns) for r in range(1, rows + 1)],
        "top": [(1, c) for c in range(1, columns + 1)],
        "bottom": [(rows, c) for c in range(1, columns + 1)],
    }
    overflow = {}
    unpaired = set(edges)
    for side, line in config["overflow"].items():
        other, order = line.split()
        if side == other or not {side, other} <= unpaired:
            raise ValueError(f"Invalid or duplicate edge: {side}, {other}")
        unpaired -= {side, other}
        a, b = edges[side], edges[other]
        if len(a) != len(b):
            raise ValueError("Paired edges must have equal lengths.")
        if order == "reversed":
            b = b[::-1]
        elif order != "same":
            raise ValueError(f"Unknown order: {order}")
        for p, q in zip(a, b):
            overflow[p, side] = (q, other)
            overflow[q, other] = (p, side)
    if unpaired:
        raise ValueError(f"Unpaired edges: {unpaired}")

    walls = set()
    for side, lines in config["walls"].items():
        if side not in ("right", "bottom"):
            raise ValueError("Specify walls on the right or bottom of a cell.")
        for line in lines.splitlines():
            if not line.strip():
                continue
            r, c = map(int, line.split())
            if not (1 <= r <= rows and 1 <= c <= columns):
                raise ValueError(f"Wall outside the board: {line}")
            wall = ((r, c), side)
            walls.add(wall)
            if wall in overflow:
                walls.add(overflow[wall])
            elif side == "right":
                walls.add(((r, c + 1), "left"))
            else:
                walls.add(((r + 1, c), "top"))

    def position(row, column):
        row, column = int(row), int(column)
        if not (1 <= row <= rows and 1 <= column <= columns):
            raise ValueError(f"Position outside the board: {(row, column)}")
        return row, column

    robots = {}
    if "robots" in config:
        for name, coordinates in config["robots"].items():
            robots[name] = position(*coordinates.split())

    targets = []
    if "targets" in config:
        for line in config["targets"]["order"].splitlines():
            if not line.strip():
                continue
            fields = line.split()
            if len(fields) != 4:
                raise ValueError(f"Expected robot, row, column and letter: {line}")
            name, row, column, letter = fields
            if len(letter) != 1 or not letter.isascii() or not letter.isalpha():
                raise ValueError(f"Expected a single letter A-Z: {letter}")
            if name not in robots:
                raise ValueError(f"Unknown target robot: {name}")
            targets.append((name, position(row, column), letter.upper()))

    return Grid(rows, columns, walls, overflow, robots, targets)


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("grid_a.txt")
    grid = read_grid(filename)
    print(f"{grid.rows} rows, {grid.columns} columns")
    print(f"{len(grid.walls) // 2} walls, {len(grid.overflow) // 2} edge connections")
