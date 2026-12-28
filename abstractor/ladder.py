"""The ladder for data in the order of time (kind="series"). No copies made by luck: one equation, in bits.

    decomposability of a division = (differentiation - integration) / boundary cost        above 1: divide

differentiation   how much tighter the parts are than the whole
integration       what the two steps before already tell about the next one; a cut would tear that apart
boundary cost     naming the part whenever it changes, and writing down where each part lies

A box is divided into the smallest number of parts (2 to 9) that pays; then the same inside every part. If nothing pays,
the box is one whole. Stray items are pulled back to their neighbours first, in two ways, and the shorter description wins.
Tested in the lab (Abstractions, cards C95 to C103). Needs numpy, scipy."""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage

from .machine import SMALLEST, distances

MOST, PAST, ROUNDS = 9, 2, 5
TIGHTEST = 1 / 20  # a part may not be tighter than this share of the common spread, else a few equal items look infinitely good


def _entropy(p):
    return 0. if p <= 0 or p >= 1 else float(-(p * np.log2(p) + (1 - p) * np.log2(1 - p)))


def _tidy(name):
    return np.unique(name, return_inverse=True)[1]


def _pull_back(Z, name, items, own_spread):
    """Every item gets the name that costs least: distance to the middle of a part + the price of a change of name.
    Solved exactly from the first item to the last. -> names, or None if fewer than two parts are left"""
    n, next_to = len(Z), items[1:] == items[:-1] + 1
    for _ in range(ROUNDS):
        k = name.max() + 1
        middle = np.stack([Z[name == i].mean(0) for i in range(k)])
        far = ((Z[:, None] - middle[None]) ** 2).sum(2)
        spread = max(far[np.arange(n), name].mean() / Z.shape[1], 1e-9)
        if own_spread:
            size = np.maximum(np.array([far[name == i, i].mean() for i in range(k)]) / Z.shape[1], spread * TIGHTEST)
            cost = far / (2 * size * np.log(2)) + Z.shape[1] / 2 * np.log2(size)
        else:
            cost = far / (2 * spread * np.log(2))
        changed = float((name[1:] != name[:-1])[next_to].mean()) if next_to.any() else 0.
        c = min(max(changed, 1 / n), .5)
        stay, move = -np.log2(1 - c), -np.log2(c / (k - 1))
        best, came = cost[0].copy(), np.zeros((n, k), int)
        for i in range(1, n):
            j = int(best.argmin())
            if next_to[i - 1]:
                jump = best[j] + move < best + stay
                came[i] = np.where(jump, j, np.arange(k))
                best = np.where(jump, best[j] + move, best + stay) + cost[i]
            else:  # a gap in time: any name may follow
                came[i] = j
                best = best[j] + cost[i]
        new = np.zeros(n, int)
        new[-1] = best.argmin()
        for i in range(n - 1, 0, -1):
            new[i - 1] = came[i, new[i]]
        big = np.flatnonzero(np.bincount(new, minlength=k) >= SMALLEST)
        if len(big) < 2:
            return None
        if len(big) < k:  # parts that are too small go to the nearest other one
            keep = np.isin(new, big)
            new = big[((Z[:, None] - middle[big][None]) ** 2).sum(2).argmin(1)] * ~keep + new * keep
        new = _tidy(new)
        if len(new) == len(name) and (new == name).all():
            break
        name = new
    return name


def _left(Y, known):
    """log2 of the determinant of the spread that is left of Y when these columns are known"""
    A = np.column_stack([np.ones(len(Y)), *known])
    rest = Y - A @ np.linalg.lstsq(A, Y, rcond=None)[0]
    return float(np.linalg.slogdet(rest.T @ rest / len(Y) + 1e-9 * np.eye(Y.shape[1]))[1] / np.log(2))


