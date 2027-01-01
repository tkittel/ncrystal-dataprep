# Status

What concerns several materials or the repository, and awaits the
maintainer. The state of each material, its papers wanted and its
questions for the maintainer: `ncdataprep status` (from `material.toml`
and `open.json` of each material).

## Focus of release 5.0.0

Agreed with the maintainer (chosen from the triage by use, by how wrong
the file is, and by the effect of anisotropic `uij`):

- Focus materials: C_sg194_pyrolytic_graphite, Bi_sg166,
  MgO_sg225_Periclase, Pb_sg225, TiO2_sg136_Rutile, W_sg229, Ba_sg229,
  Al2O3_sg167_Corundum, Si_sg227, Al_sg225, SiO2-alpha_sg154_AlphaQuartz.
- Quick fixes (see `docs/process.md`): KOH_sg4_PotassiumHydroxide,
  Ca_sg229_Calcium-gamma, Rb_sg229, K_sg229, Y2SiO5_sg15_YSO,
  MgF2_sg136_MagnesiumFlouride, GaSe_sg194_GalliumSelenide (sites
  swapped), BO3H3_sg2_BoricAcid (density), Polystyrene_C8H8 (density),
  PVC_C2H3Cl (density, rigid or plasticised PVC to decide).
- Left out for now: Polyethylene_CH2 (coherent effects), new hydrogen
  materials (hydroxides, hydrides, the dynamics of boric acid),
  LiquidWaterH2O_T293.6K (ENDF kernel), and files with only small
  problems.

## Awaiting the maintainer

- The delivery branch of ncrystal-datalib holds only the temporary CI
  commit until materials are signed off.
- Titles (first header line, the description on the website of
  ncrystal-datalib): reviewed in `docs/titles.md`, 83 of 134 to change.
  Questions 1 to 4 there (capitalisation, phase prefixes, mineral or
  systematic name first, mineral names) decide most of them. Clear
  errors independent of those: ZrF4-beta is the alpha phase, the Lu2SiO5
  title is not a name, UO2 is titled Uraninite, misspellings (Paladium,
  Thalium, dixoide, MagnesiumHydride, MagnesiumDeuteride in the rework
  too). The reworked titles of B4C and aragonite run onto a second line,
  which the website cuts.
- To do (asked for by the maintainer): Materials Project references for
  the crystalline files without one. For 28 files without a material
  folder, the matching entries are in `materials/<name>/input/
  materialsproject.md` (`ncdataprep mpsearch`): their workers add them.
  Zn (parked): mp-79 matches, to add when it is taken up again. Ba: no bcc
  entry (see its README). Rb cites mp-70, a distorted P1 cell.
- Reading pilot: Al_sg225 (proposed VDOS) and Al2O3_sg167_Corundum (O
  uij and header, phonondb VDOS proposed, questions in its `open.json`)
  are done, with validation plots of the new kinds of ncrystal-datalib,
  and wait for the maintainer. Pyrolytic graphite is next.
- Materials Project phonons now use their Born charges (the
  non-analytic term), in all 41 materials with such candidates. The
  choice of data file holds everywhere, but these are now close calls:
  - NaCl: the Materials Project fits the dispersion and the heat
    capacity at low temperature better, the room temperature msd and
    entropy worse.
  - BaF2: the Materials Project fits the sound velocities, the msd of
    Cooper and S(298K) better, the msd of Butt and S(100K) worse.
  - GaN: the Materials Project fits the LO modes (-3 against -5%), the
    dispersion of Ruf (2.5 against 3.1% rms), the entropy and the msd
    better, the sound velocities (to -12.5%) and the Debye temperature
    at 0K worse.
  - Al4C3: the Materials Project fits the heat capacity better (+4.9
    against +9.6% at 30K).
  - CeO2: the Materials Project fits the T^3 law better (+0.8 against
    -5.8%).
  - Al2O3: the dispersion of the Materials Project now matches phonondb
    (LO at Gamma within 0.07 THz), its sound velocities are worse.
  - Th3N4: the two candidates are about equal.
  - ThO2: mixed.
