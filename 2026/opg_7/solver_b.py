"""Run puzzle 7b with the shared solver. Positions start at (1, 1)."""

from pathlib import Path

from solver import run


BOARD = Path(__file__).with_name("grid_b.txt")
ROBOTS = {"red": (4, 2), "yellow": (6, 5), "blue": (2, 7)}

# Book, camera, alien, ghost, music, play.
TARGET_ROBOT = ["yellow", "blue", "red", "yellow", "red", "blue"]
TARGET = [(3, 4), (8, 1), (6, 6), (5, 2), (2, 1), (4, 8)]


if __name__ == "__main__":
    run(BOARD, ROBOTS, TARGET_ROBOT, TARGET)
