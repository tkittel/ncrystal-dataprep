# Sources of data

Where to look, and how to use what is found. Record every file used in
`input/provenance.json` of the material (terms in `checks.TERMS`), and
check the terms before keeping a file.

## Crystal structures

- **Crystallography Open Database** (COD, CC0):
  `https://www.crystallography.net/cod/<id>.cif`. Search by elements with
  `https://www.crystallography.net/cod/result?el1=Mg&el2=H&strictmin=2&strictmax=2&format=json`
  (any number of `elN`, `strictmin/max` = number of elements). Entries
  differ in quality: prefer neutron data for light atoms, low R factors,
  the temperature of interest, and `uij` when present.
- **Materials Project** (CC BY 4.0, DFT, so cells are typically 1-3% off, much more for the
  interlayer distance of layered materials):
  `ncrystal_cif2ncmat mp-<id>` or the `mp-api` package. Needs
  `MATERIALSPROJECT_USER_API_KEY` (32 characters).
- **AMCSD** (American Mineralogist Crystal Structure Database): many
  minerals, also in COD (look there first, as the terms are clear).
- ICSD and other licensed databases: not usable here.
- Publications: the original papers, for checking database entries.

`NCrystal.cifutils.produce_validation_plot` compares the elastic cross
sections of a data file with those of the CIF files whose addresses are in
its comments.

## Dynamics

- **phonondb** of A. Togo (CC BY 4.0, PBEsol, phonopy): one dataset per
  Materials Project entry in the NIMS Materials Data Repository, collected
  at `https://mdr.nims.go.jp/collections/d7aab932-8512-4b9a-b93d-b61f6e5e7019`
  (an entry: `https://mdr.nims.go.jp/datasets/<uuid>`, all its files:
  `https://mdr.nims.go.jp/datasets/<uuid>.zip`, and `fetch.phonondb`).
  Older addresses with short IDs redirect to these. Load
  `phonopy_params.yaml.xz` with phonopy, set isotopic masses with
  `ph.masses` where needed (e.g. deuterium), and calculate partial DOS and
  thermal displacements (`thermal_displacements` gives a flat array:
  reshape to (-1,3)).
- **Materials Project** phonons (`fetch.mp_phonon_dos`, with `mp-api`),
  for a second opinion. Its newer (pheasy) phonons also cover elemental
  metals that phonondb lacks.
- Publications with phonon calculations or inelastic neutron scattering:
  the source of most curves in the library. Their numbers are rarely
  tabulated.
- Own DFT (e.g. phonopy with a plane wave code): realistic for small cells
  on 4 cores. Larger ones can be run on bigger machines by the maintainer:
  prepare the inputs, note it in `open.json`, and do those materials last.
- **Euphonic** (spectra from force constants): to compare with inelastic
  neutron scattering data.

## Measurements to validate against

- **EXFOR** (total cross sections): validation plots of ncrystal-datalib
  take EXFOR subentry IDs (see `validation/README.md` there). Some sets are
  good, others less so: look at all of them before choosing. Search all
  of EXFOR with `ncdataprep exfor` (a local copy of the JSON version of
  the IAEA, in `build/exfor_json`, updated with `--update`). Compounds
  have targets like `9-F-CMP` (the compound is only named in the sample
  text, written in many ways, e.g. `MGF2` or `MG-F2`), so search for the
  formula and for each `<Z>-<El>-CMP`, with `--process ''` to see more than
  total cross sections, and say in the README what was searched. Some
  entries are transmissions (unit `NO-DIM`): the cross section is
  -ln(T)/n, with n the `THICKNESS` (ATOMS/B) of the entry (check in its
  sample text what an "atom" is, e.g. a CH2 unit).
- **Heat capacities**: collected for many materials, from several
  sources, in K. Ramic et al., "NJOY+NCrystal: An open-source tool for
  creating thermal neutron scattering libraries with mixed elastic
  support", Nucl. Instrum. Methods A 1027 (2022) 166227,
  https://doi.org/10.1016/j.nima.2021.166227. Also the original sources it
  cites, and NIST-JANAF.
- Mean squared displacements or `uij` from diffraction at several
  temperatures (CIF files, papers).
- Inelastic neutron scattering spectra (e.g. of the ISIS TOSCA database).
- Data sets which are not in EXFOR go to the `3rdparty/literature/` of
  ncrystal-datalib, with the publication, how the values were obtained,
  and their terms. Numerical values from tables of a cited publication are
  fine, values read off figures only as in [process.md](process.md).
- **Neutron-electron scattering**: NCrystal leaves it out. It changes
  cross sections by about 2 Z |b_ne| (1 - f(Q)/Z) / b, with
  b_ne = -1.32e-3 fm and f the X-ray form factor. At eV energies (f near
  0) that is about +1% for Al and Ca and +2.3% for Pb. Measured
  epithermal free cross sections (e.g. Koester's) contain it. Correct for
  it before calling element data or a material wrong. Details:
  [proposals/element_data](../proposals/element_data/README.md).
