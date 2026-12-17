# Status

The state of the materials, and what awaits the maintainer.

## Materials

| Material | State | Papers | Notes |
|---|---|---|---|
| MgD2_sg136_MagnesiumDeuteride | tested, not signed off | all in | cell corrected, uij added |
| Al_sg225 | tested, not signed off | 1 missing | VDOS kept (own DFPT agrees, msd +3%), header updated, msd 11% below the measured B of Butt 1988 (a curve from the Kresch 2008 300K force constants would fit), heat capacity and VDOS validation data, more EXFOR data in the validation plots |
| MgF2_sg136_MagnesiumFlouride | tested, not signed off | 3 missing | c corrected (misprint in Table 1 of the cited paper), uij from phonondb (shapes as the neutron uij of Vidal-Valat 1979), VDOS kept (neutron Ueq 18-24% below, long-wavelength cross section of Barker 2008 6% above at 293K) |
| LiF_sg225_LithiumFlouride | tested, not signed off | 1 missing | a corrected (4.0173 to 4.0269, Thewlis 1955 agrees to 0.017%), VDOS kept, shell model II of Dolling 1968 proposed in output/ (weak evidence) |
| NaF_sg225_SodiumFlouride | tested, not signed off | 1 missing | a corrected (4.62 to 4.634), VDOS kept, shell model VI of Buyers 1967 proposed in output/ (file 2-3% soft by entropy, LO top 43 against measured 52 meV) |
| K_sg229 | tested, not signed off | all in | room temperature cell (a 5.247 to 5.328, the 296K molar volume of Anderson and Swenson), VDOS kept (Cowley model A, 9K), curve x0.88 proposed (Buyers 1969 shifts at 299K, measured B) |
| Rb_sg229 | tested, not signed off | 1 missing | room temperature cell (a 5.605 to 5.700, measured by Kelly and Pearson), VDOS kept (Copley 120K), Copley 205K force constants VDOS proposed (msd +21%) |
| Ca_sg225 | tested, not signed off | 2 missing | room temperature cell (a 5.576 to 5.5884), VDOS kept (curve from 7.3meV, msd 6% high), VDOS from the Stassis 1983 force constants proposed (msd -5.6%) |
| Ca_sg229_Calcium-gamma | tested, not signed off | 2 missing | cell of the bcc phase (a 4.38 to 4.480 at 740K, the cited COD entry has a digit error), Debye temperature kept, VDOS from the Heiroth 1986 726K force constants proposed (same msd) |
| Dy2O3_sg206_DysprosiumOxide | tested, not signed off | all in | a 10.63 to 10.6706 (cited COD entry has the cell of another sample), structure of Maslen et al. 1996 (were DFT positions), uij, phase limit 2223K |
| Ho2O3_sg206_HolmiumOxide | tested, not signed off | all in | structure kept, uij, phase limit 2538K |
| Lu2O3_sg206_LutetiumOxide | tested, not signed off | 2 missing | a 10.4786 (1123K data) to 10.393 (298K), DFT positions, uij |
| Tm2O3_sg206_ThuliumOxide | tested, not signed off | all in | DFT positions (refined O 0.03Aa too close to Tm on 8b), uij, phase limit 2657K |
| Y2O3_sg206_Yttrium_Oxide | tested, not signed off | 1 missing | structure of Ferreira et al. 2006 (COD 1513300), uij, VDOS kept |
| SiC-beta_sg216_BetaSiliconCarbide | tested, not signed off | 2 missing | a 4.348 (probably kX) to 4.3596, VDOS kept |
| Sn_sg141 | awaiting decision | 4 missing | cell in Aa (the cited values are in kX), VDOS (see below) |
| Zn_sg194 | parked | 1 missing | own DFPT unstable at qz=c*/2 (U33 1.75-2x measured). Produced file: old VDOS with the uij of Nuss 2010 (300K), msd 5-8% below measured near 300K |
| Y2SiO5_sg15_YSO | tested, not signed off | 4 missing | measured cell (Maksimov et al. 1970, density +4.4%, the old one was an early DFT cell), phonondb positions, uij, VDOS kept |
| KOH_sg4_PotassiumHydroxide | awaiting decision | 3 missing | room temperature cell (Ibers et al. 1960, density 2.315 to 2.118), uij, phase range 227 to 517K, VDOS kept |
| SrF2_sg225_StrontiumFluoride | awaiting decision | 1 missing | header only (melting point, phonondb entry), see the composer item below |
| Y3Al5O12_sg230_YAG | tested, not signed off | 1 missing | uij, phase limit 2213K (melting) |
| MgAl2O4_sg227_MAS | tested, not signed off | 1 missing | uij, incompatible COD entries no longer listed |
| BeF2_sg152_Beryllium_Fluoride | tested, not signed off | all in | uij, phase range 0 to 500K, structure at 100K stated, ambient Ueq of Wright 1988 agree with the VDOS |
| Na4Si3Al3O12Cl_sg218_Sodalite | awaiting decision | 1 missing | VDOS of current phonondb (see below), uij, source given |
| Ba_sg229 | awaiting decision | 1 missing | Debye model 89.6K (measured B, confirmed by the Sears 1991 model within 1%) instead of a calculated VDOS with msd 1.8x |
| B4C_sg166_BoronCarbide | awaiting decision | 2 missing | phonondb VDOS and positions, measured cell, uij (old Debye models: entropy +95%) |
| CaSiO3_sg2_Wollastonite | awaiting decision | all in | VDOS from MP force constants (old: one Debye model, Ca msd 44% low), Ohashi 1984 structure, uij |
| Cu2O_sg224_Cuprite | awaiting decision | 1 missing | MP VDOS with energies below 20 meV raised 15% to fit the entropy (old: msd 1.75-1.88x measured, measured C44 4x the calculated), uij |
| LiH_sg225_LithiumHydride | tested, not signed off | 2 missing | cell of LiH (4.0834, the file had that of LiD), VDOS kept |
| ZnS_sg216_Sphalerite | tested, not signed off | 1 missing | a 5.4093 (Skinner 1961), VDOS kept |
| ZnO_sg186_ZincOxide | tested, not signed off | 2 missing | 293K structure of the cited paper (was 473K), VDOS kept |
| PbF2-beta_sg225_BetaLeadFlouride | tested, not signed off | 1 missing | synthetic cell (5.9397), metastable below 583K, VDOS kept |
| PbO-beta_sg57_Massicot | tested, not signed off | all in | Hill 1985 neutron structure (c 0.5% shorter), uij, phase range |
| ZrO2_sg14_Zirconia | tested, not signed off | 1 missing | Howard 1988 cell and citation, uij, phase range |
| Mg2SiO4_sg62_MagnesiumSilicate | tested, not signed off | 1 missing | Fujino 1981 single crystal structure, uij |
| HfO2_sg14_HafniumOxide | tested, not signed off | all in | Ruh and Corfield 1970 cell, Pathak 2020 neutron and X-ray positions (O1 0.045 Aa from those of Hann 1985), uij, absorption note |
| TiO2_sg136_Rutile | tested, not signed off | 1 missing | uij, phase range 0-2130K, compatible list fixed, VDOS kept (scaled-TA proposal in output/) |
| PbO-alpha_sg129_Litharge | tested, not signed off | 1 missing | Boher 1985 cell (+1.0% volume), uij, phase range to 762K, VDOS kept (phonondb proposal) |
| CaCO3_sg62_Aragonite | tested, not signed off | 1 missing | Pmcn setting of Antao 2009, uij (MP, now on a dense mesh), metastable note, VDOS kept (MP proposal, all curves too soft below 70K by the Staveley 1969 Cp) |
| Li3N_sg191_LithiumNitride | tested, not signed off | 2 missing | header only (phase range, compatible list, dynamics notes, unstable B2g branch real in Kress 1980) |
| TiO2_sg141_Anatase | tested, not signed off | 1 missing | uij (phonondb), phase text (metastable), references fixed, VDOS kept (phonondb proposal) |
| SiO2-alpha_sg154_AlphaQuartz | tested, not signed off | all in | uij (phonondb), phase range 0-847K, compatible list fixed, VDOS kept (old curves fit best) |
| SiO2-beta_sg180_BetaQuartz | tested, not signed off | all in | Kihara 1990 structure at 848K (density +0.9%), measured uij, phase range, VDOS kept (too soft) |
| CaO2H2_sg164_CalciumHydroxide | tested, not signed off | 1 missing | measured uij (one H site, 300K), decomposes at about 790K, title typo, VDOS kept (H msd 5-8x the dynamic part, Ca and O 2.1x, from Ueq at 80 and 300K) |
| MgO2H2_sg164_MagnesiumHydroxide | tested, not signed off | 2 missing | measured uij of all sites (Desgranges 1996, 298K), decomposes at about 540K, references, VDOS kept (dynamic msd from 70/298K data: Mg, O 1.7x, H 2.2-3.0x, phonondb interim gains little) |
| BO3H3_sg2_BoricAcid | tested, not signed off | 1 missing | room temperature structure (Zachariasen 1954 cell, Craven 1966 neutron positions and uij, D as H), density -4.1%. VDOS (DFT at a cell 6.5% smaller) gives 0.45 of the measured msd at 293K (0.8 at 105K), entropy needs energies 3-7% lower |

