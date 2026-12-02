"""
Case Study: Solve the Tower of Hanoi puzzle using recursion.

The goal is to move every disk from the source peg to the destination peg.
Only one disk may be moved at a time, and a larger disk may never sit on top
of a smaller disk.
"""


def generate_hanoi_moves(disk_count, source, auxiliary, destination):
    """Yield the recursive solution as individual disk moves."""
    if disk_count <= 0:
        raise ValueError("The number of disks must be a positive integer.")

    if disk_count == 1:
        yield {"disk": 1, "from": source, "to": destination}
        return

    yield from generate_hanoi_moves(
        disk_count - 1, source, destination, auxiliary
    )
    yield {"disk": disk_count, "from": source, "to": destination}
    yield from generate_hanoi_moves(
        disk_count - 1, auxiliary, source, destination
    )


def solve_hanoi(disk_count, source, auxiliary, destination):
    """Print the moves recursively and return the total number of moves."""
    moves = list(generate_hanoi_moves(
        disk_count, source, auxiliary, destination
    ))
    for move in moves:
        print("Move disk {} from {} to {}.".format(
            move["disk"], move["from"], move["to"]
        ))
    return len(moves)


def main():
    """Get the puzzle size, solve it, and display the move total."""
    print("===== TOWER OF HANOI CASE STUDY =====")
    try:
        disk_count = int(input("Enter the number of disks: ").strip())
        move_count = solve_hanoi(disk_count, "A", "B", "C")
    except ValueError as error:
        print("Could not solve the puzzle:", error)
        return

    print("\nPuzzle solved in {} moves.".format(move_count))


if __name__ == "__main__":
    # This guard lets the solver be imported without prompting for input.
    main()
