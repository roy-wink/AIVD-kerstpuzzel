"""
Find a shortest route per target in order. 
Uses a Breadth-First Search. Fine for now
Coordinates are (row, column), starting at 1.
"""

import argparse
from pathlib import Path
from typing import NamedTuple

from grid import read_grid


# Default board when running directly from an editor.
BOARD = "grid_b.txt"

# Direction -> (wall to check, row change, column change)
DIRECTIONS = {
    "up": ("top", -1, 0),
    "down": ("bottom", 1, 0),
    "left": ("left", 0, -1),
    "right": ("right", 0, 1),
}
# After crossing an edge, move inward from the entry side.
INWARD = {"top": "down", "bottom": "up", "left": "right", "right": "left"}


class Move(NamedTuple):
    robot: str
    direction: str
    start: tuple
    end: tuple


def slide(grid, start, direction, occupied):
    """Return the stopping cell, or None for a loop or a move with no effect."""
    position = start
    seen = set()
    while (position, direction) not in seen:
        seen.add((position, direction))
        side, dr, dc = DIRECTIONS[direction]
        edge = (position, side)
        if edge in grid.walls:
            break

        if edge in grid.overflow:
            next_position, entry = grid.overflow[edge]
            direction = INWARD[entry]
        else:
            row, column = position
            next_position = (row + dr, column + dc)

        if next_position in occupied:
            break
        position = next_position
    else:
        return None

    return position if position != start else None


def solve(grid, robots, target_robot, target):
    """Return a shortest list of moves, or None if the target is unreachable."""
    if target_robot not in robots:
        raise ValueError(f"Unknown robot: {target_robot}")
    for row, column in [*robots.values(), target]:
        if not (1 <= row <= grid.rows and 1 <= column <= grid.columns):
            raise ValueError(f"Position outside the board: {(row, column)}")
    if len(set(robots.values())) != len(robots):
        raise ValueError("Robots must start on different cells.")

    # Every state lists the robot positions in the same order.
    names = tuple(robots)
    target_index = names.index(target_robot)
    start = tuple(robots.values())
    grids = [start]
    # Keep one link per state so we can recover the path without copying it.
    parents = {start: None}

    while grids:
        new_grids = []
        for state in grids:
            if state[target_index] == target:
                steps = []
                while parents[state] is not None:
                    state, move = parents[state]
                    steps.append(move)
                return steps[::-1]

            for i, robot in enumerate(names):
                occupied = set(state)
                occupied.remove(state[i])
                for direction in DIRECTIONS:
                    end = slide(grid, state[i], direction, occupied)
                    if end is None:
                        continue
                    new_state = state[:i] + (end,) + state[i + 1:]
                    if new_state in parents:
                        continue
                    move = Move(robot, direction, state[i], end)
                    parents[new_state] = (state, move)
                    new_grids.append(new_state)
        grids = new_grids

    return None


def solve_sequence(grid, robots, target_robots, targets):
    """Yield each target's moves and final positions, stopping on failure."""
    if len(target_robots) != len(targets):
        raise ValueError("Each target needs exactly one robot.")

    positions = robots.copy()
    for robot, target in zip(target_robots, targets):
        steps = solve(grid, positions, robot, target)
        if steps is not None:
            # Carry all moves forward, including those of helper robots.
            for move in steps:
                positions[move.robot] = move.end
        yield robot, target, steps, positions.copy()
        if steps is None:
            return


def run(board):
    """Load a board and print the moves for each target in order."""
    grid = read_grid(board)
    if not grid.robots or not grid.targets:
        raise ValueError("The board needs [robots] and [targets] sections.")
    names, targets = zip(*grid.targets)
    results = solve_sequence(grid, grid.robots, names, targets)
    for index, (robot, target, steps, positions) in enumerate(results, 1):
        print(f"Target {index}: {robot} to {target}")
        if steps is None:
            print("No solution from the current positions.")
            break
        print(f"Moves: {len(steps)}")
        for number, move in enumerate(steps, 1):
            print(f"{number:2}. {move.robot:6} {move.direction:5} {move.start} -> {move.end}")
        print(f"Final positions: {positions}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Solve an ordered set of robot targets.")
    parser.add_argument("board", nargs="?", help="Board letter or path to a grid file")
    choice = parser.parse_args().board
    if choice is None:
        board = Path(__file__).with_name(BOARD)
    elif len(choice) == 1 and choice.isalpha():
        board = Path(__file__).with_name(f"grid_{choice.lower()}.txt")
    else:
        board = Path(choice)
    run(board)
