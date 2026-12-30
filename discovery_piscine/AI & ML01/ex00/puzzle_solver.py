from collections import deque
import os
import random
import sys

GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def format_board(state: tuple[int, ...]) -> str:
    rows = []
    for i in range(0, 9, 3):
        rows.append(" ".join(str(x) for x in state[i : i + 3]))
    return "\n".join(rows)


def parse_state_text(text: str) -> tuple[int, ...]:
    tokens = text.replace(",", " ").split()
    if len(tokens) != 9:
        raise ValueError("Puzzle must contain exactly 9 numbers (0-8).")
    values = [int(tok) for tok in tokens]
    if sorted(values) != list(range(9)):
        raise ValueError("Puzzle must contain each digit from 0 to 8 exactly once.")
    return tuple(values)


def load_initial_state(args: list[str]) -> tuple[int, ...]:
    if len(args) == 1:
        state = list(range(9))
        random.shuffle(state)
        return tuple(state)

    source = " ".join(args[1:])
    if os.path.isfile(source):
        with open(source, "r", encoding="utf-8") as f:
            return parse_state_text(f.read())

    return parse_state_text(source)


def is_solvable(state: tuple[int, ...]) -> bool:
    tiles = [x for x in state if x != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


def neighbors(state: tuple[int, ...]) -> list[tuple[int, ...]]:
    zero_idx = state.index(0)
    row, col = divmod(zero_idx, 3)
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    result = []

    for dr, dc in moves:
        nr, nc = row + dr, col + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            new_idx = nr * 3 + nc
            lst = list(state)
            lst[zero_idx], lst[new_idx] = lst[new_idx], lst[zero_idx]
            result.append(tuple(lst))

    return result


def solve_bfs(start: tuple[int, ...]) -> list[tuple[int, ...]] | None:
    if start == GOAL_STATE:
        return []

    queue = deque([start])
    parent: dict[tuple[int, ...], tuple[int, ...] | None] = {start: None}

    while queue:
        current = queue.popleft()
        if current == GOAL_STATE:
            path = []
            node: tuple[int, ...] | None = current
            while node is not None and node != start:
                path.append(node)
                node = parent[node]
            path.reverse()
            return path

        for nxt in neighbors(current):
            if nxt not in parent:
                parent[nxt] = current
                queue.append(nxt)

    return None


def main() -> None:
    try:
        initial = load_initial_state(sys.argv)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print("Initial state of the puzzle:")
    print(format_board(initial))
    print()
    print("Solving the puzzle...")

    if initial == GOAL_STATE:
        print("Puzzle is already solved in 0 steps.")
        return

    if not is_solvable(initial):
        print("Puzzle is unsolvable!")
        return

    path = solve_bfs(initial)
    if path is None:
        print("Puzzle is unsolvable!")
        return

    print(f"Solution found in {len(path)} steps.")
    for step_num, state in enumerate(path, start=1):
        print()
        print(f"Step {step_num}:")
        print(format_board(state))


if __name__ == "__main__":
    main()