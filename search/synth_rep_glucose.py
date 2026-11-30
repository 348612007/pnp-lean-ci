#!/usr/bin/env python3
"""Glucose version of the 6x6 representation synthesis."""
import sys
from pysat.solvers import Glucose3
from synth_rep import build_cnf, decode

def main(matrix, s):
    n = 6; N = 12
    nv, F, ROWS, g = build_cnf(N, n, n, s, matrix)
    print(f"vars={nv} clauses={len(F)} s={s}", flush=True)
    with Glucose3(bootstrap_with=F) as solver:
        sat = solver.solve()
        print("SAT" if sat else "UNSAT", flush=True)
        if not sat:
            return
        model = solver.get_model()
        gates, so, ok = decode(N, s, model, ROWS, g)
        print("gates", gates, "output", so, "correct", ok)
        if ok:
            print("EXPR", gates)

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 15)
