# External tools

Tools needed only by the slow scripts of some materials (`material.toml`
lists them under `slow`). Quick reruns never need them.

## Quantum ESPRESSO

Used through `ncdataprep.qe` (DFPT phonons). The QE 6.7 of Ubuntu 24.04
(`apt-get install quantum-espresso`) crashes reading UPF v2 files
("buffer overflow detected"), so install QE from conda-forge with
micromamba instead (no root needed, about 1 GB):

```
mkdir -p ~/qe && cd ~/qe
curl -sfL https://conda.anaconda.org/conda-forge/linux-64/micromamba-2.9.0-0.tar.bz2 | tar xj bin/micromamba
MAMBA_ROOT_PREFIX=$PWD/root ./bin/micromamba create -y -p $PWD/env -c conda-forge "qe=7.6=mpi_openmpi*"
export NCDATAPREP_QEBIN=$PWD/env/bin
```

Runs use all cores (MPI) and happen in `build/qe/<name>/`. The QE version
is recorded in the `output/` files of each material.

Pseudopotentials: SG15 ONCV (PBE, norm-conserving, CC BY-SA 4.0), fetched
into `input/` with `fetch.sg15`. Check the cutoff for each element: SG15
potentials often include semicore states (Al: 11 electrons, 80 Ry needed
for converged stress).
