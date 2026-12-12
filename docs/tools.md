# External tools

Tools needed only by the slow scripts of some materials (`material.toml`
lists them under `slow`). Quick reruns never need them.

Take external tools from conda-forge rather than system packages: it has
more recent versions, and the same ones everywhere. They are listed with
pinned versions in `devel/reqs/tools.yml`, and installed into
`build/tools/` (no root needed) with:

```
ncdataprep tools
```

The versions used are recorded in the `output/` files of each material.

## Quantum ESPRESSO

Used through `ncdataprep.qe` (DFPT phonons), from `build/tools/` or from
`$NCDATAPREP_QEBIN` if set. The QE 6.7 of Ubuntu 24.04 crashes reading UPF
v2 files ("buffer overflow detected").

Runs use all cores (MPI) and happen in `build/qe/<name>/`. An interrupted
run resumes when the script is run again.

Pseudopotentials: SG15 ONCV (PBE, norm-conserving, CC BY-SA 4.0), fetched
into `input/` with `fetch.sg15`. Check the cutoff for each element: SG15
potentials often include semicore states (Al: 11 electrons, Zn: 20, both
need 80 Ry for converged stress).
