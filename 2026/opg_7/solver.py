"""
Find a shortest route per target in order. 
Uses a Breadth-First Search. Fine for now
Coordinates are (row, column), starting at 1.
"""

import time
import argparse
from pathlib import Path
from typing import NamedTuple

from grid import read_grid


# Default board when running directly from an editor.
BOARD = "grid_c.txt"

# Optional: select a numbered finish for a target, e.g. {2: 3}.
# By default, continue from the first finish, as before.
FINISH_CHOICES = {3: 2}

# Direction -> (wall to check, row change, column change)
DIRECTIONS = {
    "up": ("top", -1, 0),
    "down": ("bottom", 1, 0),
    "left": ("left", 0, -1),
    "right": ("right", 0, 1),
}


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
            next_position, direction = grid.cross_edge(position, side)
        else:
            row, column = position
            next_position = (row + dr, column + dc)

        if next_position in occupied:
            break
        position = next_position
    else:
        return None

    return position if position != start else None


def shortest_finishes(grid, robots, target_robot, target):
    """Return one shortest route per distinct final robot configuration."""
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
        # This entire layer is already deduplicated by the parents dictionary.
        # Check all of it before generating any states one move deeper.
        finishes = []
        for state in grids:
            if state[target_index] != target:
                continue
            positions = dict(zip(names, state))
            steps = []
            while parents[state] is not None:
                state, move = parents[state]
                steps.append(move)
            finishes.append((steps[::-1], positions))
        if finishes:
            return finishes

        new_grids = []
        for state in grids:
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

    return []


def solve(grid, robots, target_robot, target):
    """Return the first shortest route for callers that only need one."""
    finishes = shortest_finishes(grid, robots, target_robot, target)
    return finishes[0][0] if finishes else None


def solve_sequence(grid, robots, target_robots, targets, choices=None, report=False):
    """Continue from the chosen finish for each target, including helper robots."""
    if len(target_robots) != len(targets):
        raise ValueError("Each target needs exactly one robot.")

    positions = robots.copy()
    for index, (robot, target) in enumerate(zip(target_robots, targets), 1):
        finishes = shortest_finishes(grid, positions, robot, target)
        if report:
            print(f"Target {index}: {robot} to {target}")
            print(f"Unique shortest finishes: {len(finishes)}")
        if not finishes:
            yield robot, target, None, positions.copy()
            return

        choice = (choices or {}).get(index, 1)
        if not 1 <= choice <= len(finishes):
            raise ValueError(f"Target {index}: choose a finish from 1 to {len(finishes)}.")
        if report and len(finishes) > 1:
            for number, (_, final) in enumerate(finishes, 1):
                marker = " (selected)" if number == choice else ""
                print(f"  {number}. {final}{marker}")

        steps, positions = finishes[choice - 1]
        yield robot, target, steps, positions.copy()


def shift_letter(letter, moves):
    """Advance a target letter by the number of moves, wrapping after Z."""
    return chr(ord("A") + (ord(letter) - ord("A") + moves) % 26)


def run(board):
    """Load a board and print the moves for each target in order."""
    grid = read_grid(board)
    if not grid.robots or not grid.targets:
        raise ValueError("The board needs [robots] and [targets] sections.")
    names, targets, letters = zip(*grid.targets)
    word = ""
    results = solve_sequence(grid, grid.robots, names, targets, FINISH_CHOICES, report=True)
    for index, (robot, target, steps, positions) in enumerate(results, 1):
        if steps is None:
            print("No solution from the current positions.")
            return
        letter = letters[index - 1]
        shifted = shift_letter(letter, len(steps))
        word += shifted
        print(f"Moves: {len(steps)}")
        print(f"Letter: {letter} + {len(steps)} = {shifted}")
        for number, move in enumerate(steps, 1):
            print(f"{number:2}. {move.robot:6} {move.direction:5} {move.start} -> {move.end}")
        print(f"Final positions: {positions}\n")
    print(f"Word: {word}")
    return word


if __name__ == "__main__":
    start_time = time.time()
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
    print(f'\nRuntime: {time.time() - start_time:.2f} seconds')
