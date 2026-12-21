# Curating a material

How a material is made or reviewed here. Each step leaves its traces in
the folder of the material: scripts, inputs with provenance, outputs, and
notes in its `README.md`. Nobody should have to redo the work to see what
was done and why.

## Roles

- **Maintainer** (a human): decides, and checks in now and then. Anything
  needing a decision is collected for the next check-in (in `questions` of
  the material's `open.json`, or in [STATUS.md](../STATUS.md) when it
  concerns several materials or the repository). While the maintainer is away, work goes on
  with other agreed materials. During a discussion, the manager answers
  and waits.
- **Manager** (an AI agent): keeps the overview, writes the specification
  for each material, reviews the work, keeps tooling and docs up to date,
  and commits. For the campaign over the standard data library, the
  maintainer gave a standing go-ahead for commits and pushes to this
  repository. Pushes to the delivery branch of ncrystal-datalib carry only
  materials the maintainer has signed off on (see Standing rules below).
  Patches to NCrystal, and to a lesser degree changes to the code of
  ncrystal-datalib, are discussed with the maintainer before they go on
  that branch.
- **Worker** (an AI agent, one at a time): does one material, following
  this file and the specification, and hands back a report (see below).
  Never commits, and never changes tooling or docs outside the folder of
  the material (proposes such changes in the report instead).
- **Searches across materials** (e.g. the Materials Project entries of
  many files) go to a dedicated subagent of the manager. Their results are
  input for the workers, as `.md` notes in `materials/<name>/input/` of
  each material concerned, with entries in its `input/provenance.json`
  like any other input. A folder with only `input/` is ignored by the
  tools until its worker starts. These results never replace the review
  of a material by its worker: no shortcuts over several files, such as
  adding one header line to many files.
- **Pace:** the first materials are gone through with the maintainer one
  at a time, to tune this process. Workers on further materials start
  only after that, with the go-ahead of the maintainer.

## Triage for release 5.0.0

Release 5.0.0 curates only some materials (roughly 25): those with
suspected problems, and those with strongly anisotropic sites. To choose
them, each data file of the standard library (void excepted) is triaged
by its own subagent of the manager, which writes
`materials/<name>/triage.json` (format in [AGENTS.md](../AGENTS.md)).
A triage subagent:

- reads this file, [sources.md](sources.md) and the README and
  `open.json` of the material if there are any;
- reviews the file as in step 2, without fixing anything;
- anisotropy (crystalline files): measured `uij` from CIF files first
  (COD entries, the references of the file, AMCSD), with source,
  temperature and probe, then phonondb for comparison;
- dynamics: where the VDOS comes from, the msd at 293 K against phonondb
  (Materials Project phonons for elemental metals, which phonondb lacks,
  and measured Debye-Waller factors or published force constants where
  neither has the material), and the heat capacity of the VDOS against
  measured ones at a few temperatures (harmonic Cv can not exceed measured
  Cp, after removing the electronic part of metals). For non-crystalline
  files: composition, density and the dynamics model against references,
  and for S(alpha,beta) tables their sum rules and own integration;
- validation data: EXFOR (`ncdataprep exfor`, saying what was searched),
  heat capacities, measured `uij` or msd, inelastic spectra. The cross
  section well above the Bragg edges (0.1 to 10 eV) against EXFOR also
  tests the scattering lengths of NCrystal's element data (for He they
  were 6% too large);
- adds to `papers_wanted` of `open.json` the papers needed to settle the
  material (a problem, the choice of structure or dynamics, the
  anisotropy), not every paper cited, with search lines checked on
  Crossref and `open_access`;
- gives a verdict, `5.0.0` or `later`, with reasons;
- writes only `triage.json` and `open.json` of its material, and never
  commits.

Batches: 5 first (a metal, an oxide, a hydride, a polymer, a gas), then
10, and 15 once two batches in a row needed no change to the
instructions. Materials already worked on come last. The manager reviews
each batch (checking a sample of claims against the sources), adjusts the
instructions, and commits it before starting the next. After the triage,
the manager gives the maintainer a ranked shortlist.

