# AGENTS.md

This file provides guidance to AI agents when working in this repository.

## Purpose

`ncrystal-dataprep` is where the NCrystal data files (`.ncmat`) of the
standard data library (and later others) are made: for each material, the
input data, the scripts, the slow calculations behind it (e.g. phonons),
the curation notes, and the resulting files. It feeds two other
repositories:

- [NCrystal](https://github.com/mctools/ncrystal), whose `data/` holds the
  files of the standard data library. Development happens on a branch of
  `tkittel/ncrystal` (see below).
- [ncrystal-datalib](https://github.com/tkittel/ncrystal-datalib), the
  website showing the library with validation plots. It also carries
  patches for NCrystal not yet adopted there.

## Status

Early days: the infrastructure is being set up while the first materials
of the standard data library are curated one by one. Read
[docs/process.md](docs/process.md) before working on a material.
`ncdataprep status` lists the state of each material, with the
publications we need the maintainer to get for us and the questions for
the maintainer (from `open.json` of each material).
[STATUS.md](STATUS.md) holds what concerns several materials or the
repository. [FILE_NAMES.md](FILE_NAMES.md) lists misspelt
data file names (renamed later, all at once), and
[UPSTREAM_ERRORS.md](UPSTREAM_ERRORS.md) the mistakes found in COD and
other sources (reported later, all at once).

## Layout and workflow

- `materials/<name>/`: one folder per material, named after its main data
  file (e.g. `materials/Al_sg225/` for `Al_sg225.ncmat`). See below.
- `docs/`: how materials are made: [process.md](docs/process.md) (the
  steps of curating a material), [ncmat_style.md](docs/ncmat_style.md)
  (how the data files look), [sources.md](docs/sources.md) (where to find
  data, and how to use it), [tools.md](docs/tools.md) (external tools
  such as Quantum ESPRESSO), [delivery.md](docs/delivery.md) (getting the
  results into NCrystal and ncrystal-datalib).
- `devel/`: the developer tool `ncdataprep` and the Python module
  `ncdataprep` used by it and by the scripts of the materials.
- `ncrystal/`: which NCrystal is used (`ncrystal.toml`), and patches to it
  which are needed here but not yet in NCrystal (`patches/`).

```
./devel/bin/ncdataprep setup           # create .venv/ with the Python packages and NCrystal (with ncrystal/patches/)
./devel/bin/ncdataprep setup --update  # same, with the latest NCrystal sources
./devel/bin/ncdataprep setup --versions materials/MAT/output/versions_X.json  # build/venv-<hash>/ with those versions
./devel/bin/ncdataprep tools           # install external tools (e.g. Quantum ESPRESSO) from conda-forge into build/tools/
./devel/bin/ncdataprep run [MAT..]     # quick rerun: write results/ of materials (all if none given)
./devel/bin/ncdataprep run --full MAT  # full rerun: also the slow scripts (downloads, phonons, ...)
./devel/bin/ncdataprep check           # check the repository (licence banners, layout, provenance, sizes, ruff)
./devel/bin/ncdataprep sizes [MAT..]   # git history size of materials
./devel/bin/ncdataprep status [--papers FILE]  # state of all materials (FILE: papers wanted, one search per line)
./devel/bin/ncdataprep nctest          # NCrystal tests with the data files (signed off first): patches with reference log updates
./devel/bin/ncdataprep report          # build/report/report.pdf: all materials, for review (needs Chrome or Chromium)
./devel/bin/ncdataprep exfor LIF 3-LI-CMP   # search all of EXFOR (regexes, all must match; --update, --process, --emax)
./devel/bin/ncdataprep deliver DIR     # rebuild the delivery branch in a checkout of ncrystal-datalib (discussed NCrystal patches, signed-off materials)
```

- `setup` builds NCrystal from sources in `build/` (git-ignored, like
  `.venv/`). It takes a few minutes the first time, and is only redone when
  the sources or patches change.
- Run `check` and a quick rerun of the materials touched before
  committing. A quick rerun of an unchanged material must give identical
  files (check with `git status`).
- After `setup --update` (a newer NCrystal), rerun all materials and look
  at what changed in `results/`.

## Material folders

```
materials/<name>/
  material.toml   # the scripts and the files of the standard library
  README.md       # curation notes: findings, decisions, sources, plots
  open.json       # papers wanted and questions for the maintainer (below)
  triage.json     # triage for release 5.0.0 (below, docs/process.md)
  scripts/        # all scripts (and fixups) used for this material
  input/          # files from others, unchanged, with input/provenance.json
  output/         # results of slow scripts (small enough to commit)
  results/        # the final data files, files for ncrystal-datalib (in
                  # datalib/), summary.md for the website, and plots for
                  # the README (in plots/)
```

`material.toml`:

```toml
stdlib = [ "Al_sg225.ncmat" ]          # data files of the standard library in results/
slow = [ "fetch.py", "phonons.py" ]   # write input/ and output/ (run in this order)
quick = [ "produce.py" ]              # write results/ (and a proposed output/MAT.ncmat) from input/ and output/ only
patchid = 1                           # for delivery (see docs/delivery.md), with:
changelog = "..."
nctest_reason = "..."                 # if the physics changes (for refnc4d4.py)
parked = "..."                        # why work waits (no results needed then)
old_versions = "..."                  # why output/ was made with older versions on purpose
unchanged = "..."                     # why the data file is kept as it is (no patchid then)
ready_for_review = "2026-12-20"       # papers in, checked against docs/process.md, questions in open.json
signed_off = "2026-12-24"             # set only when the maintainer signs off (only then delivered)
report_temps = [ 740, 1000 ]          # temperatures (K) of the comparisons in the report (default [ 293.15, 20 ])
```

`open.json` and `triage.json` are also allowed in a folder whose worker
has not started, next to `input/`. `open.json`:

```json
{ "papers_wanted": [ { "search": "title and authors, for the search box of the maintainer",
                       "publication": "full citation with doi",
                       "need": "what we need from it",
                       "open_access": true } ],
  "questions": [ "a question for the maintainer" ] }
```

`search` and `publication` are null for a request not yet tied to a real
publication (e.g. "any measurement of X"). `open_access` is optional: true
when we can fetch the paper ourselves (left out of the list for the
maintainer). The README keeps the reasoning, the questions themselves are
only in `open.json`.

`triage.json`:

```json
{ "date": "2026-12-17",
  "verdict": "5.0.0",
  "reasons": [ "why curate it for 5.0.0 (or why it can wait: verdict later)" ],
  "problems": [ { "what": "a suspected problem of the file", "evidence": "what shows it" } ],
  "anisotropy": { "summary": "how anisotropic the sites are, by which sources",
                  "uij": [ { "source": "COD 1000032 (X-ray, 295 K)", "site": "O1", "anisotropy": 0.83 } ] },
  "dynamics": "where the VDOS comes from, msd at 293 K against phonondb",
  "validation": [ { "data": "total cross section", "source": "EXFOR 12345.002", "access": "open" } ],
  "oclimax": { "same_force_constants": "does the file agree with the current phonondb entry above its grid start, with numbers",
               "checks": [ { "data": "Cp at 100 K", "source": "NIST-JANAF O-041", "file": "+7.7%", "phonondb": "+2.1%", "uncertainty": "0.2%" } ],
               "decision": "phonondb",
               "summary": "why" } }
```

`anisotropy` is null for non-crystalline materials, its values are
`matutils.anisotropy` of the `uij` (`source` may be phonondb too).
`access` of validation data is `open` (usable now) or `paper` (needs a
paper, then in `papers_wanted`). `oclimax` only for files whose VDOS
came from OCLIMAX, `decision` is `phonondb`, `file` or `open` (rule in
[docs/process.md](docs/process.md)).

- Scripts run with the `.venv/` Python, in the folder of the material,
  with the `ncdataprep` module importable (see `ncdataprep.matutils`).
- Quick scripts must be fast, need no network and give the same results
  on every run. Slow scripts record the versions of what they used with
  `matutils.record_versions`.
- Data files are written with NCrystal's `NCMATComposer`, through
  `matutils.write_ncmat`. Plots with `ncdataprep.plots` (SVG, small and
  reproducible).
- Shared code for the scripts is in `devel/pypath/ncdataprep/`: `matutils`
  (folders, versions, writing data files), `fetch` (inputs with
  provenance), `phonons` (phonopy analysis: VDOS per element and per axis,
  uij), `plots`, `compare` (validation data, labels of candidate curves),
  `digitise`, `review` (the usual steps of produce and plot scripts:
  standard comparisons and plots with printed summaries). Grow it when the
  same need comes up for a second material.
- `input/` holds files from others exactly as obtained, each listed in
  `input/provenance.json` with `origin`, `url` and `terms` (one of
  `checks.TERMS`), and optionally `doi`, `licence_stated_at`, `retrieved`,
  `note`. Fixes to them are made by scripts, never by hand.
- Size: aim well below 10 MB of git history per material (`sizes`), so
  that the repository can hold hundreds of materials. No large raw outputs
  (e.g. of DFT): keep what is needed to make the data files and plots.

## Relation to NCrystal and ncrystal-datalib

- Read the `AGENTS.md` of both repositories before working with them.
- The NCrystal development branch (set in `ncrystal/ncrystal.toml`) is
  only read: never commit to, rebase or push
  it. Others force-push it, so a local copy can be stale or rewritten at
  any time: fetch it with a forced refspec (`git fetch origin
  +<branch>:refs/remotes/origin/<branch>`) before relying on it.
  Before moving to a new version (`ncdataprep setup --update`), read what
  changed (commits, `data/`, tests, tools and formats used here) and how
  it affects the materials, the patches and the plans. Report this to the
  maintainer and get agreement before moving.
- Never touch existing branches in the NCrystal repository. Changes needed
  in NCrystal (e.g. new features in its tools) are made as patches, to be
  discussed with the maintainer in detail and handed over for adoption:
  in `ncrystal/patches/` here when needed to make data files, and in the
  ncrystal-datalib repository (see [delivery.md](docs/delivery.md)).
- Results go to ncrystal-datalib on the delivery branch (set in
  `devel/pypath/ncdataprep/deliver.py`, rebuilt from its `main` by `ncdataprep deliver`), never on other
  branches there.

## Conventions

- Follow DRY, KISS and YAGNI. Keep all prose simple and short: docs,
  comments, commit messages, and the comments in data files.
- Prefer British English spellings. Use the standard technical term
  where there is one.
- Every source file carries the licence banner, identical to the one used
  in the NCrystal repository (not data or configuration files).
- Python: Python 3.11, linted by ruff (`ruff.toml`).
- External tools come from conda-forge (pinned in `devel/reqs/tools.yml`),
  not from system packages (see [tools.md](docs/tools.md)).
- Versions: new work uses current versions, and each material records
  the ones it was made with (`output/versions_<script>.json`, and
  `output/tools_<script>.lock` for external tools), so it can be rerun with
  them (`setup --versions`, `tools --lock`, selected with
  `$NCDATAPREP_VENV` and `$NCDATAPREP_TOOLS`). NCrystal is recorded by
  version number and patches only: it is always the one named in
  `ncrystal/ncrystal.toml`. `run` refuses a `.venv/` or
  `build/tools/env` older than 30 days, and `check` refuses pins in
  `tools.yml` not reviewed for 90 days, and outputs made with older
  versions unless `material.toml` has an `old_versions` reason.
- Never copy code into the repository from outside sources (books, other
  libraries, websites), nor base code on them.
- Data from others is only kept under the terms in `checks.TERMS`, with
  its provenance. Never values read off figures in publications, unless
  there is no other way (then digitise them with `fetch.digitised`, say so
  in the README of the material, and tell the maintainer).
- Papers (PDFs) are never committed: they are only used to check things.
  Cite the publication itself (authors, journal, year, DOI), never where a
  copy, notes or extracted tables are kept, nor anything else that is not
  public. When a decision depends on a paper not held, download a legal
  free copy if there is one (outside this repository), else ask the
  maintainer for it (in `papers_wanted` of the material's `open.json`, see
  docs/process.md: none by default).
- Never put commit hashes or branch names in commit messages or committed
  files, as history may be rewritten. The only places a branch name is
  written are the files that set it: `ncrystal/ncrystal.toml` (the
  NCrystal development branch) and `deliver.py` (the delivery branch).
  Commit messages never name a branch. Everything must be rerunnable mechanically with the
  NCrystal that `ncrystal/ncrystal.toml` names (see "Before an NCrystal
  release" in [process.md](docs/process.md)).
- The marker word for work-in-progress notes (as in NCrystal) is not used
  here.
- All prose (messages to the maintainer, commit messages, READMEs, docs,
  STATUS.md, data-file headers): short and terse, British English, no
  em-dashes, no semicolons in sentences, no "iff". Messages to the
  maintainer are about a page at most and contain everything needed,
  never "see file X": the maintainer may not be able to open files on the
  agent's machine.
- Name things so that any reader understands them at any time: file
  names, version numbers and sources, never "current", "today's", "old",
  "new", "now", "latest", "this file", "here" or "above". This holds for
  messages to the maintainer too (details in "Naming things" of
  [process.md](docs/process.md)).
- When reporting results to the maintainer, show the relevant plots (e.g.
  VDOS curves, validation) in the conversation, not just numbers: one
  material per message, all its facts in that message, and candidate
  curves labelled as in step 9 of [process.md](docs/process.md).
- AI agents never contact other agent sessions directly. A message for
  another agent is given to the maintainer, who passes it on. It never
  claims the maintainer's go-ahead or speaks for the maintainer.
- AI agents: never commit anything without an explicit go-ahead. The
  maintainer may give a standing go-ahead for a campaign (see
  [process.md](docs/process.md)).
- When the maintainer asks a question or is discussing, answer it (with
  suggestions where useful) and wait. A question is never a go-ahead.
  Agreement to a point, a wording or a condition is not a go-ahead either:
  work starts only when the maintainer says to go ahead. New work,
  including subagents and long scripts, starts only on an explicit
  go-ahead for that work.

## AI agents: attribution

- An AI agent is never the author or committer of a commit: both are the
  human who requested the work. The agent is credited only by a final
  `Assisted-by: <agent name and version> <email>` (preferably lower cased)
  trailer, never by `Co-Authored-By` or similar lines. PR and issue texts
  and comments written by an agent must end with the same `Assisted-by`
  line.
- Never refer to agent sessions anywhere (commits, PR/issue texts and
  comments, code and code comments, docs): no session links or IDs, no
  "Generated with ..." lines, and no references to discussions, studies or
  results that only exist in a session. Refer instead to the code itself,
  or to published material (e.g. a study committed to a repository).