- The Materials Project recalculated aragonite: it is now unstable along
  a* and b* (to -1.9 THz), and the uij shapes of the data file changed
  (anisotropy of Ca 0.20 against 0.29). Using phonondb for the shapes is
  an option. The recalculated MgF2 has imaginary modes too.
- Publications obtained by the maintainer in December 2026 are now in the
  READMEs, plots and files of the materials concerned (not signed off).
  To report to the maintainer one material at a time, once all its papers
  are in.
- LiFePO4_sg62_LithiumIronPhosphate: new material. VDOS of MACE-OMAT-0
  (Apache-2.0 data file, the model and OMat24 cited), magnetic scattering
  as a header note: decided with the maintainer. Next: the preview of its
  validation page.
- Requested by the maintainer, not yet arrived: Schmunk et al., total
  cross sections of Ti, V, Y, Ta and W (Ti, V, Y, W); Joki et al., total
  slow neutron cross sections of Ti, Zr and Hf (Ti, Zr, HfO2); the
  specific heat of gallium selenide and thallium selenide (GaSe). Their
  data points are in EXFOR already, except those of GaSe.
- Fe3C (cementite): harmonic phonons of MACE-OMAT-0 are not usable. Its
  equilibrium volume is 6% below the measured one (146 against 155 Aa^3,
  Wood et al. 2004 at 300K), as for non-magnetic cementite, and the
  relaxed C position moves by 0.12 Aa. The phonons of this ferromagnet
  need a magnetic calculation. The measured heat capacity (Andes 1935)
  includes a magnetic part, and the displacements of Wood et al. are not
  reliable (u of C falls with temperature), so they would not catch it.
- Na2Ca3Al2F14_sg199_NAC: new material, VDOS and uij shapes of the
  Materials Project phonons (mp-555730). Courbion and Ferey 1988 read:
  COD 1000236 has U12 and U23 of F1 and F2 exchanged. Questions in its
  `open.json`: the VDOS, the COD error, the cell, the name.
- YBa2Cu3O7_sg47_YBCO: new material, VDOS of MACE-OMAT-0 (zone-centre
  modes 4.7% low, Cv within 2.1% of the Cp of Robie and Hemingway 1994
  from 100 to 300K). Questions in its `open.json`: oxygen content, static
  in-plane displacements (Schweiss et al. 1994), VDOS per element or per
  site.
- New materials surveyed: NAC, YBCO, Fe3C, YIG and Fe3O4. Cd metal
  dropped for now: its absorption is far from 1/v (resonance at 0.178 eV),
  so it waits for tabulated absorption in NCrystal.
- Energy dependent scattering lengths and absorption (resonances of
  ENDF/B-VIII.0) are being added to NCrystal. Once there: Cd first, then
  if wanted In, Hf, Rh, Ir and Gd become candidate new materials, and the
  EXFOR comparisons of files with resonances near thermal energies
  (Lu2O3, Dy2O3, HfO2) are redone.
- Ta_sg229: new material, VDOS of a Born-von Karman model fitted to the
  measured zone boundary phonons (Woods 1964) and elastic constants
  (Katahara et al. 1976): msd at 293K 2.2% below Butt et al. 1988.
  Machine-learned potentials give a 40% larger msd. Absorption is 1/v,
  16% below ENDF/B-VIII.0 at 0.5eV (resonance at 4.28eV). Questions in its
  `open.json`: the VDOS, absorption, the cell, the name.
- Cs_sg229: new material, VDOS of own DFPT phonons (PBE) scaled by 0.881
  to the evaluated entropy at 298.15K: msd within 9% of that of the
  measured phonons from 77 to 295K, unscaled 27 to 29% low. Cell measured
  at 78K (room temperature about 1.6% larger). Alcock et al. 1994 read:
  their bcc cell at 298K is that of fcc Cs-II at 2.3GPa. Questions in its
  `open.json`: the VDOS, the cell, the Alcock errors, a denser DFPT.