VDOS curves processed with OCLIMAX (phonondb of 2015 or 2018) are decided file
by file, never for all at once, and only by measurements. A per-file
subagent adds `oclimax` to `triage.json` (format in
[AGENTS.md](../AGENTS.md)): whether the file and the current phonondb
entry agree above the grid start of the file (a sign of the same force
constants, as the 2018 entries can not be fetched), and every measured
check at or below room temperature (Cp, entropy, `uij` or msd, inelastic
spectra, dispersion), each for both curves with its uncertainty. A
harmonic Cv above the measured Cp is wrong. Measured displacements can
be raised by static disorder, and a 0 K calculation is often too stiff
at room temperature (anharmonic softening), so a softer curve can match
by accident. Decision: `phonondb` where the measurements favour it
beyond their uncertainties, `file` where they favour the file, `open`
where there are none or they do not decide (then the papers that would
decide go in `papers_wanted`). An msd difference to phonopy alone
decides nothing.

## Steps

1. **Start.** Create `materials/<name>/` with `material.toml` and a
   `README.md` with the sections below. The file as it is in NCrystal is
   in `build/ncrystal-src/data/` (`matutils.upstream_ncmat`).

2. **Review the existing file.**
   - Does it correspond to its references? Fetch the cited CIF files and
     compare structure, cell, occupancies and composition (e.g. with
     `NCrystal.cifutils.produce_validation_plot`, which reads the COD and
     Materials Project addresses in the comments).
   - Is the Materials Project entry cited? If not, find it and add it
     (see "Standing rules").
   - Check the references themselves: the paper (title, authors, journal,
     year, DOI) against the database entry, and the database entry against
     the paper (e.g. its abstract). Database entries have typos.
   - Header: is everything still true, are the addresses alive and
     current, does it follow [ncmat_style.md](ncmat_style.md)?
   - Density, and the phase and temperature range claimed.

3. **Look for more and better data** ([sources.md](sources.md)): other
   CIF files (better refinements, lower R factors, neutron rather than
   X-ray for light atoms, measured at the relevant temperature), phonon
   calculations and measurements, and measurements to validate against
   (total cross sections in EXFOR, heat capacities, diffraction). Also
   look at what ncrystal-datalib already has for the material.

4. **Structure.**
   - Choose the structure, and say why in the README. Keep the published
     source unless it is shown to be wrong or clearly outdated.
   - Atomic displacements: NCMAT v8 takes anisotropic `uij` for a site
     (only their shape is used, scaled to the msd of the VDOS). Collect
     them from the CIF or from phonons. Omit them when the site is close
     to isotropic (`matutils.ANISO_THRESHOLD`, a deliberately easy to
     change choice), with a comment in the file saying so.
   - The `uij` belong to the site as listed: a different representative
     position of the same Wyckoff orbit needs transformed `uij`. Check
     with structure factors.
   - `@ATOMSITES` rather than `@ATOMPOSITIONS`.
   - Fixes to input files (typos, wrong fields) are made by scripts kept
     in `scripts/`, and noted briefly in the header of the data file.

