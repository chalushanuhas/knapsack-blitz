import sys
from bisect import bisect_right


def solve_mitm(items, cap):
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    # Enumerate right half, then keep only Pareto-optimal (weight, value) pairs.
    rw = [0]
    rv = [0]
    for w, v in right:
        rw += [x + w for x in rw]
        rv += [x + v for x in rv]
    pairs = sorted(zip(rw, rv))
    pw = []
    pv = []
    best_v = -1
    for w, v in pairs:
        if w > cap:
            break
        if v > best_v:
            pw.append(w)
            pv.append(v)
            best_v = v

    lw = [0]
    lv = [0]
    for w, v in left:
        lw += [x + w for x in lw]
        lv += [x + v for x in lv]

    best = 0
    for w, v in zip(lw, lv):
        if w <= cap:
            cand = v + pv[bisect_right(pw, cap - w) - 1]
            if cand > best:
                best = cand
    return best


def solve_dp_cap(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        if w <= cap:
            dp[w:] = [x if x >= y + v else y + v for x, y in zip(dp[w:], dp)]
    return dp[cap]


def solve_dp_val(items, cap, total_v):
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [x if x <= y + w else y + w for x, y in zip(dp[v:], dp)]
    for v in range(total_v, -1, -1):
        if dp[v] <= cap:
            return v
    return 0


def solve_bnb(items, cap):
    # Sort by value density, best first.
    items = sorted(items, key=lambda it: it[1] / it[0], reverse=True)
    n = len(items)
    ws = [w for w, _ in items]
    vs = [v for _, v in items]
    pref_w = [0] * (n + 1)
    pref_v = [0] * (n + 1)
    for i in range(n):
        pref_w[i + 1] = pref_w[i] + ws[i]
        pref_v[i + 1] = pref_v[i] + vs[i]

    # Greedy lower bound.
    best = 0
    room = cap
    for w, v in items:
        if w <= room:
            room -= w
            best += v

    # Iterative DFS; stack entries are (index, capacity_left, value).
    stack = [(0, cap, 0)]
    while stack:
        i, room, val = stack.pop()
        if val > best:
            best = val
        if i >= n:
            continue
        # Fractional-knapsack upper bound from item i with `room` capacity.
        # Find furthest j such that items[i:j] fit entirely.
        target = pref_w[i] + room
        j = bisect_right(pref_w, target, i, n + 1) - 1
        bound = val + (pref_v[j] - pref_v[i])
        if j < n:
            rem = room - (pref_w[j] - pref_w[i])
            if rem > 0:
                bound += rem * vs[j] // ws[j] + 1
        if bound <= best:
            continue
        w = ws[i]
        v = vs[i]
        # Push exclude first so include is explored first.
        stack.append((i + 1, room, val))
        if w <= room:
            stack.append((i + 1, room - w, val + v))
    return best


def solve_case(items, cap):
    base = 0
    filt = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if v <= 0:
            continue
        if w <= 0:
            base += v
        elif w <= cap:
            filt.append((w, v))
            total_w += w
            total_v += v
    if not filt:
        return base
    if total_w <= cap:
        return base + total_v
    cap = min(cap, total_w)
    n = len(filt)
    if n <= 40:
        return base + solve_mitm(filt, cap)
    cost_cap = n * cap
    cost_val = n * total_v
    if cost_cap <= 30_000_000 and cost_cap <= cost_val:
        return base + solve_dp_cap(filt, cap)
    if cost_val <= 30_000_000:
        return base + solve_dp_val(filt, cap, total_v)
    return base + solve_bnb(filt, cap)


def main():
    import os
    raw = None
    out_path = None
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            raw = f.read()
        out_path = "/output/" + name[:-3] + ".out"
    else:
        raw = sys.stdin.buffer.read()
    data = list(map(int, raw.split()))
    if not data:
        return
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        n = data[pos]
        cap = data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            if pos + 1 >= len(data):
                break
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, cap)))
    text = "\n".join(out) + "\n"
    if out_path:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