- Co_sg194: new material, VDOS of the Born-von Karman model of the
  measured dispersion of fcc Co0.92Fe0.08 (Svensson et al. 1979, force
  constants checked against the page image of Landolt-Boernstein), a few
  per cent soft at low energies (Cv 1.7% and entropy 3.5% above
  NIST-JANAF less gamma T at 100K, elastic Debye temperature 4% low). The
  hcp dispersion of Wakabayashi et al. 1982 (digitised) does not single
  out a better candidate. Isotropic displacements. Magnetic Bragg
  scattering (up to 130% of some peaks) is stated in the header only.
  Questions in its `open.json`: the VDOS, uij, magnetic scattering.
- Survey of December 2026: also possible alpha-U and h-BN, C60 not
  modelled as its molecules rotate at room temperature.
- NCrystal patches: 080100 (app_fillhkl without space group, with uij),
  080200 (uij errors name the site, a space group not fitting the uij is
  BadInput) and 080300 (latticecells with occupancies), all discussed. A
  fourth, for the
  sabcache test (Al2O3 with uij), is held: in its agreed form it would
  fail the test stages before the Al2O3 data file.
- To do (tools): NCrystal gets heat capacity from a VDOS (`VDOSEval`) and
  new queries. Then replace our own `cv`, `entropy`, `cv_file` and
  `entropy_file` in `ncdataprep/compare.py` (used by the plots of 45
  materials) with them, and check that the results agree.