5. **Dynamics (VDOS).** Reproduce and validate the VDOS curves, from as
   many independent sources as practical: the publication it came from,
   phonondb (phonopy), Materials Project, other calculations or
   measurements, own DFT for small cells. Compare curves, msd and mean
   phonon energies per element, and isotopic masses (e.g. deuterium).
   - Keep the curves of the file unless shown wrong or clearly worse. If a
     new calculation essentially agrees, keep the old curves to avoid
     churn (the header can say that they were confirmed), and deliver the
     new curves as validation data. A file with no changes at all gets
     `unchanged` in `material.toml`.
   - Validation data for ncrystal-datalib (heat capacities, VDOS curves for
     comparison, see `proposals/`) is written to `results/datalib/` by the
     quick scripts (`compare.export_janaf`, `compare.export_vdos`).
   - Measured entropies show how much the phonons soften at higher
     temperatures (`compare.softening`, or `compare.debye_from_entropy` for
     a Debye model), and the msd this gives (`compare.scaled_msd`).
   - For anisotropic sites, also derive the VDOS per principal axis of the
     `uij` into `output/` (not used in the data files yet, as NCMAT has
     no format for it: keep them ready for a quick rerun once it has).
   - Large calculations (more than about an hour on 4 cores) are left for
     later: note in `open.json` what is needed.
   - **Choose between candidates with measured data**, not by which
     calculation looks best. For each candidate (the old curves included):
     - msd per element against measured `uij` (diffraction at several
       temperatures, minus static disorder. X-ray values of light atoms
       are often too large), and against the msd phonopy gives.
     - heat capacity and entropy against NIST-JANAF or calorimetry
       (`compare.export_janaf`, `plots.plot_thermo`).
     - the neutron-weighted DOS (`compare.neutron_weighted`, broadened to
       the resolution of the instrument) against inelastic neutron
       scattering spectra. The low energy peaks are the most sensitive
       test, and the one the integral quantities above can miss.
     - imaginary modes (number, lowest energy): curves from force
       constants with many of them are unreliable.
   - Cross-check our phonopy pipeline on the same force constants with an
     independent code (e.g. Euphonic) when the result matters.
   - If no harmonic calculation matches the measurements (e.g. soft,
     strongly anharmonic modes), molecular dynamics at the temperature of
     interest (VDOS from the velocity autocorrelation, with a
     machine-learned potential validated against DFT phonons) is an
     option. Its curves are then one more candidate, judged as above.
   - Measured data only shown in figures can be digitised from the PDF
     with `fetch.digitised` (traced automatically, with provenance). Say
     so in the README, and in `open.json`. Never digitise by eye.

6. **Produce** the data file with `scripts/produce.py`, using
   `NCMATComposer`, from `input/` and `output/` only. Missing composer
   features are added as NCrystal patches (see [delivery.md](delivery.md)).
   Compare with the file in NCrystal: the diff of the text, density,
   cross sections (e.g. `nctool --plot` of both), Bragg edges. The
   `report` makes standard comparisons at 293.15 and 20K, or at the two
   temperatures (K) of `report_temps` in `material.toml`, e.g.
   `report_temps = [ 740, 1000 ]` for a phase only found when hot.

7. **Validation** for ncrystal-datalib: plot definitions and literature
   data sets in `results/datalib/`, laid out as in that repository
   ([delivery.md](delivery.md)).

8. **README** of the material, sections: Summary (what changed and why,
   in a few lines), Review of the existing file, Sources, Structure,
   Dynamics, Validation, Open issues. Plots as SVG (small) or PNG.
   Curves of VDOS candidates (in VDOS, msd and heat capacity plots) are
   labelled and drawn with `compare.old`, `compare.proposed`,
   `compare.candidate` and `compare.styles`, and measured points with
   `compare.measured`, so the curves of an existing stdlib file being
   improved and the proposed ones are never in doubt. The existing file is
   thick grey, labelled with its NCrystal version, proposed: thick red,
   other candidates: thin dashed, measured: black. This is for the plots
   made here, not for the website.

9. **Report** to the manager (worker) or maintainer (manager): what
   changed, the diff of the data file, plots, decisions taken, decisions
   needed, papers wanted, proposed changes to tooling or docs.
   To the maintainer: one material per message, with all its facts (never
   "as reported earlier"), the plots shown in the conversation, and the
   case for the proposed VDOS made from the measurements above.

## Standing rules

- A material goes into a patch for NCrystal or ncrystal-datalib only after
  the maintainer has signed off on it.
- A material is discussed with the maintainer only once all the papers its
  worker requested are in. A request for "any measurement of X" counts as
  done only when it names a real publication that has been obtained, or
  when the maintainer drops it.
- A material is ready for review by the maintainer (`ready_for_review`
  in `material.toml`) only when its `papers_wanted` is empty, a worker has
  checked it again against the current version of this file and brought
  it up to date, and its questions for the maintainer are in `open.json`.
  It is signed off (`signed_off`) only after that.
- Never rename a data file: add misspelt names to
  [FILE_NAMES.md](../FILE_NAMES.md).