## Awaiting the maintainer

- `tk_dataprep_incoming` of ncrystal-datalib holds only the temporary CI
  commit until materials are signed off.
- To do later (asked for by the maintainer): review the first header
  line of every data file (the title on the website of ncrystal-datalib)
  for correctness and consistency.
- To do (asked for by the maintainer): Materials Project references for
  the crystalline files without one. For 28 files without a material
  folder, the matching entries are in `materials/<name>/input/
  materialsproject.md` (`ncdataprep mpsearch`): their workers add them.
  Zn (parked): mp-79 matches, to add when it is taken up again. Ba and Rb:
  no bcc entry (see their READMEs).
- Publications obtained by the maintainer in December 2026 are now in the
  READMEs, plots and files of the materials concerned (not signed off).
  To report to the maintainer one material at a time, once all its papers
  are in.
- NCrystal patches to discuss (see `docs/delivery.md`):
  - `080100-composer-no-autogen-header.patch`: the hidden
    `<<disableautotitle>>` option of `NCMATComposer` also drops the
    `# Autogenerated by NCrystal` line (asked for by the maintainer).
  - `080200-test-latticecells-uij.patch`: the independent structure
    factors of NCrystal's latticecells test use the uij of the sites
    (needed by every data file with uij).
  - `080400-tests-fillhkl-uij.patch`: the weak |F|^2 check of fillhkl
    (`test_weakf2`) strips uij (its reference is isotropic). Needed by the
    boric acid and beta-quartz files. Asked upstream to handle uij there
    instead, then this patch goes.
