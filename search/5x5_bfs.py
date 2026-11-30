#!/usr/bin/env python3
"""Breadth-first enumeration of small circuits over one-hot row/column inputs.

A circuit wire is a 25-bit mask of the cells of a 5x5 table on which the wire is true.
Input wires are the five full rows and the five full columns.  A gate is AND, OR or NOT
of earlier wires (NOT reads one wire).  Gates may read no wire only as the constants
produced by an empty AND/OR; here the constant false (mask 0) is added by the AND of two
disjoint inputs, and the constant true (mask ALL) by their OR, both at cost one.

The script prints the number of distinct masks by gate count and, when the target is
reachable, one expression for it.  All of this runs on the GitHub runner.
"""
import sys, time

def build_init(n=5):
    init = {}
    for i in range(n):
        init[( (1 << n) - 1) << (n * i)] = f"u{i}"
    for j in range(n):
        m = 0
        for i in range(n):
            m |= 1 << (n * i + j)
        init[m] = f"v{j}"
    return init

def search(table, max_gates, n=5):
    ALL = (1 << (n * n)) - 1
    init = build_init(n)
    known = {m: 0 for m in init}
    label = dict(init)
    parent = {}
    frontier = dict.fromkeys(init, 0)
    print(f"table={table} target_bits={bin(table).count('1')} max_gates={max_gates}")
    t0 = time.time()
    for k in range(1, max_gates + 1):
        new = {}
        items = list(known.items())
        for a, ca in frontier.items():
            # NOT of one wire
            m = (~a) & ALL
            if m not in known or known[m] > k:
                if m not in new:
                    new[m] = k
                    parent[m] = ("not", a, None)
            for b, cb in items:
                if ca + cb + 1 != k:
                    continue
                for m, op in ((a & b, "and"), (a | b, "or")):
                    if m not in known or known[m] > k:
                        if m not in new:
                            new[m] = k
                            parent[m] = (op, a, b)
        for m, c in new.items():
            known[m] = c
        frontier = new
        print(f"gates={k} new={len(new)} known={len(known)} elapsed={time.time()-t0:.1f}s", flush=True)
        if table in known:
            print(f"FOUND gates={known[table]}")
            def expr(m):
                if m in label:
                    return label[m]
                op, a, b = parent[m]
                if op == "not":
                    return f"(not {expr(a)})"
                return f"({expr(a)} {op} {expr(b)})"
            print("EXPR", expr(table))
            return True
    print("NOT FOUND")
    return False

if __name__ == "__main__":
    table = int(sys.argv[1]) if len(sys.argv) > 1 else 9741537
    max_gates = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    search(table, max_gates, n)
