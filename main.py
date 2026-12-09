#!/usr/bin/env python3
"""Exact 0/1 knapsack solver -- make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads a batch of cases (first line T, then per case "N W" followed by N
"weight value" lines) and writes one line per case: the maximum total
value that fits in capacity W. Every answer is the exact optimum.

I/O: the grader mounts the case at /input/<id>.in and expects the
answers at /output/<id>.out; with no /input present the program reads
stdin and writes stdout instead (handy for local checks). With two
arguments it reads <infile> and writes <outfile>.

Strategy, picked per case from the shape of the instance (the kit's
rules guarantee every case meets at least one of the four bounds):
  * items heavier than W or worth 0 can never help; weight-0 items of
    positive value are always taken;
  * if every usable item fits, the answer is their total value;
  * otherwise the cheapest exact method wins: DP over capacities,
    DP over values (min weight for each value), or meet-in-the-middle
    for n <= 30. All three are exact; no heuristic is ever used.

Python 3.13, standard library only, deterministic, no network, no
clock, no randomness.
"""

import os
import sys
from bisect import bisect_right


def dp_weight(items, W):
    """0/1 knapsack by capacity. dp[c] = best value with weight <= c.

    For small capacities a plain backwards loop wins (no slice copies);
    for larger ones a single list comprehension per item (walrus keeps
    the shifted value in one pass) wins. Crossover measured ~W=450.
    """
    dp = [0] * (W + 1)
    if W <= 400:
        for w, v in items:
            for c in range(W, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
    else:
        for w, v in items:
            dp[w:] = [a if a >= (bv := b + v) else bv
                      for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_value(items, W, total_value):
    """0/1 knapsack by value. dp[v] = min weight reaching value v.

    Answer: the largest v with dp[v] <= W.
    """
    INF = 1 << 62
    V = total_value
    dp = [INF] * (V + 1)
    dp[0] = 0
    if V <= 400:
        for w, v in items:
            for c in range(V, v - 1, -1):
                nw = dp[c - v] + w
                if nw < dp[c]:
                    dp[c] = nw
    else:
        for w, v in items:
            dp[v:] = [a if a <= (bw := b + w) else bw
                      for a, b in zip(dp[v:], dp[:V + 1 - v])]
    for v in range(V, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def meet_in_the_middle(items, W):
    """Exact meet-in-the-middle for small n.

    Right half: all subset (weight, value) pairs that fit, sorted by
    weight and pruned to the Pareto frontier (strictly rising value).
    Left half: every subset, binary-searched against the frontier.
    """
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    subs = [(0, 0)]
    for w, v in right:
        subs += [(a + w, b + v) for a, b in subs if a + w <= W]
    subs.sort()
    rw = []
    rv = []
    best = -1
    for w, v in subs:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)

    lsubs = [(0, 0)]
    for w, v in left:
        lsubs += [(a + w, b + v) for a, b in lsubs if a + w <= W]

    ans = 0
    br = bisect_right
    for w, v in lsubs:
        i = br(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def prune_by_weight(items, W):
    """Keep, per weight w, only the top W//w items by value.

    Exact: any feasible solution holds at most W//w items of weight w,
    and swapping a taken item for an untaken higher-valued item of the
    same weight never hurts, so some optimum uses only those top items.
    This collapses cases with far more items than capacity slots (e.g.
    n=20000, W=60: only ~280 items survive).
    """
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    out = []
    ap = out.append
    for w, vs in groups.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        for v in vs:
            ap((w, v))
    return out


def solve_case(items, W, total_value):
    """Pick the cheapest exact method for this case."""
    n = len(items)
    if n == 0:
        return 0
    if n > 2 * W:
        # Many more items than capacity slots: most items of any one
        # weight can never be taken together; prune them exactly.
        items = prune_by_weight(items, W)
        n = len(items)
        total_value = sum(v for _, v in items)
        if n == 0:
            return 0
    cost_w = n * W
    cost_v = n * total_value
    if n <= 30:
        # Meet-in-the-middle costs ~2**(n/2) subset steps; use it only
        # when both DPs would be more expensive.
        if (1 << (n // 2 + 3)) < cost_w and (1 << (n // 2 + 3)) < cost_v:
            return meet_in_the_middle(items, W)
    if cost_w <= cost_v:
        return dp_weight(items, W)
    return dp_value(items, W, total_value)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    p = 1
    out = []
    append = out.append
    for _ in range(t):
        n_in = nums[p]
        W = nums[p + 1]
        p += 2
        base = 0
        tot_w = 0
        tot_v = 0
        items = []
        ap = items.append
        # Flat slice pairs: (weight, value) per item.
        for w, v in zip(nums[p:p + 2 * n_in:2], nums[p + 1:p + 2 * n_in + 1:2]):
            if v == 0 or w > W:
                continue
            if w == 0:
                base += v
                continue
            ap((w, v))
            tot_w += w
            tot_v += v
        p += 2 * n_in
        if not items:
            append(str(base))
        elif tot_w <= W:
            # Every usable item fits: take them all.
            append(str(base + tot_v))
        else:
            append(str(base + solve_case(items, W, tot_v)))
    return ("\n".join(out) + "\n").encode()


def main():
    args = sys.argv[1:]
    in_path = None
    out_path = None
    if len(args) >= 2:
        in_path, out_path = args[0], args[1]
    elif os.path.isdir("/input"):
        try:
            names = sorted(n for n in os.listdir("/input")
                           if n.endswith(".in"))
        except OSError:
            names = []
        if names:
            in_path = "/input/" + names[0]
            out_path = "/output/" + names[0][:-3] + ".out"
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        result = solve_all(data)
        d = os.path.dirname(out_path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
