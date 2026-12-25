import random
from collections.abc import Callable

# What each carrier earns, in thousands: PAY[(my price, their price)] = (mine, theirs)
PAY = {("high", "high"): (60, 60), ("high", "low"): (5, 80), ("low", "high"): (80, 5), ("low", "low"): (20, 20)}
MOVES = ("high", "low")
Strategy = Callable[[list[str], list[str]], str]  # my past moves, their past moves -> my next move


def best_reply(theirs: str) -> str:
    return max(MOVES, key=lambda mine: PAY[(mine, theirs)][0])


def equilibria() -> list[tuple[str, str]]:
    """Pairs where neither side gains by changing alone. The game is the same from both sides."""
    return [(a, b) for a in MOVES for b in MOVES if best_reply(b) == a and best_reply(a) == b]


def always_low(mine: list[str], theirs: list[str]) -> str:
    return "low"


def copy_last(mine: list[str], theirs: list[str]) -> str:
    return theirs[-1] if theirs else "high"


def repeat(a: Strategy, b: Strategy, rounds: int = 100, mistakes: float = 0, seed: int = 1) -> tuple[int, int]:
    """Total earnings after many rounds. mistakes: how often a move is misread as the other one."""
    rng, total = random.Random(seed), [0, 0]
    first: list[str] = []
    second: list[str] = []
    for _ in range(rounds):
        moves = [a(first, second), b(second, first)]
        moves = [MOVES[1 - MOVES.index(m)] if rng.random() < mistakes else m for m in moves]
        first.append(moves[0])
        second.append(moves[1])
        for i, gain in enumerate(PAY[(moves[0], moves[1])]):
            total[i] += gain
    return total[0], total[1]


if __name__ == "__main__":
    for theirs in MOVES:
        print(f"If they price {theirs}, my best reply is {best_reply(theirs)}")
    print("Equilibrium:", equilibria())
    print("Copy against copy:     ", repeat(copy_last, copy_last))
    print("Low against low:       ", repeat(always_low, always_low))
    print("Copy against low:      ", repeat(copy_last, always_low))
    print("Copy, with 5% mistakes:", repeat(copy_last, copy_last, mistakes=0.05))
