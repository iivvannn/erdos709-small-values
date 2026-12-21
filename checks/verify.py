"""Erdos 709. Run with Python 3.10+ and no external packages."""
from itertools import combinations as pairs


def fragments(a, b, c):
    for m in range(1, b + 1):
        for ys in pairs(range(a, a+b), m):
            for x in range(a):
                for z in range(a+b, a+b+c):
                    yield (x, *ys, z)


def compatible(p, q):
    ge = le = False
    for i, j in zip(p, p[1:]):
        for u, v in zip(q, q[1:]):
            if i <= u and v <= j:
                ge = True
            if u <= i and j <= v:
                le = True
    return not (ge and le)


def families(V, size):
    # A set of vertices is represented by its bit mask.
    adj = [0] * len(V)
    for i, j in pairs(range(len(V)), 2):
        if compatible(V[i], V[j]):
            adj[i] |= 1 << j
            adj[j] |= 1 << i

    def visit(pool, need):
        if not need:
            yield ()
            return
        # Greedily color the pool, one independent class at a time.
        unused, color, stack = pool, 0, []
        while unused:
            color += 1
            allowed = unused
            while allowed:
                bit = allowed & -allowed
                i = bit.bit_length() - 1
                unused ^= bit
                allowed = (allowed ^ bit) & ~adj[i]
                if color >= need:
                    stack.append(i)
        for i in reversed(stack):
            pool ^= 1 << i
            for tail in visit(pool & adj[i], need-1):
                yield (V[i],) + tail

    yield from visit((1 << len(V)) - 1, size)


def reason(C, t):
    rows = []

    def reduce_row(v):
        for j, r in rows:
            a = v[j]
            if a:
                v = [r[j]*x - a*y for x, y in zip(v, r)]
        return v

    for p in C:
        for i, j, h in zip(p, p[1:], p[2:]):
            v = [0] * t
            v[i], v[j], v[h] = 1, -2, 1
            r = reduce_row(v)
            if any(r):
                if r.count(0) == t-2 and min(r) == -max(r):
                    return 0
                rows.append((next(i for i, x in enumerate(r) if x), r))
    for i, j in pairs(range(t), 2):
        v = [0] * t
        v[i], v[j] = 1, -1
        if not any(reduce_row(v)):
            return 0
    for p, q in pairs(C, 2):
        v = [0] * t
        v[p[1]] += 1
        v[p[0]] -= 1
        v[q[1]] -= 1
        v[q[0]] += 1
        if not any(reduce_row(v)):
            return 1
    raise RuntimeError(("unresolved family", C))


def verify():
    print("k a b c fragments forced_points forced_steps")
    for k in range(10, 15):
        for a in range(1, k):
            for b in range(1, k):
                c = k-1-a-b
                if a > c or a*b < k:
                    continue
                V = list(fragments(a, b, c))
                count = [0, 0]
                for C in families(V, k):
                    count[reason(C, k-1)] += 1
                print(k, a, b, c, len(V), *count, flush=True)
    print("PASS")


if __name__ == "__main__":
    verify()
