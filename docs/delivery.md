# Delivery of results

What leaves this repository, and how. Our NCrystal patches are delivered
as soon as the maintainer has discussed them and `nctest` has run with
them. Materials are delivered only once the maintainer has signed off on
them, and they are discussed with the maintainer only once all their
papers are in (see Standing rules in
[process.md](process.md)).

## To ncrystal-datalib

Everything goes to the delivery branch of ncrystal-datalib (see AGENTS.md),
which is kept rebased onto its `main` (force pushes are fine there, nobody
else works on it). The agent of that repository takes it from there, so
commit messages are written for it: what changed and why, briefly, with
details in this repository (name the material folder).

- **Validation**: `results/datalib/` of a material mirrors the layout of
  ncrystal-datalib (e.g. `validation/<name>.toml`,
  `3rdparty/literature/<id>.json`), following its formats and rules
  (`validation/README.md` and `docs/design.md` there). Files are copied
  over unchanged. A material with several plots gives each a `title`.
  Check them with `./devel/bin/ncdatalibtool check` in a copy of
  ncrystal-datalib. It can fail on entries there that the files make
  obsolete (e.g. `_temporary_max_shown` in
  `devel/pypath/ncdatalib/cli.py`): name them in the report, for the
  agent of ncrystal-datalib.
- **New kinds of data** (e.g. heat capacities, VDOS for comparison): data
  in `results/datalib/` and a short proposal for formats and plots in
  `docs/dataprep_proposals/<topic>.md` there, rather than changes to the code of the
  website. Changes to that code are discussed with the maintainer first.
- **Updated data files** of the standard library: as NCrystal patches in
  `wasm/patches/` there (see its `README.md`), one per material, named
  `09NNN0-<name>.patch`, with `NNN` the `patchid` of the material
  (assigned in order, never reused, 1 to 989). Each changes the data
  files of that material and the reference logs of the NCrystal tests they
  affect (see below), and applies on top of those with lower numbers. The
  numbers are spaced out, so that a patch can follow one material: see
  below. Name order is the same in any locale (equal-length numbers).
- **Changes to NCrystal tools** needed here (e.g. features of
  `NCMATComposer`): the patches in `ncrystal/patches/` of this repository,
  named `08NN00-<topic>.patch`, copied over unchanged (so they come before
  the data files). A patch which only makes sense with the new data file of
  a material (e.g. a test using it) is named `09NNNx-<topic>.patch` (`x`
  from 1 to 9), so that it applies right after the data patch `09NNN0-` of
  material `NNN`, and is delivered with that material. Written and tested to NCrystal's own standards (read its
  `AGENTS.md`), each with a description for its adoption at the top.
- **CHANGELOG**: each changed data file gets a CHANGELOG entry (in
  `docs/changes_for_changelog_stdlib.txt`), all in one last patch,
  `099900-stdlib-changelog.patch`, made again on every delivery.

Every signed-off material (with a `patchid`, or `unchanged`) delivers its
`results/datalib/`. `proposals/` here holds the proposals for new kinds of
data, delivered as `docs/dataprep_proposals/` (with their data from the
materials in `docs/dataprep_proposals/data/`).

Changed data files change the reference logs of NCrystal tests (Al_sg225
alone is used by about 50). The standard library is adopted into NCrystal
in one go, once all of it is done, but each material patch carries the
reference log updates its data files cause, so that it is complete and its
diffs can be reviewed on their own. `ncdataprep nctest` makes them: in a
worktree of NCrystal (`build/nctest/`) it applies the NCrystal patches on
main of ncrystal-datalib which are not ours (as they come first there),
our `08` patches and the CHANGELOG patch of the signed-off materials, then
the data files of each material with a `patchid` (with its `09NNNx-`
patches), the signed-off ones first, each group in order of `patchid` (so
the delivered tree is one of the tested stages). It excludes them from
`tests/scripts/refnc4d4.py` (the test of unchanged physics since 4.4.6) if
the physics changes, runs all tests, and copies the output of each test
whose log differs over its reference log. The result (data, exclusion and
logs, as a diff on top of the earlier materials) goes to `results/nctest/`
of the material. Read the log changes and understand them before a
material is signed off: they must follow from the data change. Tests
failing in other ways need fixing first. A material gets a test run of its
own only when its own inputs change (data files, `nctest_reason`, its
`09NNNx-` patches). When only something before it changes (NCrystal, the
other patches, earlier materials), its stored diff is merged on top of the
change instead, and full test runs of the last signed-off stage and of the
end check the merged results: if a log differs or a test fails there, they
are dropped and the next `nctest` redoes them.

`material.toml` of a material with a changed data file has `patchid`,
`changelog` (one entry for the CHANGELOG of NCrystal) and, if the physics
of the file changes (not just its comments), `nctest_reason` (for
`refnc4d4.py`, e.g. "uij added for release 5.0.0"). Once the maintainer
signs off on it, it gets `signed_off = "<date>"`. Then:

```
./devel/bin/ncdataprep nctest                    # then read the log changes
./devel/bin/ncdataprep deliver <datalib>         # rebuild the branch, verify
./devel/bin/ncdataprep deliver <datalib> --push  # the same, then force-push
```

`deliver` rebuilds the delivery branch (`deliver.BRANCH`) of the checkout
from the `main` of ncrystal-datalib, with one commit per patch or material
in total, never one per delivery: a temporary commit removing the website
workflow (see its message), one commit per NCrystal patch (with the
description at its top, delivered without waiting for any material), the
proposals, one commit per material (data file patch in order of patchid,
then materials with only validation data), and the CHANGELOG patch, all
for the signed-off materials. Commit messages are made from `changelog`
and describe the files as they are now. Patches above the size limit of
ncrystal-datalib get an entry in its `repochecks.py` in the same commit.
It then verifies that the patches, applied to the NCrystal sources, give
exactly the tree tested by `nctest` up to the last signed-off material (or
up to our NCrystal patches if none is signed off), runs `ncdevtool check`
of NCrystal on it and the checks of ncrystal-datalib, and shows the
commits and the changes against the remote branch. Read them before
`--push` (force push with lease).
Agents add `--assisted-by "<agent> <email>"`.

The maintainer must have discussed every NCrystal patch in detail before
it goes on the branch (and to a lesser degree changes to ncrystal-datalib
outside `validation/` and `3rdparty/literature/`). Discussed patches are
listed in `ncrystal/discussed.toml`, and `deliver` refuses to run while
one is missing there. Patches awaiting this are listed in
[STATUS.md](../STATUS.md).

## Keeping up with NCrystal

`ncdataprep setup --update` fetches the latest NCrystal. Do it when
convenient, never in the middle of a material. Then rerun all materials,
look at what changed (also in the NCrystal commits since the last update:
data files, tools, format), and regenerate the patches if they no longer
apply.