- Triage for release 5.0.0 (`triage.json` of each material, see
  `docs/process.md`): findings concerning several files:
  - NCrystal's element data (all Sears 1992), audited in December 2026
    against newer values, EXFOR (corrected for the neutron-electron term)
    and ENDF/B-VIII.0 (Al, Ca and Xe in full in
    [proposals/element_data](proposals/element_data/README.md)). For the
    maintainer to decide, not yet written up as proposals:
    - Evidence per element is in `elements/`: Al, Be, Ca, He and Xe, all
      the values differing from Sears 1992 (Fix 1 of `NCAtomDB.cc` adds
      Tc, Pm, Ra and Pa with the values of Sears). Ti and Rb follow once
      decided.
    - He: b 3.0982 fm (Haun 2020), agreed, as NCrystal patch 080400.
    - Be: abs 8.3 mb, agreed, as NCrystal patch 080500. sigma_inc kept at
      0.0018 b (Glaettli 1987, 0.004 b of Mughabghab is an upper limit).
      b kept at 7.79 fm (7.77(2) from eV totals, within 1.3 sigma). Settled.
    - Ti: proposed abs 6.43 b, bound sigma_s 4.02 b (sigma_inc 2.53 b),
      b -3.438 fm kept (Koester 1993 for the first two, Bauspiess 1978).
      Waits for the papers of Joki 1961 and Schmunk 1960 (their samples).
    - Rb: proposed sigma_inc 0 (Koester 1981, Copley and Rowe < 0.1 b).
      Waits for the paper of Koester 1981.
    - Tabled until NCrystal has energy-dependent cross sections: V
      sigma_inc 4.96 b, Cu (b 7.689 fm, sigma_inc 0.50 b), N b 9.26 fm, Mg
      sigma_inc 0.050 b (all 1 to 2%, not certain), Dy abs 943 b (Dy-164
      2650 b), Tm abs 105 b. Unsettled: Th b, Ga and Ba absorption, Ho and
      Eu b, Pd b, 157Gd absorption.
    - La: the free atom total cross section is about 10% below measured
      totals of La from 0.03 to 3 eV (EXFOR 23613003, 12065004, 11361008:
      15.6 to 15.8 b at 0.1 eV, NCrystal 14.05 b), so LaBr3 is about 3%
      low at thermal energies (question in its `open.json`). Ga: the
      epithermal total of natural Ga is 4 to 5% above NCrystal (EXFOR
      30756002, 21953008, see GaN).
    - Absorption is not 1/v below a few eV for Cd, Gd, Sm, Eu, Lu, Dy, In,
      Hf, Ir, Rh, Er (and above 0.3 eV Au, Ag, Tm, W, Th, Sr, Kr, Xe):
      stdlib Lu2O3 and Lu2SiO5 (-16% at 5 Aa, x3.5 at 0.1 eV), Dy2O3, HfO2,
      Tm2O3 and others change. Needs tabulated absorption in NCrystal.
    - Coherent scattering uses only the real part of b: wrong for Gd, Sm,
      and their isotopes, 113Cd and 10B (|b(E)|^2 needed).
    - Earlier claims for Si, S, Bi, Pb and Tl here were explained by the
      neutron-electron term and are withdrawn. Sn's cold-neutron gap is
      not explained by its absorption (still open).
  - The 15 polymer files other than polyethylene treat C, N, O and Cl as
    Debye solids at 400 K (the default of `ncrystal_hfg2ncmat`): heat
    capacity 1.4 to 2.4 times the measured one (ATHAS tables), and still
    1.2 to 1.3 times with 800 K (PC, PP). Better settled once, in that
    default, than file by file. Also common to these files: densities
    off by 3 to 9% (PVC low, Polystyrene low, Polycarbonate, Polylactide
    and Epoxy high, Polyester labelled amorphous but 20% crystalline),
    and an incomplete Romanelli et al. 2021 citation in the header.
  - VDOS curves processed with OCLIMAX (66 files): msd above phonopy on
    the same force constants, by 27 to 30% for Lu2SiO5, 15 to 23% for
    Bi4Ge3O12, 19 to 20% for AgBr, 14 to 19% for Al4C3, 16 to 19% for GaSe
    and MgO, 18% for Ba in BaO, 13 to 18% for NaI, 14 to 16% for KBr, 11
    to 16% for NaBr, 8 to 15% for MgCO3, 14% for Th in ThO2, 12% for Ce
    in CeO2, 9 to 12% for KF, 5 to 14% for CaH2, 5 to 12% for CaO, 7 to 9%
    for AlN, NaCl, GaN and Li2O, 20% for Sr in SrH2, 13 to 17% for TlBr,
    20 to 30% for Th3N4, 3 to 4% for ZnF2, 10 to 14% for BeF2, 19 to 40%
    for aragonite, 5 to 14% for LiF, 9 to 13% for HfO2, 18 to 33% for
    sodalite, 6 to 9% for NaF, 7 to 9% for Mg2SiO4, 7 to 8% for MgAl2O4,
    6% for F in MgF2, 16% (H) and 27% (Li) for LiH, 12% for Lu in Lu2O3
    (which still fits Cp better than phonondb), for PbO-alpha 27% (Pb)
    and 17% (O) above neutron Ueq (its phonondb entry is unstable), 17%
    (Ti) and 6% (O) for anatase, 22 to 24% for Y2SiO5 (also 4 times the
    measured T^3 heat capacity below 2.4 K), 10% (Zn) and 9% (S)
    for ZnS, 15% (Y) and 6 to 7% (Al, O) for YAG, 11% for Tm in
    Tm2O3, 11 to 12% for ZrO2 (whose
    Cv is 7.7% above the measured Cp at 100 K). Not all are affected: 2 to 4% for BaF2, LaBr3, Be3N2 and PbF2. Three causes: spurious
    peaks at low energy (GaSe, MgO, Lu2SiO5, AgBr, LiH), a grid that starts
    high, filled with E^2 below (CaF2 15.6 meV, AlN 23.2 meV, Al4C3 16.5
    meV, CaO 15 meV, CeO2 11.5 meV, grid starts 0.7 to 31.5 meV, median
    6), and no correction for the LO-TO splitting of ionic crystals (CaO,
    KF, KBr, BaO), which matters less. Checked in the triage of each.
  - Alkali metals: the VDOS of Na was measured at 90 K and is too stiff
    at room temperature (msd 19% below Butt et al. 1988, anharmonic
    softening). K and Rb (see their folders) likewise: best settled
    together.
  - Gas files (He, Ne, Ar, Kr, Xe): density for 273.15 K, but the default
    temperature is 293.15 K, so the density is 7.3% too high there.
  - Absorption in NCrystal is 1/v, which misses low resonances: natural
    Lu (Lu-176 at 0.141 eV) is measured 1.39 times NCrystal at 50 meV and
    9.3 times at 0.141 eV (EXFOR 21025.004). Affects every Lu file. Dy:
    measured 0.85 of NCrystal at 0.1 to 0.4 eV (EXFOR 12083.002). Hf
    (Hf-177 at 1.1 eV): 1.19 to 1.51 times NCrystal at 0.2 to 0.4 eV
    (EXFOR 11635.007). Tm (3.9 eV resonance): 1.25 at 0.5 eV, 1.4 at
    1 eV, 2.3 at 2 eV (EXFOR 13725.008-009).
  - Paramagnetic scattering, which NCrystal does not model: Ho measured
    1.40 times NCrystal at 17 to 26 meV (EXFOR 12123.002), about 24% of
    the Ho2O3 total. Tm measured 1.20 to 1.36 times NCrystal at 25 meV
    to 0.3 eV (EXFOR 13725.008-009, 30224.013), about 27 b per Tm and
    19% of the Tm2O3 total. Also Dy oxide, size not yet known.
  - W and Zr: VDOS both digitised from Crocombette et al. 2015, and both
    too soft (W msd 21% above Butt et al. 1988). Perhaps the axis
    calibration.
