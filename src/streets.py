"""Planar geometry helpers shared with the original vector-tile preparation."""


def center(g):
    return [round(sum(c) / len(g), 1) for c in zip(*g)]


def area(g):
    return 0.5 * sum(a * d - b * c for (a, b), (c, d) in zip(g, g[1:] + [g[0]]))
