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
- **NCrystal tests**: changed data files can change the expected output
  of NCrystal tests. Such updates go in one last patch,
  `099900-stdlib-tests.patch`, made again on every delivery, so that the
  per-material patches stay independent. With all patches applied, the
  NCrystal tests must pass.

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
