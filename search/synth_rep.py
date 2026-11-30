#!/usr/bin/env python3
"""SAT synthesis of a Monotone2 circuit representing a 6x6 matrix on one-hot inputs."""
import subprocess, sys, tempfile, os

def build_cnf(N, nl, nr, s, matrix):
    R = 1 << N
    A = R + N + s + 1
    ROWS = [(1 << u) | (1 << (nl + v)) for u in range(nl) for v in range(nr)]
    def ix(kd, j, a): return (kd * (s + 1) + j) * A + a
    def P(v): return v + 1
    def Q(v): return -(v + 1)
    def L(v, b): return P(v) if b else Q(v)
    def bit(r, k): return (r >> k) & 1 == 1
    def g(r):
        for u in range(nl):
            for v in range(nr):
                if r == ((1 << u) | (1 << (nl + v))):
                    return ((matrix >> (nr * u + v)) & 1) == 1
        return False
    F = []
    for j in range(s):
        F.append([P(ix(0, j, 0)), P(ix(0, j, 1)), P(ix(0, j, 2))])
    for sd in (1, 2):
        for j in range(s):
            F.append([P(ix(sd, j, k)) for k in range(N + j + 1)])
    for sd in (1, 2):
        for j in range(s):
            for r in ROWS:
                for k in range(N + j + 1):
                    if k < N:
                        F.append([Q(ix(sd, j, k)), L(ix(sd + 3, j, r), bit(r, k))])
                    elif k < N + j:
                        F.append([Q(ix(sd, j, k)), Q(ix(sd + 3, j, r)), P(ix(3, k - N, r))])
                        F.append([Q(ix(sd, j, k)), P(ix(sd + 3, j, r)), Q(ix(3, k - N, r))])
                    else:
                        F.append([Q(ix(sd, j, k)), Q(ix(sd + 3, j, r))])
    for j in range(s):
        for r in ROWS:
            o0, o1, o2 = ix(0, j, 0), ix(0, j, 1), ix(0, j, 2)
            w, u1, u2 = ix(3, j, r), ix(4, j, r), ix(5, j, r)
            F += [[Q(o0), Q(w), P(u1)], [Q(o0), Q(w), P(u2)], [Q(o0), P(w), Q(u1), Q(u2)],
                  [Q(o1), P(w), Q(u1)], [Q(o1), P(w), Q(u2)], [Q(o1), Q(w), P(u1), P(u2)],
                  [Q(o2), P(w)]]
    F.append([P(ix(6, 0, k)) for k in range(N + s + 1)])
    for r in ROWS:
        for k in range(N + s + 1):
            if k < N:
                if bit(r, k) != g(r):
                    F.append([Q(ix(6, 0, k))])
            elif k < N + s:
                F.append([Q(ix(6, 0, k)), L(ix(3, k - N, r), g(r))])
            elif g(r):
                F.append([Q(ix(6, 0, k))])
    return 7 * (s + 1) * A, F, ROWS, g

def decode(N, s, model, ROWS, g):
    R = 1 << N
    A = R + N + s + 1
    val = {x for x in model if x > 0}
    def T(kd, j, a): return ((kd * (s + 1) + j) * A + a + 1) in val
    gates = []
    for j in range(s):
        src1 = [k for k in range(N + j + 1) if T(1, j, k)]
        src2 = [k for k in range(N + j + 1) if T(2, j, k)]
        u1 = [T(4, j, r) for r in ROWS]
        u2 = [T(5, j, r) for r in ROWS]
        chosen = None
        for op in range(3):
            if not T(0, j, op):
                continue
            ok = True
            for idx, r in enumerate(ROWS):
                w = T(3, j, r)
                if op == 0:
                    calc = u1[idx] and u2[idx]
                elif op == 1:
                    calc = u1[idx] or u2[idx]
                else:
                    calc = True
                if calc != w:
                    ok = False
                    break
            if ok:
                chosen = (op, src1[0] if src1 else None, src2[0] if src2 else None)
                break
        if chosen is None:
            return gates, -1, False
        gates.append((chosen[0], [k for k in chosen[1:] if k is not None]))
    def evalrow(r, so):
        w = [bool((r >> i) & 1) for i in range(N)]
        for op, ins in gates:
            v = [w[i] if i < len(w) else False for i in ins]
            if op == 0:
                w.append(all(v) if v else True)
            elif op == 1:
                w.append(any(v) if v else False)
            else:
                w.append(True)
        return w[so] if so < len(w) else False
    for so in [k for k in range(N + s + 1) if T(6, 0, k)]:
        if all(evalrow(r, so) == g(r) for r in ROWS):
            return gates, so, True
    return gates, -1, False

def main(matrix, s=15):
    nl = nr = 6
    N = nl + nr
    nv, F, ROWS, g = build_cnf(N, nl, nr, s, matrix)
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
        for line in r.stdout.splitlines():
            if line.startswith("v"):
                model += [int(x) for x in line.split()[1:] if int(x) != 0]
        val = {x for x in model if x > 0}
        maxlit = max(abs(x) for c in F for x in c)
        print("maxlit", maxlit, "nv", nv, flush=True)
        for idx, c in enumerate(F):
            if not any((lit > 0 and lit in val) or (lit < 0 and -lit not in val) for lit in c):
                print("VIOLATED", idx, c[:12], flush=True)
                break
        else:
            print("all clauses satisfied", flush=True)
        gates, so, ok = decode(N, s, model, ROWS, g)
        print("gates", gates, "output", so, "correct", ok)
        if ok:
            print("EXPR", gates)

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 15)
