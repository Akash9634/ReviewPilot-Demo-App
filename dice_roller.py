"""Roll a six-sided die from the command line."""

import random


def roll_die() -> int:
    return random.randint(1, 6)


if __name__ == "__main__":
    print(f"You rolled a {roll_die()}.")
