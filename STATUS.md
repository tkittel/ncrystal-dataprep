# Status

The state of the materials, and what awaits the maintainer.

## Materials

| Material | State | Notes |
|---|---|---|
| MgD2_sg136_MagnesiumDeuteride | delivered | cell corrected, uij added |
| Al_sg225 | delivered | VDOS kept (own DFPT agrees, msd +3%), header updated; heat capacity and VDOS validation data, more EXFOR data in the validation plots |
| MgF2_sg136_MagnesiumFlouride | delivered | c corrected (two digits swapped in the cited COD entry), uij from phonondb, VDOS kept |
| LiF_sg225_LithiumFlouride | delivered | a corrected (4.0173 to 4.0269, the cited COD entry is apparently in kX), VDOS kept |
| NaF_sg225_SodiumFlouride | delivered | a corrected (4.62 to 4.634, the cited COD entry is apparently in kX), VDOS kept |
| K_sg229 | delivered | room temperature cell (a 5.247 to 5.328), VDOS kept |
| Rb_sg229 | delivered | room temperature cell (a 5.605 to 5.700), VDOS kept |
| Ca_sg225 | delivered | room temperature cell (a 5.576 to 5.5884), VDOS kept |
| Ca_sg229_Calcium-gamma | delivered | cell of the bcc phase (a 4.38 to 4.480 at 740K, the cited COD entry has a digit error), Debye temperature kept |
| Dy2O3_sg206_DysprosiumOxide | delivered | a 10.63 to 10.6706 (cited COD entry has the cell of another sample), DFT positions, uij, phase limit 2223K |
| Ho2O3_sg206_HolmiumOxide | delivered | structure kept, uij, phase limit 2538K |
| Lu2O3_sg206_LutetiumOxide | delivered | a 10.4786 (1123K data) to 10.393 (298K), DFT positions, uij |
| Tm2O3_sg206_ThuliumOxide | delivered | DFT positions (refined O 0.03Aa too close to Tm on 8b), uij, phase limit 2657K |
| Y2O3_sg206_Yttrium_Oxide | delivered | structure of Ferreira et al. 2006 (COD 1513300), uij, VDOS kept |
| SiC-beta_sg216_BetaSiliconCarbide | delivered | a 4.348 (probably kX) to 4.3596, VDOS kept |
| Sn_sg141 | awaiting decision | cell in Aa (the cited values are in kX), VDOS (see below) |
| Zn_sg194 | parked | own DFPT (about 16 h on 4 cores) unstable at qz=c*/2: no usable curves |
| Y2SiO5_sg15_YSO | delivered | measured cell (Maksimov et al. 1970, density +4.4%, the old one was an early DFT cell), phonondb positions, uij, VDOS kept |
| KOH_sg4_PotassiumHydroxide | awaiting decision | room temperature cell (Ibers et al. 1960, density 2.315 to 2.118), uij, phase range 227 to 517K, VDOS kept |
| SrF2_sg225_StrontiumFluoride | awaiting decision | header only (melting point, phonondb entry), see the composer item below |
| Y3Al5O12_sg230_YAG | delivered | uij, phase limit 2213K (melting) |
| MgAl2O4_sg227_MAS | delivered | uij, incompatible COD entries no longer listed |
| BeF2_sg152_Beryllium_Fluoride | delivered | uij, phase range 0 to 500K, structure at 100K stated |
| Na4Si3Al3O12Cl_sg218_Sodalite | awaiting decision | VDOS of current phonondb (see below), uij, source given |
| Ba_sg229 | awaiting decision | Debye model 89.6K (measured B) instead of a calculated VDOS with msd 1.8x |
| B4C_sg166_BoronCarbide | awaiting decision | phonondb VDOS and positions, measured cell, uij (old Debye models: entropy +95%) |
| CaSiO3_sg2_Wollastonite | awaiting decision | VDOS from MP force constants (old: one Debye model, Ca msd 44% low), Ohashi 1984 structure, uij |
| Cu2O_sg224_Cuprite | awaiting decision | MP VDOS with energies below 20 meV raised 15% to fit the entropy (old: msd 1.75-1.88x measured), uij |
| LiH_sg225_LithiumHydride | delivered | cell of LiH (4.0834, the file had that of LiD), VDOS kept |
| ZnS_sg216_Sphalerite | delivered | a 5.4093 (Skinner 1961), VDOS kept |
| ZnO_sg186_ZincOxide | delivered | 293K structure of the cited paper (was 473K), VDOS kept |
| PbF2-beta_sg225_BetaLeadFlouride | delivered | synthetic cell (5.9397), metastable below 583K, VDOS kept |
| PbO-beta_sg57_Massicot | delivered | Hill 1985 neutron structure (c 0.5% shorter), uij, phase range |
| ZrO2_sg14_Zirconia | delivered | Howard 1988 cell and citation, uij, phase range |
| Mg2SiO4_sg62_MagnesiumSilicate | delivered | Fujino 1981 single crystal structure, uij |
| HfO2_sg14_HafniumOxide | delivered | Ruh and Corfield 1970 cell, Hann 1985 positions, uij, absorption note |
| TiO2_sg136_Rutile | delivered | uij, phase range 0-2130K, compatible list fixed, VDOS kept (scaled-TA proposal in output/) |
| PbO-alpha_sg129_Litharge | delivered | Boher 1985 cell (+1.0% volume), uij, phase range to 762K, VDOS kept (phonondb proposal) |
| CaCO3_sg62_Aragonite | delivered | Pmcn setting of Antao 2009, uij (MP), metastable note, VDOS kept (MP proposal) |
| Li3N_sg191_LithiumNitride | delivered | header only (phase range, compatible list, dynamics notes) |
| TiO2_sg141_Anatase | delivered | uij (phonondb), phase text (metastable), references fixed, VDOS kept (phonondb proposal) |
| SiO2-alpha_sg154_AlphaQuartz | delivered | uij (phonondb), phase range 0-847K, compatible list fixed, VDOS kept (old curves fit best) |
| SiO2-beta_sg180_BetaQuartz | delivered | Kihara 1990 structure at 848K (density +0.9%), measured uij, phase range, VDOS kept (too soft) |
| CaO2H2_sg164_CalciumHydroxide | delivered | measured uij, decomposes at about 790K, title typo, VDOS kept (H msd 4.8x measured) |
| MgO2H2_sg164_MagnesiumHydroxide | delivered | measured uij of H, decomposes at about 540K, references, VDOS kept (phonondb interim option) |
| BO3H3_sg2_BoricAcid | parked | cell is from 105 K data, about 4% denser than at room temperature: needs papers. VDOS needs DFT with vdW on a large machine |

