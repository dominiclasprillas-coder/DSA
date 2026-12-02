"""
Case Study 3: Build and display a binary expression tree.

Enter an expression such as (A + B) * C. The program parses the expression
and displays its binary tree.
"""

import re


class Node:
    """One expression-tree node: an operator has two children; a value is a leaf."""

    def __init__(self, value, left=None, right=None):
        # Store the operator or operand and the child nodes beneath it.
        self.value = value
        self.left = left
        self.right = right


def tokenize(expression):
    """Split an expression into numbers, variable names, and operator symbols."""
    # Match valid tokens while also capturing any character that is not valid.
    token_pattern = re.compile(
        r"\s+|(?:\d+(?:\.\d*)?|\.\d+)|[A-Za-z][A-Za-z0-9_]*|[()+\-*/^]|."
    )
    tokens = []

    for match in token_pattern.finditer(expression):
        token = match.group()
        if token.isspace():
            # Whitespace separates tokens but does not affect the expression.
            continue
        if token in "+-*/^()":
            # Operators and parentheses are already single-character tokens.
            tokens.append(token)
        elif re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)", token):
            # Keep numeric text as-is so it can be converted when evaluating.
            tokens.append(token)
        elif re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", token):
            # Names start with a letter and may contain more letters, digits,
            # or underscores.
            tokens.append(token)
        else:
            # Report the exact location of an unsupported character.
            raise ValueError(
                "Invalid character {!r} at position {}.".format(
                    token, match.start()
                )
            )

    if not tokens:
        raise ValueError("The expression cannot be empty.")
    return tokens


class ExpressionParser:
    """Convert the token list into a tree using recursive-descent parsing."""

    def __init__(self, tokens):
        # The index tracks the next token the parser needs to read.
        self.tokens = tokens
        self.index = 0

    def current(self):
        """Return the next token, or None when all tokens have been read."""
        if self.index < len(self.tokens):
            return self.tokens[self.index]
        return None

    def consume(self, expected=None):
        """Read one token and optionally check that it is the expected symbol."""
        token = self.current()
        if token is None:
            raise ValueError("Unexpected end of expression.")
        if expected is not None and token != expected:
            raise ValueError(
                "Expected {!r}, but found {!r}.".format(expected, token)
            )
        self.index += 1
        return token

    def parse(self):
        """Parse the full expression and reject any leftover tokens."""
        root = self.parse_expression()
        if self.current() is not None:
            raise ValueError(
                "Unexpected token {!r}. Check the operators and parentheses."
                .format(self.current())
            )
        return root

    def parse_expression(self):
        """Parse addition and subtraction, which have the lowest precedence."""
        node = self.parse_term()
        while self.current() in ("+", "-"):
            operator = self.consume()
            right = self.parse_term()
            # Each operator becomes a parent node with left and right branches.
            node = Node(operator, node, right)
        return node

    def parse_term(self):
        """Parse multiplication and division, above addition/subtraction."""
        node = self.parse_unary()
        while self.current() in ("*", "/"):
            operator = self.consume()
            right = self.parse_unary()
            node = Node(operator, node, right)
        return node

    def parse_unary(self):
        """Handle unary signs, representing minus as a binary multiplication."""
        if self.current() == "+":
            # A leading plus does not change the value, so parse its operand.
            self.consume("+")
            return self.parse_unary()
        if self.current() == "-":
            # Multiplying by -1 keeps every operator node in the tree binary.
            self.consume("-")
            return Node("*", Node("-1"), self.parse_unary())
        return self.parse_power()

    def parse_power(self):
        """Parse exponentiation as right-associative and stronger than a sign."""
        node = self.parse_primary()
        if self.current() == "^":
            self.consume("^")
            # Parsing the right side as unary makes 2^3^2 mean 2^(3^2).
            node = Node("^", node, self.parse_unary())
        return node

    def parse_primary(self):
        """Parse a number, variable, or parenthesized sub-expression."""
        token = self.current()
        if token is None:
            raise ValueError("Expected a number, variable, or parenthesized expression.")

        if token == "(":
            self.consume("(")
            node = self.parse_expression()
            self.consume(")")
            return node

        if token in "+-*/^)":
            raise ValueError(
                "Unexpected operator or closing parenthesis {!r}.".format(token)
            )

        self.consume()
        return Node(token)


def parse_expression(expression):
    """Tokenize and parse a complete expression."""
    tokens = tokenize(expression)
    return tokens, ExpressionParser(tokens).parse()


def display_tree(node):
    """Print each level with horizontal branches under its parent nodes."""
    positions = {}
    levels = []
    next_position = [0]

    def assign_positions(current, depth):
        if current.left is not None:
            assign_positions(current.left, depth + 1)
        while depth >= len(levels):
            levels.append([])
        positions[current] = next_position[0]
        levels[depth].append(current)
        next_position[0] += 1
        if current.right is not None:
            assign_positions(current.right, depth + 1)

    assign_positions(node, 0)
    def display_label(current):
        return "({})".format(current.value)

    cell_width = max(
        len(display_label(current)) for level in levels for current in level
    ) + 2
    cell_width = max(cell_width, 5)
    if cell_width % 2 == 0:
        cell_width += 1
    width = next_position[0] * cell_width

    def center(current):
        return positions[current] * cell_width + cell_width // 2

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

        for current in level:
            label = display_label(current)
            start = center(current) - len(label) // 2
            row[start:start + len(label)] = label
        print("".join(row).rstrip())


def main():
    """Run the case study: read an expression and display its tree."""
    print("===== BINARY EXPRESSION TREE CASE STUDY =====")
    print("Use +, -, *, /, ^, parentheses, and variables.")
    expression = input("Enter a mathematical expression: ").strip()

    try:
        tokens, root = parse_expression(expression)

        print("\nBinary expression tree:")
        display_tree(root)

    except ValueError as error:
        print("\nCould not process the expression:", error)


if __name__ == "__main__":
    # This guard allows the functions to be imported without starting the prompts.
    main()
