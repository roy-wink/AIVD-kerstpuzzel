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
BOARD = "grid_b.txt"

# Print one example route per word before the final list. (DEBUG)
SHOW_MOVES = True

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


def shift_letter(letter, moves):
    """Advance a target letter by the number of moves, wrapping after Z."""
    return chr(ord("A") + (ord(letter) - ord("A") + moves) % 26)


def solve_sequence(grid, report=False):
    """Keep every word formed by taking a shortest route from each starting state."""
    names = tuple(grid.robots)
    # Each board maps word prefixes to one example route per prefix.
    states = {tuple(grid.robots.values()): {"": ()}}
    for index, (robot, target, letter) in enumerate(grid.targets, 1):
        next_states = {}
        for state, prefixes in states.items():
            positions = dict(zip(names, state))
            # Prefixes sharing this board can reuse the same search.
            for moves, final in shortest_finishes(grid, positions, robot, target):
                shifted = shift_letter(letter, len(moves))
                key = tuple(final[name] for name in names)
                results = next_states.setdefault(key, {})
                for prefix, route in prefixes.items():
                    results.setdefault(prefix + shifted, route + (moves,))
        states = next_states
        if report:
            print(f"Target {index}: {robot} to {target} | Unique boards: {len(states)}")
        if not states:
            break

    # Only the completed word matters once no targets remain.
    words = {}
    for prefixes in states.values():
        for word, route in prefixes.items():
            words.setdefault(word, route)
    return words


def print_route(grid, word, route):
    """Print one reproducible route for a completed word."""
    positions = grid.robots.copy()
    print(f"\nWord: {word}")
    for index, moves in enumerate(route, 1):
        robot, target, letter = grid.targets[index - 1]
        print(f"Target {index}: {robot} to {target}")
        print(f"Letter: {letter} + {len(moves)} = {word[index - 1]}")
        for number, move in enumerate(moves, 1):
            print(f"{number:2}. {move.robot:6} {move.direction:5} {move.start} -> {move.end}")
            positions[move.robot] = move.end
        print(f"Final positions: {positions}")


def run(board, show_moves=SHOW_MOVES):
    """Print all distinct words in alphabetical order."""
    grid = read_grid(board)
    if not grid.robots or not grid.targets:
        raise ValueError("The board needs [robots] and [targets] sections.")
    routes = solve_sequence(grid, report=True)
    words = sorted(routes)
    if show_moves:
        for word in words:
            print_route(grid, word, routes[word])
    print(f"\nPossible words ({len(words)}):")
    for word in words:
        print(word)
    return words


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
