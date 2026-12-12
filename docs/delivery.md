# Delivery of results

What leaves this repository, and how.

## To ncrystal-datalib

Everything goes to the branch `tk_dataprep_incoming` of ncrystal-datalib,
which is kept rebased onto its `main` (force pushes are fine there, nobody
else works on it). The agent of that repository takes it from there, so
commit messages are written for it: what changed and why, briefly, with
details in this repository (name the material folder).

- **Validation**: `results/datalib/` of a material mirrors the layout of
  ncrystal-datalib (e.g. `validation/<name>.toml`,
  `3rdparty/literature/<id>.json`), following its formats and rules
  (`validation/README.md` and `docs/design.md` there). Files are copied
  over unchanged.
- **New kinds of data** (e.g. heat capacities, VDOS for comparison): data
  in `results/datalib/` and a short proposal for formats and plots in
  `docs/dataprep_proposals/<topic>.md` there, rather than changes to the code of the
  website. Changes to that code are discussed with the maintainer first.
- **Updated data files** of the standard library: as NCrystal patches in
  `wasm/patches/` there (see its `README.md`), one per material, named
  `09NNNN-<name>.patch`, with `NNNN` the `patchid` of the material
  (assigned in order of delivery, never reused). Each changes only the
  data files of that material, so the patches are independent.
- **Changes to NCrystal tools** needed here (e.g. features of
  `NCMATComposer`): the patches in `ncrystal/patches/` of this repository,
  named `08NN00-<topic>.patch`, copied over unchanged (so they come before
  the data files). Written and tested to NCrystal's own standards (read its
  `AGENTS.md`), each with a description for its adoption at the top.
- **NCrystal tests and CHANGELOG**: changed data files must be excluded
  in NCrystal's `tests/scripts/refnc4d4.py` (with a reason), and get a
  CHANGELOG entry (in `docs/changes_for_changelog_stdlib.txt`). Both go in
  one last patch, `099900-stdlib-tests.patch`, made again on every
  delivery, so that the per-material patches stay independent.

Every material delivers its `results/datalib/`, also when its data file
is `unchanged`. `proposals/` here holds the proposals for new kinds of
data, delivered as `docs/dataprep_proposals/` (with their data from the
materials in `docs/dataprep_proposals/data/`).

Changed data files change the reference logs of many NCrystal tests
(Al_sg225 alone is used by about 50). That is expected: the standard
library is adopted into NCrystal in one go, once all of it is done, and
the logs are updated then. The per-material patches keep the diffs
reviewable. So when verifying, tests failing only because of changed data
are fine (note them for that adoption), but anything else is not.

`material.toml` of a delivered material has `patchid`, `changelog` (one
entry for the CHANGELOG of NCrystal) and `nctest_reason` (for
`refnc4d4.py`, e.g. "uij added for release 5.0.0"). Then:

```
git -C <datalib> checkout tk_dataprep_incoming   # rebased onto its main
./devel/bin/ncdataprep deliver <datalib>
```

writes all patches and the files of `results/datalib/` into the checkout.
Before committing there, apply all patches in `wasm/patches/` to a clean
checkout of the NCrystal in `ncrystal/ncrystal.toml` and run its checks and
tests (`ncdevtool check` and `ncdevtool sb -t`, see the `AGENTS.md` of
NCrystal; on GCC 13 the build of `tk_volatile` needs
`CC=clang CXX=clang++`). Tests failing for other reasons than changed
data (see above) need more changes in the patches. Commit per material, with messages for the agent of
ncrystal-datalib.

Before the branch is declared ready for the agents of ncrystal-datalib
and NCrystal, the maintainer must have discussed every NCrystal patch on
it in detail (and to a lesser degree changes to ncrystal-datalib outside
`validation/` and `3rdparty/literature/`). Patches awaiting this are
listed in [STATUS.md](../STATUS.md).

## Keeping up with NCrystal

`ncdataprep setup --update` fetches the latest NCrystal. Do it when
convenient, never in the middle of a material. Then rerun all materials,
look at what changed (also in the NCrystal commits since the last update:
data files, tools, format), and regenerate the patches if they no longer
apply.