- MgF2: uij shapes from phonondb (used), confirmed by the neutron uij of
  Vidal-Valat et al. 1979. Measured Ueq 18-24% below the msd of the VDOS,
  but the long-wavelength cross section of Barker et al. 2008 is 6% above
  the model at 293K: curves kept.
- LiF, NaF: shell model VDOS fitted to measured dispersion (Dolling 1968,
  Buyers 1967) in `output/`. NaF: fits entropy within 0.7% (file 2-3%
  soft), msd 10-13% lower: adopt? LiF: about as good as the file: keep?
- LiF, NaF: VDOS kept. The current phonondb curves include LO-TO splitting
  (LO up to 80 and 50 meV, the files stop at 76 and 43 meV), with msd 5-12%
  lower. Switch to them? Both are in `output/` for comparison.
- K, Rb: the VDOS curves are too stiff at room temperature. The measured
  entropies (Alcock et al. 1994) give phonon energies 11% (K) and 7% (Rb)
  lower at 298K, and msd 24% and 15% larger. K: Buyers and Cowley 1969
  measure phonons 12% softer at 299K, curve x0.88 in `output/` (or x0.899
  from the entropy). Rb: curve from the 205K force constants of Copley and
  Brockhouse 1973 in `output/`. Adopt?
- Ca_sg229_Calcium-gamma: the phase exists only from 716 to 1115K. Add
  `@TEMPERATURE default 740`, so the file works without a temp parameter?
  (No library file uses that section yet.)
- Ca_sg225: the VDOS is too stiff above 500K (8% at 716K, msd 17% larger),
  noted in the header as for K and Rb. VDOS from measured force constants
  (Stassis 1983, or Heiroth 1986 at 293K) in `output/`: adopt which?