- Tools: `digitise` should take non-JPEG images and a target colour.
  `compare.exfor` should read EXFOR tables with EN-MIN and EN-MAX
  columns (Th_sg225 has its own reader, Koester 1987 for Ge is checked in
  its plots.py only) and with two DATA columns (EXFOR 23721002, left out
  for diamond), or energies in other units than eV (local helpers in the
  plots.py of Mg, Sc, Ti, Y and Zr). The datalib check fails on EXFOR
  files not shown, so a dropped subentry is kept as extra data. Also not
  read: energies in micro-eV or keV, wavelength columns (WVE-LN), and
  cross sections in a column not called DATA (local code in the plots.py
  of the bcc metals).
- Shortlist for a further round of materials, if the maintainer decides
  there is time: Ni_sg225 (VDOS too soft, msd 10% above Butt et al.
  1988), then Nb_sg229 (msd 7% above). K, Rb and Na: a room temperature
  VDOS for all three in one pass.
- Tables of the quick passes typed from the PDF text layer were checked
  value by value against the page images: all match. Six more tables
  were transcribed and added to the validation of Pt, diamond, Ge, UO2
  and Mg. UO2: the msd of U is 7 to 31% below Willis 1963 at all nine
  temperatures, which its header does not yet say (it quotes 20C only).
- The phonons of the Materials Project for Ti (mp-46) and Zr (mp-131)
  have imaginary modes (8 and 54, also after symmetrising the force
  constants), so their msd and uij are not usable. The triage of both
  quotes other numbers (Ti msd 0.00663 against 0.00880 Aa^2 now). In a datalib clone, `ncdatalibtool
  fetch` does not refresh codes.json after a checkout unless the cached
  EXFOR files are removed, and literature ids can not have hyphens. The entropy panel of
  `compare.plot_thermo` is only valid at high temperature.
- Proposals for ncrystal-datalib (in `proposals/`): heat capacity plots
  and VDOS comparison plots.
