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

Release 5.0.0 curates only some materials: the focus list and the quick
fixes in [STATUS.md](../STATUS.md), chosen from the triage by how much a
material is used, how wrong its file is, and how much anisotropic `uij`
changes its cross sections. To choose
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
  Cp, after removing the electronic part of metals and semimetals). For non-crystalline
  files: composition, density and the dynamics model against references,
  and for S(alpha,beta) tables their sum rules and own integration;
- validation data: EXFOR (`ncdataprep exfor`, saying what was searched),
  heat capacities, measured `uij` or msd, inelastic spectra. The cross
  section far above the highest phonon energy (typically 1 to 10 eV)
  against EXFOR also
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
constants; the 2018 entries are archived at github.com/WMD-group/phonondb,
which settles it directly), and every measured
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

## Quick fixes

A quick fix corrects a large but simple error of a data file (cell,
density or positions) and brings its header up to
[ncmat_style.md](ncmat_style.md), from sources already held or freely
available. No re-evaluation of the dynamics (a known problem of the VDOS
is stated in the header and README), no paper hunts. Everything else it
changes in the data file against the file of NCrystal 4.4.6 is listed in
the README and the report. Otherwise it follows the steps below, and is
reviewed like any other material. A file changed only in its header keeps
its data lines as they are (`matutils.with_header`): NCMATComposer would
round and reformat their numbers.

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
   - `uij` must obey the symmetry of the site: derive its relations
     (e.g. U12 = U22/2) and check them, rather than trust a named cause of
     a mismatch.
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
   - Where most phonons are excited (near or above the Debye temperature),
     measured entropies show their mean softening (`compare.softening`, or
     `compare.debye_from_entropy` for a Debye model), and the msd this
     gives (`compare.scaled_msd`, single element files only). Below that,
     an entropy mismatch points to the low energy part of the VDOS. Do not
     scale all modes alike when they behave differently (e.g. layered
     materials).
   - For anisotropic sites, also derive the VDOS per principal axis of the
     `uij` into `output/` (not used in the data files yet, as NCMAT has
     no format for it: keep them ready for a quick rerun once it has).
   - An own calculation is part of the work wherever practical, as one
     more candidate (force constants, per-axis VDOS and dispersion on one
     footing): run it without asking when it takes up to a few hours on 4
     cores. Larger ones are left for later: note in `open.json` what is
     needed. It is judged against the measurements like every other
     candidate, and never preferred for being our own. It gets a section
     "Own calculation" in the README of the material, saying how it was
     done in enough detail to reproduce it, and ncrystal-datalib cites it
     by the URL of that section.
   - **Choose between candidates with measured data**, not by which
     calculation looks best. For each candidate (the old curves included),
     per element where the data allow:
     - msd per element against measured displacements (see below), and
       against the msd phonopy gives.
     - heat capacity and entropy against calorimetry, after subtracting the
       electronic part (gamma T, with its reference) for metals and
       semimetals. NIST-JANAF and other
       evaluations are a check and a guide to the measurements behind
       them, never a replacement (`compare.janaf`, `plots.plot_thermo`).
     - the neutron-weighted DOS (`compare.neutron_weighted`, broadened to
       the resolution of the instrument) against inelastic neutron
       scattering spectra. The low energy peaks are the most sensitive
       test, and the one the integral quantities above can miss.
     - measured elastic constants, or acoustic branches near Gamma: they
       fix the acoustic part of the VDOS at low energy (the T^3 limit of
       Cv).
     - phonon dispersion, for candidates with force constants.
     - imaginary modes (number, lowest energy): curves from force
       constants with many of them are unreliable (small ones of bending
       modes near Gamma in layered materials are numerical: impose the
       sum rules).

     Weigh the checks by what matters in simulations: the total cross
     section, and the Bragg intensities (through the msd), come first.
     The other checks still count, and their plots stay wherever they help
     to judge the candidates.
   - NCrystal extends a VDOS below its first point as E^2. Check that this
     holds there (not for the bending modes of layered materials), and
     start the grid low enough that the part below it carries little of
     the msd (which weighs modes as 1/E^2), not just few modes.
   - Layered materials: DFT without van der Waals terms gets the interlayer
     distance and modes badly wrong. Use a functional with them or the
     measured cell, and check the interlayer modes against measured
     dispersion.
   - Coherent scatterers: NCrystal treats inelastic scattering in the
     incoherent approximation, which is poor below the Bragg cut-off and
     for single crystals, and measured spectra (generalised DOS) of
     coherent scatterers are distorted at low energy. Use such data as
     weak evidence only, never to tune a VDOS.
   - **Where to compare.** Both where the material is used (mostly near
     room temperature: msd, entropy, cross sections) and at low
     temperature, where the heat capacity depends mostly on the lowest
     phonon energies (Cv at T comes mostly from phonons below a few kT).
     The msd at low temperature is zero-point motion (mean 1/E of the
     whole spectrum), and its rise with temperature is set by the lowest
     energies (mean 1/E^2). Find the temperatures where the candidates
     differ by more than the uncertainty of the measurements from the
     candidate curves themselves, never from the numbers of another
     material (for Al they were 2 to 100K; a hard material can need higher
     ones, but layered materials have very soft modes next to very stiff
     ones). Towards room temperature and above, measured Cp exceeds the
     harmonic Cv by thermal expansion and anharmonicity. Where Cv is above
     the measured Cp, the excess is a lower bound of the error whatever
     Cp - Cv is. Elsewhere take Cp - Cv from
     the paper, or as T V beta^2 K_T (beta the volume expansion, e.g.
     2 alpha_a + alpha_c for hexagonal cells, K_T the isothermal Reuss bulk
     modulus), and compare with Cv, or stop where it is larger than the
     differences between candidates. Phonon energies change with
     temperature (mostly softening, not for all modes), so one VDOS may
     not fit both ends: give the numbers at both in the README.
   - **Measured displacements.** Values at several temperatures are best:
     they separate the zero-point part, the rise with temperature (set by
     the lowest phonon energies) and static disorder. They come from
     diffraction refinements (single crystal or powder, X-ray or neutron),
     in tables of papers or in CIF files (check which refinement a CIF
     holds: it may be a refit, not the best one). Judge each refinement:
     the main phase of the study, temperature stated, tensors positive
     definite and obeying the site symmetry, uncertainties given,
     agreement with other measurements. Uncorrected extinction, absorption, surface roughness
     and thermal diffuse scattering lower refined displacements, static
     disorder (e.g. stacking faults) raises them. X-ray values of light
     atoms next to heavy ones are less reliable than neutron ones. Never
     use values of side phases (e.g. an impurity or
     a standard refined along), fixed or constrained values, or unphysical
     ones.
   - **Several elements.** NCrystal has one VDOS per element, and scales the
     `uij` shape of each site to the msd of its element. Compare msd and
     partial VDOS per element: a total heat capacity can hide errors of
     opposite sign in different elements. The shape (anisotropy) of
     measured `uij` and their Ueq are separate checks. Sites of the same
     element share one msd: say so when measurements show they differ.
   - Cross-check our phonopy pipeline on the same force constants with an
     independent code (e.g. Euphonic) when the result matters.
   - If no harmonic calculation matches the measurements (e.g. soft,
     strongly anharmonic modes), molecular dynamics at the temperature of
     interest (VDOS from the velocity autocorrelation, with a
     machine-learned potential validated against DFT phonons) is an
     option. Its curves are then one more candidate, judged as above.
   - Measured data only shown in figures: first look for other
     publications that tabulate the same kind of data (other measurements,
     later papers, reviews), and ask for them as in "Standing rules".
     Otherwise they can be digitised from the PDF with `fetch.digitised`
     (traced automatically, with provenance). For a PDF that is not open
     access, digitise once with `digitise` outside the repository and keep
     the points in `input/`, with provenance citing the publication. Say
     so in the README, and in `open.json`. Never digitise by eye.
   - **Propose** only a candidate that agrees with the measurements within
     their uncertainties, Cv above the measured Cp included. If none does,
     say so. Curves spliced from different sources or adjusted by hand are
     a last resort: only when no single candidate agrees, and with what is
     spliced and why explained in the README.

