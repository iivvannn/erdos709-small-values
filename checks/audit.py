"""Audit two logs and run small controls. No external dependencies."""
from itertools import combinations, product
from math import gcd, lcm
from pathlib import Path
import sys
import verify

ROOT = Path(__file__).resolve().parents[1]
HEADER = 'k a b c fragments forced_points forced_steps'
TOTALS = {10: (1, 0, 0), 11: (2, 0, 0), 12: (5, 10, 0),
          13: (5, 562, 7), 14: (9, 285679, 647)}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read_log(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    require(lines and lines[0] == HEADER and lines[-1] == "PASS", path)
    rows = {}
    for line in lines[1:-1]:
        k, a, b, c, f, x, y = map(int, line.split())
        key = (k, a, b, c)
        require(key not in rows and min(x, y) >= 0, line)
        require(f == a * c * (2**b-1), line)
        rows[key] = (f, x, y)
    return rows


def check_tables(left, right):
    rows = read_log(left)
    require(rows == read_log(right), 'the two logs differ')
    expected = {(a+b+c+1, a, b, c)
                for a, b, c in product(range(1, 14), repeat=3)
                if 9 <= a+b+c <= 13 and a <= c
                and min(a*b, b*c) > a+b+c}
    require(rows.keys() == expected, 'missing or unexpected rows')
    print(len(expected), 'rows agree in all fields. Coverage and fragment counts OK.')
    print('k triples forced_points forced_steps total')
    for k in TOTALS:
        values = [rows[key] for key in expected if key[0] == k]
        x = sum(v[1] for v in values)
        y = sum(v[2] for v in values)
        require((len(values), x, y) == TOTALS[k], ('paper totals', k))
        print(k, len(values), x, y, x+y)
    for k, a, b, c in expected:
        if k <= 12:
            m0 = max(0, b*c-k-int(a < c))
            for s in range(k-m0, k+1):
                require(s > a*c or s*(s-b) > a*b*(a*c-s), (k,a,b,c,s))
    print('All eight cases in the hand proof excluded.')


def lower_examples():
    # Build an actual solution to the simultaneous congruences, then
    # list all multiples directly, without using the formula for their union.
    for q in (0, 1, 2, 17, 100):
        B = 140*q + 13
        mods = [(B+j-i, -i) for i in range(3) for j in (0, 6)]
        X, period = 0, 1
        for d, r in mods:
            g = gcd(period, d)
            require((r-X) % g == 0, (B, d))
            X += period * (((r-X)//g * pow(period//g, -1, d//g)) % (d//g))
            period = lcm(period, d)
        X += period
        lo, hi = X-B+5, X+2*B-3
        require(lo > 0 and hi-lo+1 == 3*(B+6)-25, (lo, hi))
        points = {p-X for d, _ in mods
                  for p in range(((lo+d-1)//d)*d, hi+1, d)}
        require(points == {0, 1, 2, B, B+6}, (B, points))
    print('Five explicit lower-bound examples checked.')


def small_controls():
    V = list(verify.fragments(2, 3, 2))
    for k in (2, 3, 4):
        direct = {frozenset(C) for C in combinations(V, k)
                  if all(verify.compatible(p, q) for p, q in combinations(C, 2))}
        found = [frozenset(C) for C in verify.families(V, k)]
        require(len(found) == len(direct) and set(found) == direct, k)
    print('Clique enumeration agrees with brute force on a 28-vertex test.')
    require(verify.reason([(0,1,2), (0,1,3)], 4) == 0, 'equal points')
    require(verify.reason([(0,1,2), (1,2,3)], 4) == 1, 'equal steps')
    # Actual multiples of 3,4,5 in 1,...,15. The verifier must not
    # discard their fragments. In a proof run it would stop on such a case.
    good = ((0,3,5,7), (1,4,7), (2,6,8))
    V = list(verify.fragments(3, 4, 2))
    require(any(set(C) == set(good) for C in verify.families(V, 3)),
            'valid example missing from graph')
    try:
        verify.reason(good, 9)
    except RuntimeError as err:
        require(err.args == (('unresolved family', good),), err)
    else:
        raise ValueError('valid example incorrectly excluded')
    print('Both exclusion types detected. Realizable family left unresolved as required.')


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        paths = [ROOT / 'results' / f'{name}.txt' for name in ('python', 'cpp')]
    elif len(args) == 2:
        paths = list(map(Path, args))
    else:
        raise SystemExit('usage: python3 checks/audit.py [python-log cpp-log]')
    check_tables(*paths)
    lower_examples()
    small_controls()
    print('PASS')