- Mistakes found in COD, AMCSD, Materials Project or other sources go into
  [UPSTREAM_ERRORS.md](../UPSTREAM_ERRORS.md), with the evidence.
- Papers we need but do not have go into `papers_wanted` of the
  material's `open.json`, with what we need from them. Meanwhile, go on
  with what is possible.
- A publication used but not read, or used only as quoted by others,
  always gets an entry in `papers_wanted`. The README may explain it, but
  never instead of the entry.
- Don't drop a paper request just to save downloads. If a request looks
  superseded, say so when the material is discussed, rather than
  removing it quietly.
- Ask for a new paper only when a decision depends on it and the papers
  and data already held can not settle it, and say which decision. Papers
  that would only add detail go under "not checked" in the report, not
  into `papers_wanted`.
- The outcome of every costly investigation goes into a report in this
  repository, never only in a message. A worker writes it in its
  material's README. An investigation that concerns several materials or
  NCrystal itself hands its report to the manager, who reviews it and
  files it in `proposals/`. Agents never write outside their material's
  folder.
- Never read values off figures, unless there is no other way (then
  digitise them with `fetch.digitised`, and say so in the README, and in
  `questions` of `open.json` for the maintainer).
- A new VDOS is a decision for the maintainer. Until it is taken, the
  data file keeps the old curves, and the proposed ones stay in
  `output/` and in the plots and README.
- Every crystalline file cites its Materials Project entry. Keep existing
  references, and when a file has none, look for the matching entry (same
  compound and structure, marked `[with H->D]` and similar as for COD
  entries). Needing an API key is never a reason to skip this: ask the
  maintainer for access. Remove or replace a reference only when it is
  wrong (wrong compound or structure), with the evidence in
  [UPSTREAM_ERRORS.md](../UPSTREAM_ERRORS.md) and the README.

## Choosing validation data

The validation plots on the website are for judging whether a material is
trustworthy, and whether other choices could have been made. Guidelines
so far:

- Show only data that is useful and trustworthy, and decide this for each
  data set, never by default. Leave out rows known to be wrong, and say why
  in the origin of the data.
- Every comparison a proposal rests on must be visible in the plots, with
  measured data over the whole range it covers (e.g. heat capacity from a
  few K to room temperature). An evaluation (e.g. NIST-JANAF) or a model
  does not replace measurements: if they are missing over such a range,
  ask for a paper that has them.
- Use displacements from CIF files only where checked: those of X-ray
  refinements are often poor.
- Heat capacity plots stop where measured Cp and harmonic Cv differ by more
  than a few % (thermal expansion), and say so in a comment.
- A plot may show more than 6 curves and data series when that helps (e.g.
  one series for each temperature), with `max_shown_reason`.
- Other candidate data files go in as `[[datafile]]` marked extra, with a
  reason saying where they do better or worse.

## Review by the manager

Before committing a material: rerun its scripts (`run --full` if
practical), `check`, read the README, look at the plots and the diff of the
data file, and verify a sample of the claims against the sources.

## Lessons

Things learned on earlier materials which apply more widely:

- A COD entry can carry a wrong cell (e.g. digits swapped). Compare with
  the abstract of the paper and with other entries of the same paper.
- For deuterated materials, CIF files of the hydride work, with `[with
  H->D]` after the address in the comments of the data file.
- VDOS for deuterated materials: check that the curves end at the
  frequencies expected for deuterium (about 1/sqrt(2) of hydrogen).
- Per-axis VDOS: project the partial DOS of the phonons on the principal
  axes of the `uij` of the site. Check that the msd per axis reproduces the
  `uij` of phonopy, and that the off-diagonal parts are negligible.
- Harmonic DFT can put soft modes much too low: for rutile, the first
  peak of the neutron-weighted DOS is near 10 meV in all calculations, but
  at 14 meV in the measured spectrum. Look for inelastic neutron
  scattering spectra for every material.
- Universal machine-learned potentials agree with DFT for most modes, but
  not for soft ones: for rutile their harmonic TA energies differ by -26
  to +53% between models. Validate the potential's harmonic phonons
  against DFT and measurements before trusting its MD.