- Ca_sg229_Calcium-gamma: VDOS from the 726K force constants of Heiroth
  1986 (the DOS behind the Debye temperature) in `output/`: adopt, or keep
  the Debye model?
- Al: msd 11% below the measured B (Butt et al. 1988). Propose a curve from
  the 300K force constants of Kresch et al. 2008?
- Ca_sg225: Abdel-Kawi 1972 (EXFOR 30467002), the only cross sections of Ca
  metal, are 17% below the model from 0.1 to 1 eV. Their fit matches the old
  Ca scattering cross section (2.83 b), NCrystal now uses 4.27 b.
- Y2O3: the VDOS of Bose et al. 2011 is kept, but phonondb is 9% softer for
  Y and gives S(298) 99.09 J/(K mol), against 95.95 from the file. The often
  quoted calorimetric 99.08 (not verified) would favour phonondb. Maslen et
  al. 1996 Ueq: Y favours the file (+19% against +30%), O phonondb (+18%
  against +10%). Switch?
- Tm2O3: DFT positions (used), or the refined ones of COD 1520870?
- Lu2O3: DFT positions until the CSD 428012 coordinates of Zeler et al.
  2014 are available.
- Dy2O3: now the positions of Maslen et al. 1996. Its cell
  (10.6706) kept, Antic et al. 1993 give 10.6624.