def _own_spreads(rest, name, k):
    """Part i spreads like one common shape, s[i] times as wide. -> log2 det of the shape, log2 of every s, sum of squares"""
    m, r = rest.shape
    s, count = np.ones(k), np.maximum(np.bincount(name, minlength=k), 1)
    shape = lambda s: (rest / s[name][:, None]).T @ rest / m + 1e-9 * np.eye(r)
    for _ in range(20):
        far = (rest @ np.linalg.inv(shape(s)) * rest).sum(1)
        s = np.maximum(np.bincount(name, far, k) / count / r, TIGHTEST)
    S = shape(s)
    return np.linalg.slogdet(S)[1] / np.log(2), np.log2(s), float((rest @ np.linalg.inv(S) * rest / s[name][:, None]).sum())


def decomposability(Z, name, items):
    """-> (height of this division, bits it saves). Z: the items of one box, name: the part of each, items: their places in time"""
    k, (n, d) = name.max() + 1, Z.shape
    size = np.bincount(name)
    middle = np.stack([Z[name == i].mean(0) for i in range(k)])
    across = np.linalg.svd((middle - Z.mean(0)) * np.sqrt(size)[:, None], full_matrices=False)[2][:min(k - 1, d)]
    Y = Z @ across.T  # the directions in which the middles differ
    now = np.flatnonzero(items[PAST:] - items[:-PAST] == PAST) + PAST
    place = d / 2 * (np.log2(size).sum() - np.log2(n))  # every part pays for its place by its own size
    m, r = len(now), Y.shape[1]
    if m < 3 * (PAST * r + k):
        return 0., -place  # too few steps in a row to judge
    box = [(name[now] == i).astype(float) for i in range(1, k)]
    before = [Y[now - t] for t in range(1, PAST + 1)]
    c = float((name[now] != name[now - 1]).mean())
    price = m * (_entropy(c) + c * np.log2(max(k - 1, 1))) + place
    whole = m / 2 * _left(Y[now], before)
    gain = whole - m / 2 * _left(Y[now], [*box, *before])
    # the same with a spread of its own for every part; it costs one number a part and one bit to say so
    A = np.column_stack([np.ones(m), *box, *before])
    rest = Y[now] - A @ np.linalg.lstsq(A, Y[now], rcond=None)[0]
    shape, s, far = _own_spreads(rest, name[now], k)
    count = np.maximum(np.bincount(name[now], minlength=k), 1)
    gain2 = whole - m / 2 * shape - r / 2 * float(count @ s) - (far - m * r) / 2 / np.log(2)
    price2 = price + (np.log2(count).sum() - np.log2(m)) / 2 + 1
    if gain2 - price2 > gain - price:
        gain, price = gain2, price2
    return gain / price, gain - price


def divide(Z, items):
    """-> (names of the smallest division that pays, its height), or (None, the best height seen)"""
    tree, best = linkage(distances(Z), "ward"), 0.
    for k in range(2, MOST + 1):
        start = _tidy(fcluster(tree, k, "maxclust"))
        if start.max() + 1 < k:
            break
        tried = [(decomposability(Z, name, items), name) for name in (_pull_back(Z, start, items, own) for own in (False, True)) if name is not None]
        if not tried:
            continue
        (height, _), name = max(tried, key=lambda t: t[0][1])
        best = max(best, height)
        if height > 1:
            return name, height
    return None, best


def climb(table):
    """table: rows in the order of time. -> list of (parent's items, height, [items of every part]), from large to small; height of the best first cut"""
    D = np.asarray(table, float)
    D = ((D - D.mean(0)) / np.maximum(D.std(0), 1e-9)).astype(np.float32).astype(float)
    todo, cuts, first = [np.arange(len(D))], [], None
    while todo:
        items = todo.pop(0)
        if len(items) < 2 * SMALLEST:
            continue
        name, height = divide(D[items], items)
        first = height if first is None else first
        if name is not None:
            parts = [items[name == i] for i in range(name.max() + 1)]
            cuts.append((items, float(height), parts))
            todo += parts
    return cuts, first
