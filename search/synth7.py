#!/usr/bin/env python3
"""SAT synthesis of a small AND/OR/NOT circuit for an arbitrary 7-input truth table.

The CNF is the gate-level encoding of PEqualNP.Library.LRAT.LinkN.enc2 (the same variable
layout as notes/data/lrat-link/gennot.py), with the symmetry-breaking clauses left out.
python-sat's Glucose3 finds a model; the model is decoded into gates and checked against
the truth table with the root circuit semantics.  Everything runs on the GitHub runner.
"""
import sys
from pysat.solvers import Glucose3

def build_cnf(n, s, T):
    R = 1 << n
    A = R + n + s + 2
    def ix(kd, j, a):
        return (kd * (s + 1) + j) * A + a
    def P(v): return v + 1
    def Q(v): return -(v + 1)
    def L(v, b): return P(v) if b else Q(v)
    def bit(r, k): return (r >> k) & 1 == 1
    def g(r): return (T >> r) & 1 == 1
    F = []
    # operation: one of op0, op1, op2, op3 is true; op3 is the constant-false gate
    for j in range(s):
        F.append([P(ix(0, j, 0)), P(ix(0, j, 1)), P(ix(0, j, 2)), P(ix(0, j, 3))])
    # sources: at least one earlier wire for each of the two operand slots
    for sd in (1, 2):
        for j in range(s):
            F.append([P(ix(sd, j, k)) for k in range(n + j + 1)])
    # a selected source has the value of its wire
    for sd in (1, 2):
        for j in range(s):
            for r in range(R):
                for k in range(n + j + 1):
                    if k < n:
                        F.append([Q(ix(sd, j, k)), L(ix(sd + 3, j, r), bit(r, k))])
                    elif k < n + j:
                        F.append([Q(ix(sd, j, k)), Q(ix(sd + 3, j, r)), P(ix(3, k - n, r))])
                        F.append([Q(ix(sd, j, k)), P(ix(sd + 3, j, r)), Q(ix(3, k - n, r))])
                    else:
                        F.append([Q(ix(sd, j, k)), Q(ix(sd + 3, j, r))])
    # gate semantics
    for j in range(s):
        for r in range(R):
            o0, o1, o2, o3 = (ix(0, j, t) for t in range(4))
            w, u1, u2 = ix(3, j, r), ix(4, j, r), ix(5, j, r)
            F += [[Q(o0), Q(w), P(u1)], [Q(o0), Q(w), P(u2)], [Q(o0), P(w), Q(u1), Q(u2)],
                  [Q(o1), P(w), Q(u1)], [Q(o1), P(w), Q(u2)], [Q(o1), Q(w), P(u1), P(u2)],
                  [Q(o2), P(w)], [Q(ix(0, j, 3)), P(w), P(u1)], [Q(ix(0, j, 3)), Q(w), Q(u1)]]
    # output: one wire, equal to the table on every row
    F.append([P(ix(6, 0, k)) for k in range(n + s + 1)])
    for r in range(R):
        for k in range(n + s + 1):
            if k < n:
                if bit(r, k) != g(r):
                    F.append([Q(ix(6, 0, k))])
            elif k < n + s:
                F.append([Q(ix(6, 0, k)), L(ix(3, k - n, r), g(r))])
            elif g(r):
                F.append([Q(ix(6, 0, k))])
    nv = 10 * (s + 1) * A
    return nv, F

def decode(n, s, T, model):
    R = 1 << n
    A = R + n + s + 2
    val = {x for x in model if x > 0}
    def Tbit(kd, j, a): return ((kd * (s + 1) + j) * A + a + 1) in val
    gates = []
    for j in range(s):
        op = None
        if Tbit(0, j, 0): op = "and"
        elif Tbit(0, j, 1): op = "or"
        elif Tbit(0, j, 2): op = "not"
        elif Tbit(0, j, 3): op = "constfalse"
        else: raise RuntimeError("no op")
        s1 = next((k for k in range(n + j + 1) if Tbit(1, j, k)), None)
        s2 = next((k for k in range(n + j + 1) if Tbit(2, j, k)), None)
        gates.append((op, [k for k in (s1, s2) if k is not None]))
    so = next(k for k in range(n + s + 1) if Tbit(6, 0, k))
    def evalrow(r):
        w = [bool((r >> i) & 1) for i in range(n)]
        for op, ins in gates:
            v = [w[i] if i < len(w) else False for i in ins]
            if op == "and":
                w.append(all(v) if v else True)
            elif op == "or":
                w.append(any(v) if v else False)
            elif op == "not":
                w.append(not (v[0] if v else False))
            else:
                w.append(False)
        return w[so] if so < len(w) else False
    ok = all(evalrow(r) == bool((T >> r) & 1) for r in range(R))
    return gates, so, ok, evalrow

if __name__ == "__main__":
    T = int(sys.argv[1])
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    n = 7
    nv, F = build_cnf(n, s, T)
    print(f"vars={nv} clauses={len(F)} s={s}", flush=True)
    with Glucose3(bootstrap_with=F) as solver:
        sat = solver.solve()
        print("SAT" if sat else "UNSAT", flush=True)
        if sat:
            model = solver.get_model()
            gates, so, ok, _ = decode(n, s, T, model)
            print("gates", gates, "output", so, "correct", ok)
            if ok:
                print("EXPR", " ; ".join(f"w{n+j} = {op} {ins}" for j, (op, ins) in enumerate(gates)))