- C-type oxides: the X-ray Ueq of Maslen et al. 1996 (Y, Dy, Ho) are
  13-22% below the cation msd of the files, while the heat capacities of
  Justice et al. 1969 (Lu2O3 measured, lattice parts for Dy, Ho, Tm) favour
  the file curves (phonondb 13-19% low at 20-25K). uij shapes kept from
  phonondb (Maslen's within 0.04% in Bragg): keep?
- Dy2O3, Ho2O3, Tm2O3: headers note that magnetic scattering is missing
  (Ho, Tm about 25 barn at 25 meV), and Dy2O3, Lu2O3 that 1/v absorption
  fails near resonances.
- Sn: the VDOS of the file (Brovman and Kagan 1966 theory) has phonon
  energies 7.8% below the measured entropy, a new one from the force
  constants of mp-84 3.5% above (msd at 293K 0.0260 against 0.0199, from
  the entropy about 0.022). Use the new one with its uij, or keep the old?
  Not signed off until decided.
- Sn: cold-neutron cross sections (Palevsky, Zhitarev, Knopf) suggest an
  absorption cross section of about 0.55 b instead of 0.626 b.
- NCrystal: `NCMATComposer(file)` drops the uij of the file, and after
  `set_atomsites` fails on a space group with several settings (141:1).
- K, Rb: Joki et al. 1955 (EXFOR 11443003/4), the only cross sections, are
  9% above (K) and 13% below (Rb) the model, so they are left out of the
  validation plots.
- Y2SiO5: VDOS of the file kept. The current phonondb curves (PBEsol)
  have the same shape but give 20-25% smaller msd at 293K. No measurements
  to decide. Both are in `output/`.
- KOH: H ordered as in the file (P2_1, after Ibers et al.), or disordered
  over two positions (P2_1/m, as later studies find)? The latter changes
  Bragg by about 8% and needs a rename to KOH_sg11 (with an alias).
- KOH: DFT positions in the measured cell give O-O 3.06 Aa (measured
  3.33-3.35). Measured positions are wanted (PAPERS_WANTED.md).
- KOH: VDOS of the file kept: too soft below 50K, within 8% of the
  measured Cp from 50 to 140K, 26% low at 298K (OH reorientation). The
  phonondb curves are stiffer (msd 26% smaller) and no better overall.
- Sodalite: the old VDOS curves start at 4.5 meV and give msd at 293K
  1.20-1.38x those of the current phonondb curves, which match measured
  Al, Si and O displacements (Antao 2008, Hassan 2004). Na and Cl lie
  between the two. The file uses the phonondb curves. Accept? Not signed off until
  decided.
- BeF2: resolved. The ambient neutron Ueq of Wright et al. 1988 agree with
  the VDOS (13% and 5%), so the X-ray uij at 100K are too large. Keep the
  100K cell (Wright's ambient cell is 0.13-0.17% smaller, calibration)?
- NCrystal: `NCMATComposer` writes the VDOS egrid with 15 significant
  digits (e.g. 0.048248391717791404 becomes 0.048248391717791). Files whose
  data is otherwise unchanged then differ from 4.4.6 in refnc4d4 and must be
  excluded, losing that check. A patch to write round-trip precision
  (shortest repr) would keep them identical. Make it (080300)? SrF2 waits.
- Ba, B4C, CaSiO3, Cu2O: dynamics replaced (see rows above and each
  README). The old curves with the new structures are in `output/`. Cu2O
  uses an empirical scaling of the calculation: or the unscaled MP curves
  (in `output/`, msd larger)?
- LiH: VDOS kept (good Cv, entropy and 20K INS moments), but its H msd at
  293K is 16-21% above diffraction (noise below 10 meV). phonondb agrees
  with that msd but not with Cv. Variant in `output/`.
- ZnO: VDOS 4.4% soft by entropy, Zn msd 28-33% above X-ray values. Kept
  until the neutron ADPs (PAPERS_WANTED.md) can be read.
- ZrO2, Mg2SiO4: VDOS kept, but the current phonondb curves fit the measured
  entropy better (1.3% against 3.6%, and 1.1% against 2.7%). In `output/`.
- Rutile: scaled-TA VDOS (Ti msd 0.0060, measured 0.0061) or unscaled
  phonondb (0.0119)? Old curves give 0.0166. MD at 300K with a universal
  machine-learned potential (MACE-MP-0b3, about 4 h) gets the TA band and
  Ti msd without a fit, but its optical modes are 4% soft: a candidate,
  not proposed. Its tools are pip installed (`build/tools/mlip`), not yet
  pinned in `tools.yml`: adopt?
- PbO-alpha: unscaled phonondb VDOS? Aragonite: MP VDOS? All aragonite
  curves are too soft below about 5 meV (Cv 40-63% above the measured Cp of
  Staveley and Linford 1969 at 30K): also a low-energy scaling fitted to it?
- Li3N: old curves kept, no uij (phonondb unstable), mp-2251 dropped.
- Anatase: phonondb VDOS (msd Ti 0.0055, O 0.0075 against Ueq 0.0058,
  0.0072, entropy within 3.4%)? Old curves too soft (+3 to +7% by entropy).
- Beta-quartz: alpha-quartz phonondb curves (entropy within 0.4%, msd
  below the large anharmonic Ueq), old curves (entropy +8%, O msd 1.9x
  Ueq), or wait for MD?
- Ca(OH)2, Mg(OH)2: measured Ueq at two temperatures give the dynamic
  msd: old curves give H 5-8x (Ca(OH)2) and 2.2-3.0x (Mg(OH)2), metal and
  O 1.7-2.1x. All phonon calculations unstable. The Mg(OH)2 phonondb
  curves gain little for H, so the old ones are kept. Mg(OH)2: Catti cell
  and positions with the uij of Desgranges 1996: accept the mix? Both need
  a stable calculation or INS data.
- HfO2: positions now from Pathak et al. 2020 (neutron and synchrotron).
  Their cell is 0.2% smaller in volume than those of Ruh, Hann and Adams.
  Ruh's kept: switch?
- Zn: take the produced file (old VDOS with the measured uij of Nuss
  2010, unpark), or scale the curves by 0.97 (JANAF entropy, msd 5-8% low)?
- Boric acid: phase range to 444K (melting) or to about 373K (dehydration,
  Lonappan 1955)? COD 9014010 and 7134159 dropped from the compatible list
  (Bragg 11-12% off).
- Cu2O: the measured C44 (10.9 GPa) is 4x the calculated, supporting the
  low-energy scaling. Tool changes would allow digitising the coloured INS
  figures (Saunders 2022).
- Tools: shared helpers for Born-von Karman VDOS (`bvk.py`, 5 copies), the
  rock salt shell model (2 copies), elastic constants, and two-temperature
  msd fits belong in `devel/pypath/ncdataprep/`. `digitise` should take
  non-JPEG images and a target colour. The entropy panel of
  `compare.plot_thermo` is only valid at high temperature.
- Proposals for ncrystal-datalib (in `proposals/`): heat capacity plots
  and VDOS comparison plots.
