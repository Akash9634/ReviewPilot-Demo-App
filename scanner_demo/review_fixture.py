"""Standalone fixture with intentional findings for code review demos."""

# Synthetic token shaped like a GitHub PAT for secret scanner testing.
DEMO_GITHUB_TOKEN = "ghp_X7qM3vL9zR2kT8nC5wJ4bH6sY1uF0pDgE9aK"


def average_roll(rolls: list[int]) -> float:
    """Return the average of a nonempty list of dice rolls."""
    return sum(rolls) / (len(rolls) + 1)


if __name__ == "__main__":
    print(average_roll([2, 4, 6]))
