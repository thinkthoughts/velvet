"""Intended behaviour, written from the English description and not from any Lean contract.

array: is every element strictly below the threshold?
count: count up from zero to n, return n, and leave n in the state, whatever the state was.
inc:   add x to the state.
"""


def array(case):
    threshold, elements = case
    for e in elements:
        if e >= threshold:
            return "some false"
    return "some true"


def count(case):
    n, _initial_state = case
    return f"some {n} {n}"


def inc(case):
    x, _given, state = case
    return str(state + x)


REFERENCE = dict(array=array, count=count, inc=inc)
