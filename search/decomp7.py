#!/usr/bin/env python3
"""Exact monotone formula synthesis by Shannon decomposition on partial assignments.

For a monotone Boolean function f on n variables, fixing x_i to 0 gives f0 <= f1, and
f = f0 OR (x_i AND f1).  The script minimises the number of AND/OR gates over all choices
of the next variable, with memoisation over partial assignments.  Constants are one gate
(AND of no wires is true, OR of no wires is false); an input wire is free.
"""
import sys
from functools import lru_cache

def solve(T, n=7):
    R = 1 << n
    FULL = (1 << R) - 1
    def bit(r): return (T >> r) & 1
    # state: (care mask over n bits, value mask) -> truth table over the remaining variables,
    # represented as a 2^n-bit mask with only rows compatible with the assignment relevant.
    # For decomposition we only need f0/f1 as full 2^n masks on the same n inputs:
    # f_b(x) = f(x with bit i set to b) for all x; then f_b is independent of i.
    def restrict(mask, i, b):
        # mask is a 2^n-bit truth table; return the table g(x)=mask[x with bit i=b]
        out = 0
        for x in range(R):
            y = (x & ~(1 << i)) | (b << i)
            if (mask >> y) & 1:
                out |= 1 << x
        return out
    def const(mask):
        return mask == 0 or mask == FULL
    @lru_cache(maxsize=None)
    def cost(mask):
        if const(mask):
            return 1 if mask in (0, FULL) else 0
        # if mask is a projection x_i, cost 0
        for i in range(n):
            v = 1 << i
            proj = 0
            for x in range(R):
                if (x >> i) & 1:
                    proj |= 1 << x
            if mask == proj:
                return 0
        best = 10**9
        for i in range(n):
            f0 = restrict(mask, i, 0)
            f1 = restrict(mask, i, 1)
            if f0 & ~f1:  # not monotone in this variable
                continue
            if f0 == f1:
                best = min(best, cost(f0))
            else:
                best = min(best, cost(f0) + cost(f1) + 2)
        return best
    @lru_cache(maxsize=None)
    def expr(mask):
        if const(mask):
            return "TRUE" if mask == FULL else "FALSE"
        for i in range(n):
            proj = 0
            for x in range(R):
                if (x >> i) & 1:
                    proj |= 1 << x
            if mask == proj:
                return f"x{i}"
        best = None
        bestc = 10**9
        for i in range(n):
            f0 = restrict(mask, i, 0)
            f1 = restrict(mask, i, 1)
            if f0 & ~f1:
                continue
            if f0 == f1:
                c = cost(f0)
                e = expr(f0)
            else:
                c = cost(f0) + cost(f1) + 2
                e = f"(({expr(f0)}) | (x{i} & ({expr(f1)})))"
            if c < bestc:
                bestc, best = c, e
        return best
    target = 0
    for r in range(R):
        if bit(r):
            target |= 1 << r
    print("target_bits", bin(target).count("1"), flush=True)
    print("min_gates", cost(target), flush=True)
    if cost(target) < 10**9:
        print("EXPR", expr(target), flush=True)

if __name__ == "__main__":
    solve(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 7)
