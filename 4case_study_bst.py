"""
Case Study: Build and display a Binary Search Tree (BST).

Enter numbers or letters separated by spaces or commas. The first value is
the root. Smaller values go to the left; larger or equal values go to the
right.
"""

import re


class Node:
    """A BST node containing a displayed value and links to its children."""

    def __init__(self, value, key):
        # Keep the original text for display and a comparable key for ordering.
        self.value = value
        self.key = key
        self.left = None
        self.right = None


def parse_values(text):
    """Validate the input and convert it into display values and sort keys."""
    parts = [part for part in re.split(r"[\s,]+", text.strip()) if part]
    if not parts:
        raise ValueError("Enter at least one number or letter.")

    number_pattern = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)")
    if all(number_pattern.fullmatch(part) for part in parts):
        # Numeric keys make values such as 2 and 10 sort numerically.
        return [(part, float(part)) for part in parts]

    if all(re.fullmatch(r"[A-Za-z]+", part) for part in parts):
        # Compare letters without regard to case while preserving input spelling.
        return [(part, part.lower()) for part in parts]

    raise ValueError(
        "Use only numbers or only alphabetic values, separated by spaces or commas."
    )


def insert(root, value, key):
    """Insert one value; equal keys follow the right branch."""
    if root is None:
        return Node(value, key)

    current = root
    while True:
        if key < current.key:
            if current.left is None:
                current.left = Node(value, key)
                break
            current = current.left
        else:
            # Sending equal keys right ensures every repeated value is kept.
            if current.right is None:
                current.right = Node(value, key)
                break
            current = current.right
    return root


def build_tree(values):
    """Create a BST by inserting values in the order they were entered."""
    root = None
    for value, key in values:
        root = insert(root, value, key)
    return root


def display_tree(root):
    """Print the BST in levels, with simple branches connecting each parent."""
    positions = {}
    levels = []
    next_position = [0]

    def assign_positions(node, depth):
        # Inorder positioning puts left descendants before parents and right
        # descendants after them, keeping the printed tree easy to follow.
        if node.left is not None:
            assign_positions(node.left, depth + 1)
        while depth >= len(levels):
            levels.append([])
        positions[node] = next_position[0]
        levels[depth].append(node)
        next_position[0] += 1
        if node.right is not None:
            assign_positions(node.right, depth + 1)

    assign_positions(root, 0)
    label_width = max(
        len(str(node.value)) for level in levels for node in level
    )
    cell_width = label_width + 4
    cell_width = max(cell_width, 7)
    if cell_width % 2 == 0:
        cell_width += 1
    label_offset = label_width // 2
    width = (next_position[0] - 1) * cell_width + label_width

    def center(node):
        return positions[node] * cell_width + label_offset

    for depth, level in enumerate(levels):
        row = [" "] * width
        if depth > 0:
            for parent in levels[depth - 1]:
                parent_center = center(parent)
                children = [child for child in (parent.left, parent.right)
                            if child is not None]
                for child in children:
                    child_center = center(child)
                    start = min(parent_center, child_center) + 1
                    end = max(parent_center, child_center)
                    for column in range(start, end):
                        row[column] = "-"
                if children:
                    row[parent_center] = "|"

        for node in level:
            label = str(node.value)
            start = center(node) - len(label) // 2
            row[start:start + len(label)] = label
        print("".join(row).rstrip())


def inorder(root):
    """Return values from smallest to largest, including repeated values."""
    if root is None:
        return []
    return inorder(root.left) + [root.value] + inorder(root.right)


def main():
    """Read the values, build the BST, and display the tree and its ordering."""
    print("===== BINARY SEARCH TREE CASE STUDY =====")
    print(
        "Enter numbers or letters separated by spaces or commas; "
        "the first is the root and duplicates go right."
    )
    user_input = input("Enter the hierarchy values: ")

    try:
        values = parse_values(user_input)
        root = build_tree(values)

        print("\nBinary search tree:")
        display_tree(root)
        print("\nInorder traversal:", " -> ".join(inorder(root)))
    except ValueError as error:
        print("\nCould not build the tree:", error)


if __name__ == "__main__":
    # This guard allows the tree functions to be imported without prompting.
    main()
