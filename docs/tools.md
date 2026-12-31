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

Materials are made at different times, so possibly with different
versions. A script using the tools records them with
`record_versions(..., tools=True)`: the exact packages (URLs and md5 sums)
go to `output/tools_<script>.lock`, next to `output/versions_<script>.json`
(Python packages, NCrystal). To rerun a material with the tools it was
made with:

```
ncdataprep tools --lock materials/<name>/output/tools_<script>.lock
export NCDATAPREP_TOOLS=build/tools/lock-<hash>    # as printed
```

Without `NCDATAPREP_TOOLS`, `build/tools/env` is used.

## Quantum ESPRESSO

Used through `ncdataprep.qe` (DFPT phonons). The QE 6.7 of Ubuntu 24.04
crashes reading UPF v2 files ("buffer overflow detected").

Runs use all cores (MPI) and happen in `build/qe/<name>/`. An interrupted
run resumes when the script is run again, as long as its directory
(`tmp/` included) is kept: to start afresh, remove the whole directory.
The scratch of ph.x is removed after a finished run.

Only one such run at a time: two on the same cores take longer than one
after the other. Scripts with QE runs (and other runs on all cores, such
as molecular dynamics) are started through one shared lock, e.g. with
`flock <lockfile> ./devel/bin/ncdataprep run <name> --script dft.py`,
which waits for the run before it.

Pseudopotentials: SG15 ONCV (PBE, norm-conserving, CC BY-SA 4.0), fetched
into `input/` with `fetch.sg15`. Check the cutoff for each element: SG15
potentials often include semicore states (Al: 11 electrons, Zn: 20, both
need 80 Ry for converged stress).

## Heat capacity at low temperatures

Helpers in `ncdataprep.compare` for comparisons of VDOS curves with
measured heat capacities, per mol of atoms unless stated:

- `mono21(filename, mass)`: T, Cp and H - H0 of a table of NBS Monograph
  21 (Corruccini and Gniewek 1960, Table 4, transcribed per gram), and
  `mono21_check(T, cp, h)` prints Cp integrated against H - H0 (a check of
  the transcription).
- `thermoml(name, n)`: T, value and expanded uncertainty of data set `n`
  of `input/<name>_thermoml.json` (from `fetch.thermoml`).
- `entropy_of_cp(T, c)`: entropy of measured rows c (e.g. Cp - gamma T),
  as a function of T: monotone cubic interpolation in ln T, integrated in
  ln T, with a T^3 law below the first row.
- `theta0(E, g)`: Debye temperature at 0K of a VDOS (as NCrystal extends
  it, E^2 below its grid), from Cv/T^3 at 1K. `theta0_e2(f)`: the same
  for the data file `f` with one element, from the E^2 law at the first
  point of its curve.
- `debye_t3(th, natoms)` and `debye_from_t3(c, natoms)`: Cv/T^3 of the T^3
  law of a Debye temperature at 0K, and back. `debye_from_cv(T, C)`: Debye
  temperatures of heat capacities C at T.
- `cp_minus_cv(f, T, beta, bulk)`: Cp - Cv = T V beta^2 K, with V per mol
  of atoms of the cell of data file `f` (`molar_volume(f)`).
- `in_ranges(T, ranges, closed)`: masks of rows in temperature ranges, for
  tables of the mean Cv/Cp - 1 per range.
