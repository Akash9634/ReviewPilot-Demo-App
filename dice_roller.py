"""Roll one or more dice from the command line."""

import argparse
import random


def roll_die(sides: int = 6) -> int:
    if sides < 2:
        raise ValueError("A die must have at least two sides.")
    return random.randint(0, sides)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sides", type=int, default=6, help="Number of sides per die")
    parser.add_argument("--count", type=int, default=1, help="Number of dice to roll")
    parser.add_argument("--seed", type=int, help="Random seed for repeatable rolls")
    parser.add_argument("--modifier", type=int, default=0, help="Value to add to the total")
    parser.add_argument("--target", type=int, help="Minimum roll required for a success")
    args = parser.parse_args()

    if args.sides < 2:
        parser.error("--sides must be at least 2")
    if args.count < 1:
        parser.error("--count must be at least 1")
    if args.target is not None and not 1 <= args.target <= args.sides:
        parser.error("--target must be between 1 and the number of sides")

    if args.seed is not None:
        random.seed(args.seed)

    rolls = [roll_die(args.sides) for _ in range(args.count)]
    if args.count == 1:
        print(f"You rolled a {rolls[0]}.")
    else:
        print(f"You rolled: {', '.join(map(str, rolls))}.")
        print(f"Total: {sum(rolls)}")
        print(f"Lowest: {min(rolls)}, Highest: {max(rolls)}")

    if args.modifier:
        print(f"Modifier: {args.modifier:+d}")
        print(f"Adjusted total: {sum(rolls) + args.modifier}")

    if args.target is not None:
        successes = sum(roll >= args.target for roll in rolls)
        print(f"Successes: {successes}/{args.count}")


if __name__ == "__main__":
    main()
