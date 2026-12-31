"""Exhaustive offline model for slice IDs 0, 2 and 5."""
import argparse
from fractions import Fraction
from itertools import product


def solve(demand, capacity=13):
    """Return the lexicographically fairest feasible integer allocation."""
    if len(demand) != 3 or any(type(n) is not int or n < 0 for n in (*demand, capacity)):
        raise ValueError("Expected three nonnegative integer demands and an integer capacity >= 0")

    def score(allocation):
        ratios = sorted(Fraction(a, d) if d else Fraction(1)
                        for a, d in zip(allocation, demand))
        return ratios, sum(allocation)

    choices = (range(min(d, capacity) + 1) for d in demand)
    feasible = (a for a in product(*choices) if sum(a) <= capacity)
    return max(feasible, key=score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demand", type=int, nargs=3)
    parser.add_argument("--capacity", type=int, default=13)
    args = parser.parse_args()
    print(solve(args.demand, args.capacity))