6. **Produce** the data file with `scripts/produce.py`, using
   `NCMATComposer`, from `input/` and `output/` only. Missing composer
   features are added as NCrystal patches (see [delivery.md](delivery.md)).
   Compare with the file in NCrystal: the diff of the text, density,
   cross sections (e.g. `nctool --plot` of both), Bragg edges. The
   `report` makes standard comparisons at 293.15 and 20K, or at the two
   temperatures (K) of `report_temps` in `material.toml`, e.g.
   `report_temps = [ 740, 1000 ]` for a phase only found when hot.

7. **Validation** for ncrystal-datalib: plot definitions, literature data
   sets and the data files of other candidates in `results/datalib/`,
   laid out as in that repository ([delivery.md](delivery.md)), written by
   the quick scripts (`compare.export_literature`,
   `compare.export_datafile`, see `datalib()` in
   `materials/Al_sg225/scripts/plots.py`). The formats are in
   `validation/README.md` of ncrystal-datalib. Choose the data as in
   "Choosing validation data" below.

8. **Summary** for the website: `results/summary.md`, one or two
   paragraphs of prose (at most 1000 characters, about 10 lines) shown at
   the top of the page of the data file (`compare.export_validation` puts
   it in the validation file). The main ideas
   and decisions: where the structure, `uij` and VDOS come from, what the
   file suits and its main limits. Written as the website texts ("Naming
   things").

9. **README** of the material, sections: Summary (what changed and why,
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

10. **Report** to the manager (worker) or maintainer (manager). First,
   for each validation plot: the measured data it shows, over which
   temperatures, and what is missing and why. Then any feature of
   ncrystal-datalib that is needed (the maintainer asks for it). Then:
   what changed, the diff of the data file, plots, decisions taken,
   decisions needed, papers wanted, proposed changes to tooling or docs.
   To the maintainer: when a material is ready for review, the manager
   says so, with at most one or two sentences of highlights. The
   maintainer says when to hear about it. Only then does the manager send
   the review: one material per message, with the preview zip of its
   validation page (the website built with only its data file, plus the
   curves of the file of NCrystal 4.4.6). Beside it, in the message: what
   changed against the file of NCrystal 4.4.6, the decisions needed, and
   anything else the maintainer should know, with all its facts (never
   "as reported earlier"). Zips are sent when the maintainer can view
   them.

## Standing rules

- A material goes into a patch for NCrystal or ncrystal-datalib only after
  the maintainer has signed off on it.
- Housekeeping (stale entries, outdated texts across folders) is done at
  once and without asking, not postponed.
- Until a material is ready for review, preparing it is the manager's
  job: fixes to its texts, plots and data (e.g. a claim that does not
  hold) are made without asking, and the maintainer sees them at review.
  So is the choice of the proposed candidate: the material goes to review
  with the best candidate proposed and the others shown, and the
  maintainer decides there. Brought to the maintainer early: new needs
  from ncrystal-datalib, papers, and expensive computations.
- A material is discussed with the maintainer only once all the papers its
  worker requested are in, or the maintainer has deferred or dropped them.
  A request for "any measurement of X" counts as done only when it names a
  real publication that has been obtained, or when the maintainer drops
  it. A deferred request stays in `open.json`, and the material goes ahead
  without it: its README says what is open because of it.
- A material is ready for review by the maintainer (`ready_for_review`
  in `material.toml`) only when its `papers_wanted` is empty, a worker has
  checked it again against the current version of this file and brought
  it up to date, and its questions for the maintainer are in `open.json`.
  It is signed off (`signed_off`) only after that.
- The maintainer approves a material from its validation page on the
  website alone. So the page (summary, data file header, validation plots
  and their comments) carries the case: the measurements that decide, the
  proposed file, and the main alternatives that lost, clearly labelled,
  with the summary saying with numbers why each lost. Variants of one
  candidate, intermediate steps and checks stay in the README.
- Never rename a data file: add misspelt names to
  [FILE_NAMES.md](../FILE_NAMES.md).
- Mistakes found in COD, AMCSD, Materials Project or other sources go into
  [UPSTREAM_ERRORS.md](../UPSTREAM_ERRORS.md), with the evidence.
- Papers we need but do not have: first look for a legal free copy and
  download it (open-access article, arXiv, OSTI and other government
  reports, NIST J. Res., e-periodica, an author manuscript on a university
  page), into the scratch folder, never into this repository. No shadow
  libraries, no bulk downloads from publishers. Only papers with no such
  copy go into `papers_wanted` of the material's `open.json`, with what we
  need from them. Meanwhile, go on with what is possible.
- Search for measurements of every quantity that is plotted, over the
  whole range of temperatures and energies of the plots, in the
  literature (Crossref, OpenAlex) and EXFOR, not only in the papers at
  hand.
- Papers wanted: none by default. Most materials need no new papers
  (about 500 are held already). Ask for a paper only when a decision
  depends on it and the papers and data held can not settle it, and say
  which decision. A publication used only as quoted by others is named as
  such in the README and gets no entry. Papers that would only add detail
  go under "not checked" in the report. An existing entry that fails this
  test is removed and listed in the report, never removed quietly.
- The outcome of every costly investigation goes into a report in this
  repository, never only in a message. A worker writes it in its
  material's README. An investigation that concerns several materials or
  NCrystal itself hands its report to the manager, who reviews it and
  files it in `proposals/`. Agents never write outside their material's
  folder.
- Tables are transcribed by Sonnet, not by workers, in two phases: the
  worker reads the material and its publications, then stops with a list
  of the tables it needs (publication, page, table, columns). The manager
  has Sonnet transcribe them (all rows, digits as printed, with the values
  it is unsure of) and checks smooth columns by second differences. The
  worker then resumes and checks the flagged values against the page. A
  second transcription is made only for tables that stay unclear.
- Never read values off figures, unless there is no other way (then
  digitise them with `fetch.digitised`, and say so in the README, and in
  `questions` of `open.json` for the maintainer).
- A new VDOS is a decision for the maintainer. Until it is taken, the
  data file in `results/` keeps the old curves, and the proposed data
  file is `output/<name>.ncmat` (as in `materials/Al2O3_sg167_Corundum`).
  The validation files are written for that proposed file as the data
  file of the material, never as an extra `[[datafile]]`.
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
- Every comparison a proposal rests on must be visible in the plots where
  the format allows, with measured data over the whole range where it is
  made (e.g. heat capacity from the lowest temperatures that tell the
  candidates apart up to where the material is used). If the plots can
  not show a comparison the proposal rests on, propose a new kind of plot
  to ncrystal-datalib rather than leaving it in the README only. Until
  then (e.g. per-axis displacements, oriented samples, neutron-weighted
  spectra of compounds) it goes in README plots, and the `comment` of the
  nearest website plot says so. An evaluation (e.g. NIST-JANAF) or a model
  does not replace measurements: if they are missing over such a range,
  ask for a paper that has them.
- Measured phonon dispersion, where it tells candidates with force
  constants apart: a dispersion plot with the measured points and dense
  calculated branches of each such candidate, each followed through
  crossings and tied to its data file.
- Measured displacements as judged in step 5: Ueq (trace/3) per element,
  averaged over its sites by multiplicity, at all the temperatures
  measured.
- Set `xmax` of heat capacity plots where Cp - Cv becomes larger than the
  differences between candidates, and say so in the `comment`.
- A plot may show more than 6 curves and data series when that helps (e.g.
  one series for each temperature), with `max_shown_reason`. Marking some
  `extra`, or a further plot with its own `title`, can be clearer.
- Other candidate data files go in as `[[datafile]]` marked extra, with a
  reason saying where they do better or worse.

## Naming things

Texts on the website, in READMEs, reports and messages to the maintainer
must be clear to a reader who knows nothing of the review or of when they
were written:

- Name data files by their file names (e.g. Al_sg225.ncmat), versions by
  their numbers (e.g. NCrystal 4.4.6), and curves and data by their source
  (e.g. "phonondb mp-1143", "Lodziana and Parlinski 2003", "EXFOR
  31743002").
- Never use words whose meaning depends on when, where or by whom they are
  read: "current", "today's", "old", "new", "now", "latest", "this file",
  "here", "above". A later reader can not tell whether "old" or "current"
  means a release or a step in between, while "NCrystal 4.4.6" is clear.
- In the plots of a material (`compare`), the curve of the released file
  is labelled with its NCrystal version, the one proposed for the file
  "PROPOSED:", others "alternative:", and data "MEASURED:", each followed
  by its source.
- Website texts describe the data file as published. They never mention
  the review itself (proposed, replaced, old curves, what changed). They
  should explain the choices behind the file and their alternatives, by
  source and with numbers, where that helps users judge the file. Validation
  files are written for the proposed data file as final, so that what the
  maintainer reviews is what gets published. The curves of the file being
  replaced appear only in the builds made for the review.
- In reports and messages to the maintainer, "proposed" and "replaced" are
  fine, each with the name of what is meant (e.g. "the VDOS of phonondb
  mp-1143, proposed for Al2O3_sg167_Corundum.ncmat").

## Before an NCrystal release

Everything here must be rerunnable mechanically with the NCrystal named in
`ncrystal/ncrystal.toml`. Before an NCrystal release (e.g. 5.0.0), once its
development has settled:

1. Revisit every pin: update it, or keep it with a reason.
   - `ncrystal/ncrystal.toml`: the NCrystal to use.
   - `ncrystal/patches/`: drop the patches now in NCrystal.
   - `devel/reqs/requirements.txt` (minimum versions) and
     `devel/reqs/tools.yml` (external tools, and its review date).
   - `old_versions` in `material.toml`: rerun with current versions, or
     keep the reason.
   - Fixed choices of remote data in the scripts of the materials (e.g.
     phonondb entries, COD and Materials Project IDs, EXFOR subentries):
     look for newer or corrected versions (see UPSTREAM_ERRORS.md).
2. `ncdataprep setup --update` and `ncdataprep tools`, then
   `ncdataprep run --full` (all materials, slow scripts too, which can take
   hours) and `ncdataprep nctest`.
3. Review `git diff`. Every change must have a known cause (new versions,
   refetched remote data). A changed data file in `results/` is explained
   in the README of its material, or its cause fixed. Fetched inputs
   changed only cosmetically (e.g. the date lines of COD files) are
   restored with `git checkout`.
4. `ncdataprep check` passes, and the maintainer gets a report of what
   changed and why, before the next delivery.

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
