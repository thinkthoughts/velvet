"""Registered finite domains. Each case is one text line, the exact input given to the Lean drivers."""
import itertools
import random

SEED = 20261222


def array_cases():
    out = []
    for length in range(5):
        for xs in itertools.product((-1, 0, 1), repeat=length):
            for n in (-1, 0, 1, 2):
                out.append((n, list(xs)))
    exhaustive = len(out)
    for m in (2**31 - 1, 2**31, 2**63 - 1, 2**63, 2**64, -(2**63)):
        out += [(m, [m]), (m, [m - 1]), (m, [m + 1]), (m + 1, [m, m]), (m, [m - 1, m])]
    out += [(1, [0] * 50), (1, [0] * 49 + [1]), (1, [1] + [0] * 49), (0, [])]
    boundary = len(out) - exhaustive
    rng = random.Random(SEED)
    for _ in range(500):
        out.append((rng.randint(-5, 5), [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]))
    return out, dict(exhaustive=exhaustive, boundary=boundary, random=500)


def count_cases():
    out = [(n, s) for n in range(65) for s in (0, 1, 2, 63, 64, 2**64)] + [(1000, 7)]
    return out, dict(total=len(out))


def inc_cases():
    """(x, given s0, initial state s)"""
    out = [(x, s, s) for x in range(21) for s in range(21)]
    out += [(1, s, s) for s in (2**63 - 1, 2**63, 2**64 - 1, 2**64)] + [(2**64, 2**64, 2**64)]
    inside = len(out)
    out += [(x, s + 1, s) for x in range(5) for s in range(5)]
    return out, dict(inside=inside, outside=len(out) - inside)


def encode(family, case):
    if family == "array":
        return f"{case[0]};{','.join(map(str, case[1]))}"
    return ";".join(map(str, case))


CASES = dict(array=array_cases, count=count_cases, inc=inc_cases)
