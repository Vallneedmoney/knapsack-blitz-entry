#!/usr/bin/env python3
"""0/1 Knapsack Blitz — exact solver, fastest wins.

Reads one batch from /input/<id>.in, writes one answer per case to
/output/<id>.out. Python 3.13, standard library only.

Per case, after dropping items that can never help (weight > W, value 0),
the solver picks the cheapest exact method the case's shape allows:

  * every usable item fits            -> sum of values
  * n <= 30                            -> meet in the middle
  * otherwise                          -> array DP over capacities or over
    values, whichever dimension is smaller. The brief guarantees every
    case meets n x W <= 2,000,000 or n x total value <= 2,000,000 (or one
    of the two methods above), so the DP is at most ~2M list-comprehension
    elements. The DP step is one slice assignment per item, which runs at
    C speed; no Python-level loop walks the table.

No dominance pruning: in 0/1 knapsack an item beaten on both weight and
value by another item can still belong to the optimum together with that
item (e.g. W=10, items (4,40) and (6,30): the optimum 70 uses both), so
dropping it would be wrong. Same-weight grouping is wrong for the same
reason.

Deterministic: same input bytes -> same output bytes, every run.
"""

import os
import sys
from bisect import bisect_right

INF = 10 ** 18


def solve_case(items, W):
    """items: list of (weight, value). Returns the max total value."""
    # Drop what can never help: too heavy, or worth nothing (taking a
    # zero-value item only eats capacity, so some optimum skips it).
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if len(usable) <= 30:
        return _meet_in_middle(usable, W)
    if W <= total_v:
        if W <= 200000:
            return _dp_capacity(usable, W)
    elif total_v <= 200000:
        return _dp_value(usable, W, total_v)
    # Unreachable on inputs that meet the brief's bounds (then one DP
    # dimension is at most 2,000,000 / n <= 65,000). Exact fallback for
    # out-of-spec inputs: the Pareto frontier never allocates by W or by
    # total value, only by the number of unbeaten (weight, value) pairs.
    return _frontier(usable, W)


def _frontier(items, W):
    """Pareto-frontier DP: pairs no other pair beats on both coordinates.

    frontier holds (weight, value) pairs, weights strictly increasing,
    values strictly increasing. Merging the shifted copy back in and
    pruning keeps it so. Exact, and its size is bounded by the number of
    distinct subset weights, never by W or by the total value.
    """
    frontier = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in frontier if w + wi <= W]
        if not cand:
            continue
        merged = frontier + cand
        merged.sort()
        out = []
        best = -1
        for w, v in merged:
            if v > best:
                if out and out[-1][0] == w:
                    out[-1] = (w, v)
                else:
                    out.append((w, v))
                best = v
        frontier = out
    return frontier[-1][1]


def _dp_capacity(items, W):
    """dp[w] = best value with capacity w. One slice assignment per item."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        dp[wi:] = [a if a >= b + vi else b + vi for a, b in zip(dp[wi:], dp)]
    return dp[W]


def _dp_value(items, W, total_v):
    """dp[v] = lightest weight reaching exactly value v (INF if none)."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b + wi else b + wi for a, b in zip(dp[vi:], dp)]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _enumerate(items, W):
    """All subset (weight, value) pairs of items, pruned to the Pareto
    frontier whenever the list grows past 8192 pairs."""
    cur = [(0, 0)]
    for wi, vi in items:
        cur += [(w + wi, v + vi) for w, v in cur if w + wi <= W]
        if len(cur) > 8192:
            cur.sort()
            out = []
            best = -1
            for w, v in cur:
                if v > best:
                    if out and out[-1][0] == w:
                        out[-1] = (w, v)
                    else:
                        out.append((w, v))
                    best = v
            cur = out
    return cur


def _meet_in_middle(items, W):
    """Exact meet in the middle. Each half enumerated by doubling.

    A half is pruned to its Pareto frontier whenever it grows past 8192
    pairs: for any subset the frontier holds a pair at most as heavy and
    at least as valuable, so the optimum over the pruned halves is the
    true optimum, and the halves stay small on dense random weights.
    """
    half = len(items) // 2
    left = _enumerate(items[:half], W)
    right = _enumerate(items[half:], W)
    right.sort()
    # Keep, per weight, the best value so far: strictly increasing values.
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            if rw and rw[-1] == w:
                rv[-1] = v
            else:
                rw.append(w)
                rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w)
        if i:
            got = v + rv[i - 1]
            if got > ans:
                ans = got
    return ans


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = os.listdir(in_dir)
        in_name = next(n for n in names if n.endswith(".in"))
        in_path = os.path.join(in_dir, in_name)
        out_path = os.path.join(out_dir, in_name[:-3] + ".out")
        os.makedirs(out_dir, exist_ok=True)
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, W)))
    with open(out_path, "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main(sys.argv)