## Awaiting the maintainer

- To do later (asked for by the maintainer): review the first header
  line of every data file (the title on the website of ncrystal-datalib)
  for correctness and consistency.
- Publications obtained by the maintainer in December 2026 settled many
  rows of `PAPERS_WANTED.md` (removed there). What they show per material
  still has to go into the material READMEs and decisions, one material
  at a time with the maintainer.
- NCrystal patches to discuss (see `docs/delivery.md`):
  - `080100-composer-no-autogen-header.patch`: the hidden
    `<<disableautotitle>>` option of `NCMATComposer` also drops the
    `# Autogenerated by NCrystal` line (asked for by the maintainer).
  - `080200-test-latticecells-uij.patch`: the independent structure
    factors of NCrystal's latticecells test use the uij of the sites
    (needed by every data file with uij).
  - `080400-tests-fillhkl-sablegacy-uij.patch`: the weak |F|^2 check of
    fillhkl strips uij (its reference is isotropic), and sablegacy takes
    the 4.4.6 CaO2H2 file for its legacy error (legacy vdoslux refuses
    uij). Needed by the beta-quartz and Ca(OH)2 files.
- MgF2: uij shapes from phonondb (used) or the X-ray uij of COD 9007534
  (35-40% larger, less anisotropic).
- LiF, NaF: VDOS kept. The current phonondb curves include LO-TO splitting
  (LO up to 80 and 50 meV, the files stop at 76 and 43 meV), with msd 5-12%
  lower. Switch to them? Both are in `output/` for comparison.
- K, Rb: the VDOS curves are too stiff at room temperature. The measured
  entropies (Alcock et al. 1994) give phonon energies 11% (K) and 7% (Rb)
  lower at 298K, and msd 24% and 15% larger. Keep, scale the curves to the
  entropy at 293K, or new curves (papers wanted)?
- Ca_sg229_Calcium-gamma: the phase exists only from 716 to 1115K. Add
  `@TEMPERATURE default 740`, so the file works without a temp parameter?
  (No library file uses that section yet.)
- Ca_sg225: the VDOS is too stiff above 500K (8% at 716K, msd 17% larger),
  noted in the header as for K and Rb.
- Ca_sg225: Abdel-Kawi 1972 (EXFOR 30467002), the only cross sections of Ca
  metal, are 17% below the model from 0.1 to 1 eV. Their fit matches the old
  Ca scattering cross section (2.83 b), NCrystal now uses 4.27 b.
