# pnp-lean-ci

Public build service for candidate proofs of [open-goat/pequalnp-proofs](https://github.com/open-goat/pequalnp-proofs).

Each branch named `check/<unit>` holds one or more Lean files under `candidates/`. A push builds them
against the pinned Lean toolchain and Mathlib from the upstream repository, with the 6.6 GB
`PEqualNP/Outside` folder left out of the sparse checkout. The `.lake` workspace is cached across
runs so a second build reuses Mathlib's prebuilt oleans.

This repository is only a compiler: the authoritative verdict is the upstream project's checker on
the pull request.
