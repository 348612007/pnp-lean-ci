#!/usr/bin/env python3
"""SAT synthesis of a Monotone2 circuit representing a 6x6 matrix on one-hot inputs.

The CNF is the gate-level encoding of PEqualNP.Library.LRAT.Link.enc (genmono.py), restricted
to the 36 one-hot row/column rows.  cadical finds a model; the model is decoded into gates and
checked against the matrix.  Runs on the GitHub runner.
"""
import subprocess, sys, tempfile, os

def build_cnf(n, m, s, matrix):
    R = 1 << n
    A = R + n + s + 1
    ROWS = [(1 << u) | (1 << (n + v)) for u in range(n) for v in range(m)]
    def ix(kd, j, a): return (kd * (s + 1) + j) * A + a
    def P(v): return v + 1
    def Q(v): return -(v + 1)
    def L(v, b): return P(v) if b else Q(v)
    def bit(r, k): return (r >> k) & 1 == 1
    def g(r):
        for u in range(n):
            for v in range(m):
                if r == ((1 << u) | (1 << (n + v))):
                    return ((matrix >> (m * u + v)) & 1) == 1
        return False
    F = []
    for j in range(s):
        F.append([P(ix(0, j, 0)), P(ix(0, j, 1)), P(ix(0, j, 2))])
    for sd in (1, 2):
        for j in range(s):
            F.append([P(ix(sd, j, k)) for k in range(n + j + 1)])
    for sd in (1, 2):
        for j in range(s):
            for r in ROWS:
                for k in range(n + j + 1):
                    if k < n:
                        F.append([Q(ix(sd, j, k)), L(ix(sd + 3, j, r), bit(r, k))])
                    else:
                        F.append([Q(ix(sd, j, k)), Q(ix(sd + 3, j, r)), P(ix(3, k - n, r))])
                        F.append([Q(ix(sd, j, k)), P(ix(sd + 3, j, r)), Q(ix(3, k - n, r))])
    for j in range(s):
        for r in ROWS:
            o0, o1, o2 = ix(0, j, 0), ix(0, j, 1), ix(0, j, 2)
            w, u1, u2 = ix(3, j, r), ix(4, j, r), ix(5, j, r)
            F += [[Q(o0), Q(w), P(u1)], [Q(o0), Q(w), P(u2)], [Q(o0), P(w), Q(u1), Q(u2)],
                  [Q(o1), P(w), Q(u1)], [Q(o1), P(w), Q(u2)], [Q(o1), Q(w), P(u1), P(u2)],
                  [Q(o2), P(w)]]
    F.append([P(ix(6, 0, k)) for k in range(n + s + 1)])
    for r in ROWS:
        for k in range(n + s + 1):
            if k < n:
                if bit(r, k) != g(r):
                    F.append([Q(ix(6, 0, k))])
            else:
                F.append([Q(ix(6, 0, k)), L(ix(3, k - n, r), g(r))])
    return 7 * (s + 1) * A, F, ROWS, g

def decode(n, s, model, ROWS, g):
    R = 1 << n
    A = R + n + s + 1
    val = {x for x in model if x > 0}
    def T(kd, j, a): return ((kd * (s + 1) + j) * A + a + 1) in val
    gates = []
    for j in range(s):
        op = next((t for t in range(3) if T(0, j, t)), None)
        s1 = next((k for k in range(n + j + 1) if T(1, j, k)), None)
        s2 = next((k for k in range(n + j + 1) if T(2, j, k)), None)
        gates.append((op, [k for k in (s1, s2) if k is not None]))
    so = next(k for k in range(n + s + 1) if T(6, 0, k))
    def evalrow(r):
        w = [bool((r >> i) & 1) for i in range(n)]
        for op, ins in gates:
            v = [w[i] if i < len(w) else False for i in ins]
            if op == 0:
                w.append(all(v) if v else True)
            elif op == 1:
                w.append(any(v) if v else False)
            else:
                w.append(True)
        return w[so] if so < len(w) else False
    ok = all(evalrow(r) == g(r) for r in ROWS)
    return gates, so, ok

def main(matrix, s=15):
    n, m = 6, 6
    nv, F, ROWS, g = build_cnf(n, m, s, matrix)
    with tempfile.TemporaryDirectory() as d:
        cnf = os.path.join(d, "f.cnf"); out = os.path.join(d, "model.txt")
        with open(cnf, "w") as f:
            f.write(f"p cnf {nv} {len(F)}\n")
            for c in F: f.write(" ".join(map(str, c)) + " 0\n")
        print(f"vars={nv} clauses={len(F)} s={s}", flush=True)
        r = subprocess.run(["cadical", "-q", "--sat", "--witness", "--no-binary", cnf, out],
                           capture_output=True, text=True)
        print("exit", r.returncode, r.stdout.strip()[:200], flush=True)
        if r.returncode != 10:
            print("NOT SAT"); return
        model = []
        with open(out) as f:
            for line in f:
                if line.startswith("v"):
                    model += [int(x) for x in line.split()[1:] if int(x) != 0]
        gates, so, ok = decode(n, s, model, ROWS, g)
        print("gates", gates, "output", so, "correct", ok)
        if ok:
            print("EXPR", gates)

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 15)