- Y2O3: the VDOS of Bose et al. 2011 is kept, but phonondb is 9% softer for
  Y and gives S(298) 99.09 J/(K mol), against 95.95 from the file. The often
  quoted calorimetric 99.08 (not verified) would favour phonondb. Switch?
- Tm2O3: DFT positions (used), or the refined ones of COD 1520870?
- Dy2O3, Lu2O3: DFT positions until the refined ones (Maslen et al. 1996,
  Zeler et al. 2014) are available.
- Dy2O3, Ho2O3, Tm2O3: headers note that magnetic scattering is missing
  (Ho, Tm about 25 barn at 25 meV), and Dy2O3, Lu2O3 that 1/v absorption
  fails near resonances.
- Sn: the VDOS of the file (Brovman and Kagan 1966 theory) has phonon
  energies 7.8% below the measured entropy, a new one from the force
  constants of mp-84 3.5% above (msd at 293K 0.0260 against 0.0199, from
  the entropy about 0.022). Use the new one with its uij, or keep the old?
  Not delivered until decided.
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
  Al, Si and O displacements (Antao 2008, Hassan 2004; Na, Cl between).
  The file uses the phonondb curves. Accept? Not delivered until decided.
- BeF2: measured displacements at 100K are 2.7-2.8x those of the VDOS,
  while Cv agrees with JANAF within 3%. Static disorder? VDOS kept.
- NCrystal: `NCMATComposer` writes the VDOS egrid with 15 significant
  digits (e.g. 0.048248391717791404 becomes 0.048248391717791). Files whose
  data is otherwise unchanged then differ from 4.4.6 in refnc4d4 and must be
  excluded, losing that check. A patch to write round-trip precision
  (shortest repr) would keep them identical. Make it (080300)? SrF2 waits.
- Ba, B4C, CaSiO3, Cu2O: dynamics replaced (see rows above and each
  README); the old curves with the new structures are in `output/`. Cu2O
  uses an empirical scaling of the calculation: or the unscaled MP curves
  (in `output/`, msd larger)?
- LiH: VDOS kept (good Cv, entropy and 20K INS moments), but its H msd at
  293K is 16-21% above diffraction (noise below 10 meV); phonondb agrees
  with that msd but not with Cv. Variant in `output/`.
- ZnO: VDOS 4.4% soft by entropy, Zn msd 28-33% above X-ray values; kept
  until the neutron ADPs (PAPERS_WANTED.md) can be read.
- ZrO2, Mg2SiO4: VDOS kept; the current phonondb curves fit the measured
  entropy better (1.3% against 3.6%, and 1.1% against 2.7%). In `output/`.
- Rutile: scaled-TA VDOS (Ti msd 0.0060, measured 0.0061) or unscaled
  phonondb (0.0119)? Old curves give 0.0166. MD at 300K with a universal
  machine-learned potential (MACE-MP-0b3, about 4 h) gets the TA band and
  Ti msd without a fit, but its optical modes are 4% soft: a candidate,
  not proposed. Its tools are pip installed (`build/tools/mlip`), not yet
  pinned in `tools.yml`: adopt?
- PbO-alpha: unscaled phonondb VDOS? Aragonite: MP VDOS?
- Li3N: old curves kept, no uij (phonondb unstable), mp-2251 dropped.
- Anatase: phonondb VDOS (msd Ti 0.0055, O 0.0075 against Ueq 0.0058,
  0.0072, entropy within 3.4%)? Old curves too soft (+3 to +7% by entropy).
- Beta-quartz: alpha-quartz phonondb curves (entropy within 0.4%, msd
  below the large anharmonic Ueq), old curves (entropy +8%, O msd 1.9x
  Ueq), or wait for MD?
- Ca(OH)2, Mg(OH)2: old H msd 4.8x and 1.7-2x measured. All phonon
  calculations unstable. Mg(OH)2 phonondb curves better on every check
  (interim option)? Both need a stable calculation or INS data.
- HfO2: measured positions of Hann 1985 kept rather than DFT (DFT is
  offset the same way for ZrO2 against neutron data).
- tk_volatile is removing the embedded dcutoff of 7 stdlib files (CaSiO3,
  HfO2, Lu2SiO5, Mg2SiO4, Y2SiO5, ZrF4-beta, ZrO2). Ours no longer have it.
  Once that lands: move the NCrystal base to it, rerun nctest, redeliver.
- Proposals for ncrystal-datalib (in `proposals/`): heat capacity plots
  and VDOS comparison plots.
