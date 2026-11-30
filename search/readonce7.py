#!/usr/bin/env python3
"""Enumerate every read-once AND/OR formula on 7 inputs, with its truth-table mask.

A formula with 7 distinct leaves and 6 binary gates is exactly a 6-gate circuit for a
function that depends on all seven inputs (the dependency graph is a tree).  The script
prints whether the target truth table is represented, and one expression if it is.
"""
import sys, time

N = 7
FULL = (1 << (1 << N)) - 1

def var_mask(i):
    m = 0
    for x in range(1 << N):
        if (x >> i) & 1:
            m |= 1 << x
    return m

def main(table):
    target = int(table)
    var = [var_mask(i) for i in range(N)]
    dp = {1 << i: {var[i]} for i in range(N)}
    label = {var[i]: f"x{i}" for i in range(N)}
    parent = {}
    t0 = time.time()
    for size in range(2, N + 1):
        for S in range(1, 1 << N):
            if S.bit_count() != size:
                continue
            low = S & -S
            res = set()
            sub = (S - 1) & S
            while sub:
                A, B = sub, S ^ sub
                if A & low and B:
                    for f in dp.get(A, ()):
                        for g in dp.get(B, ()):
                            for m, op in ((f & g, "and"), (f | g, "or")):
                                if m not in res:
                                    res.add(m)
                                    if m not in label:
                                        label[m] = None
                                        parent[m] = (op, f, g)
                sub = (sub - 1) & S
            dp[S] = res
        print(f"size={size} functions={len(dp.get((1 << size) - 1, set()))} elapsed={time.time()-t0:.1f}s", flush=True)
    allset = dp[(1 << N) - 1]
    print("readonce_functions", len(allset), flush=True)
    if target in allset:
        print("FOUND")
        def expr(m):
            if label.get(m):
                return label[m]
            op, a, b = parent[m]
            return f"({expr(a)} {op} {expr(b)})"
        print("EXPR", expr(target))
    else:
        print("NOT FOUND")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else 0)
