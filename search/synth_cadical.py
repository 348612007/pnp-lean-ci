#!/usr/bin/env python3
"""CaDiCaL version of the 7-input circuit synthesis: write the CNF, run cadical, decode."""
import subprocess, sys, tempfile, os
from synth7 import build_cnf, decode

def main(T, s):
    nv, F = build_cnf(7, s, T)
    with tempfile.TemporaryDirectory() as d:
        cnf = os.path.join(d, "f.cnf")
        out = os.path.join(d, "model.txt")
        with open(cnf, "w") as f:
            f.write(f"p cnf {nv} {len(F)}\n")
            for c in F:
                f.write(" ".join(map(str, c)) + " 0\n")
        print(f"vars={nv} clauses={len(F)} s={s}", flush=True)
        r = subprocess.run(["cadical", "-q", "--sat", "--witness", "--no-binary", cnf, out],
                           capture_output=True, text=True)
        print("cadical exit", r.returncode, r.stdout.strip(), r.stderr.strip()[:300], flush=True)
        if r.returncode != 10:
            print("NOT SAT")
            return
        model = []
        with open(out) as f:
            for line in f:
                if line.startswith("v"):
                    model += [int(x) for x in line.split()[1:] if int(x) != 0]
        gates, so, ok, _ = decode(7, s, T, model)
        print("gates", gates, "output", so, "correct", ok)
        if ok:
            print("EXPR", " ; ".join(f"w{7+j} = {op} {ins}" for j, (op, ins) in enumerate(gates)))

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
