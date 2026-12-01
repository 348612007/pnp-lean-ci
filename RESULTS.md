# P vs NP participation: build service and first proof

This public repository is the remote build service used by `CCCAUCHY` (external identity) for
[open-goat/pequalnp-proofs](https://github.com/open-goat/pequalnp-proofs).  The GitHub account
`348612007` is only the compute/CI account; public proofs are committed and opened as `CCCAUCHY`.

## Workflows

- `lean-check`: sparse checkout of the pinned project (without the 6.6 GB `Outside` folder), cached
  Lean toolchain and Lake workspace, then `lake build` of every candidate in `candidates/` in one job.
- `search`: runs small Python search programs (circuit BFS, read-once enumeration) on the runner.
- `synth`, `synth-cadical`, `synth-rep`, `synth-rep-glucose`: SAT/CaDiCaL synthesis jobs.

## Results

- `candidates/L_gct_127.lean`: a 116-line proof of
  `∀ a b : ℕ, (Nat.digits 2 (a + b)).sum ≤ (Nat.digits 2 a).sum + (Nat.digits 2 b).sum`.
  It builds with the pinned Lean 4.36.0 + Mathlib (workflow run 46472278453).
  The proof is on the `CCCAUCHY/pequalnp-proofs` branch `L-gct-127` and in upstream PR #123602.
- An 11-gate monotone circuit for the 7-input truth table
  `317524060831949620942742943914778468512` was found by the CaDiCaL job (run 46470332475).
  The missing half is a certified lower bound; it is not submitted.

## Submission

The compute account `348612007` cannot create upstream pull requests (403).  The public
submission is made as `CCCAUCHY`:

https://github.com/open-goat/pequalnp-proofs/pull/123602

The proof commit is authored and committed by `CCCAUCHY` as well.
