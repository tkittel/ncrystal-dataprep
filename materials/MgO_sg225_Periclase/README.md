# MgO_sg225_Periclase

## Summary

- MgO is used as a filter for cold neutrons (below the Bragg cut-off at
  0.486 nm), where the total cross section is set by the low energy
  phonons. The VDOS of NCrystal 4.4.6 is too soft there.
- **Header updated** in `results/MgO_sg225_Periclase.ncmat`: title with
  crystal system and space group, phase range (0 to 3105K), structure
  reference with title and journal (Hazen 1976, COD 9000490, which is AMCSD
  0000501), COD 9005513 and 9007058 added to the compatible entries, OCLIMAX
  reference without Kolesnikov (not an author) and with its DOI, phonondb
  address replaced by its entry in the NIMS Materials Data Repository (the
  Kyoto address is dead), the heat capacity and msd of the VDOS against
  measurements, measured msd. O written at 1/2,1/2,1/2 as in the CIF
  (0,0,1/2 is the same orbit). **VDOS curves unchanged** (calculated by
  K. Ramic with Phonopy and OCLIMAX from phonondb input files of
  2018-04-17, without the non-analytic term): Cv/Cp-1 against Barron et
  al. +137% at 20K, +43% at 50K, +12.9% at 100K, msd at 293K 0.00488 (Mg)
  and 0.00487 Aa^2 (O), 22% and 11% above the mean of four diffraction
  measurements. Title "Magnesium oxide" (NCrystal 4.4.6: "Magnesium
  Oxide").
- **Proposed** (`output/MgO_sg225_Periclase.ncmat`): VDOS of the breathing
  shell model D of Sangster, Peckham and Saunderson (1970), calculated on
  a 120^3 mesh. Its parameters follow from the measured elastic and
  dielectric constants and the infrared dispersion frequency, except two
  fitted to the phonons measured by neutrons (Peckham 1967 and the LO
  phonons of Sangster et al., their Table 2, N = 2). It gives the
  sound velocities of the elastic constants it was fitted to (Table 4 of
  Sangster et al.) within 0.1%, those of the ultrasonic measurement of
  Yoneda 1990 within 1.4%, the LO
  frequencies of Sangster et al. within 0.9 THz (rms 0.43), Cv/Cp-1
  against the measured Cp of Barron et al. (1959) of +4.3% at 10K, +4.2%
  at 20K, +2.7% at 50K, +2.1% at 100K and -0.7% at 270K (the excess of
  room temperature phonons, see Choice), -1.0% against NIST-JANAF at
  298.15K, S(298.15K) +0.5%, msd at 293K Mg 0.00381 and O 0.00412 Aa^2
  (-5% and -6% against the mean of four diffraction measurements, ratio
  O/Mg 1.08 against 1.05 to 1.16 measured).
- **No candidate passes all checks**: every one has Cv above the measured
  Cp of Barron et al. (accuracy 0.2% above 20K) somewhere below 130K.
  Shell model D is proposed as the best compromise, but shell model G is
  as good or better on most checks (see Choice). The two differ by 1.0%
  in the cross section below the Bragg cut-off at 293K and by 0.1% at
  77K.
- **Shell model G** of Sangster et al. (all nine parameters fitted to the
  measured phonons, none to the elastic and dielectric constants,
  `output/MgO_sg225_Periclase_shellG.ncmat`, extra file, on the same 120^3
  mesh as D):
  Cv/Cp-1 against Barron et al. +0.3% at 10K, +0.6% at 20K, +1.5% at
  50K, +1.1% at 100K, -1.1% at 270K, S(298.15K) -0.1%, LO within 0.66 THz
  (rms 0.31), sound velocities of Yoneda 1990 within 1.3%, msd Mg 0.00386,
  O 0.00395 Aa^2 (-4% and -10% against the mean, ratio 1.02). Its static
  and high frequency dielectric constants are 21% and 20% below the
  measured ones (Table 4 of Sangster et al.).
- Total cross section below the Bragg cut-off at 293K, against NCrystal
  4.4.6: -5.9% at 0.5 nm, -4.1% at 1 nm. At 77K -2.0% and -1.2%. The
  other candidates give nearly the same (Materials Project -6.1%,
  phonondb -4.5%, shell model G -6.9% at 0.5 nm and 293K). No
  measurement below the Bragg cut-off is in EXFOR. Thiyagarajan, Crawford
  and Mildner (J. Appl. Cryst. 31 (1998) 841) measured a single crystal
  filter at 77 and 300K (not held, asked for in `open.json`). Their fit at
  77K, quoted by Barker et al. (2008), is 5 to 17% above all candidates
  from 0.5 to 1.4 nm (`xs_cold.svg`), where the candidates differ by 2.1%
  at most. At 300K they differ by up to 6.9%, and the ratio of the cross
  sections at 293 and 77K (0.5 nm), which cancels a constant excess such
  as absorption by impurities, is 2.41 for NCrystal 4.4.6, 2.31 for shell
  model D and the Materials Project, 2.34 for phonondb and 2.29 for shell
  model G: the 300K data would test the choice against NCrystal 4.4.6.
- **Materials Project** (mp-1265, pheasy, with Born charges,
  `output/..._mp.ncmat`, extra file): Cv/Cp-1 +4.2% at 20K, +5.4% at 50K,
  +3.4% at 100K, msd Mg 0.00394, O 0.00398 (ratio 1.01), C44 shear waves
  3.4% slow, LO within 1.2 THz of the measured ones.
- **phonondb** (mp-1265, PBEsol, with Born charges,
  `output/..._phonondb.ncmat`, extra file): the same force constants as
  the curves of NCrystal 4.4.6, but without their OCLIMAX artefacts.
  Cv/Cp-1 +12.4% at 20K, +14.1% at 50K, +7.8% at 100K, S(298.15K) +3.4%, msd 0.00409 and 0.00408 (ratio 1.00),
  C44 shear waves 4.5% slow.
- Validation for ncrystal-datalib written (total_xs, heat_capacity,
  entropy, msd of Mg and O, vdos without data, dispersion).
- The measured heat capacity of Barron, Berg and Morrison (1959), 9.8 to
  270K, rules out the curves of NCrystal 4.4.6 and phonondb. Shell model D
  is 2.9% or less above the measured Cv from 40 to 270K (+2.7% at 50K,
  Materials Project +5.4%, phonondb +14.1%, shell model G +1.5%), and 4%
  above it below 30K like the Materials Project, about the excess expected
  of room temperature phonons (see Choice), where G is 0.3 to 1.2%
  above.

## Review of the existing file

- Title "Periclase (MgO)" without crystal system and space group, no phase
  range.
- Structure "converted from the cif file of the entry 0000501 in the
  AMCSD" without an address, Hazen reference without title. COD 9000490 is
  the same entry (AMCSD 0000501, 24C, a=4.211 Aa), cited with title
  and journal. The publication has no DOI.
- Compatible entries COD 1011117 (Wyckoff 1925, 4.211 Aa), COD 9000493
  (Hazen, 300C, 4.225 Aa) and mp-1265 are kept. COD 9005513 (Boiocchi et
  al. 2001, 4.2113) and 9007058 (Merli et al. 2002, 4.2122) added. Bragg
  cross sections (0.05 to 0.6 nm) of all of them agree within 0.07% with
  the file, apart from Hazen at 300C (1.3%, thermal expansion), Hazen at
  77K (0.9%) and mp-1265 (1.9%, cell 0.4% small). COD 9006456 (Dubrovinsky
  and Saxena 1997, 298K, 4.2110) and 1000053 (Sasaki et al. 1979, 4.217)
  were fetched and agree as well (not added to the list).
- Reference [3] (OCLIMAX) lists Kolesnikov as an author: Crossref for
  doi:10.1021/acs.jctc.0c00569 gives Cheng and Ramirez-Cuesta only.
- Reference [2] (phonondb, Kyoto address) is dead. phonondb is in the
  NIMS Materials Data Repository (entry
  ff262e33-6acb-4d33-b084-7764a54eca35).
- O given at 0,0,1/2 instead of the 1/2,1/2,1/2 of the CIF (same 4b
  orbit, no physical change).
- VDOS: the same force constants as phonondb mp-1265, but processed by
  OCLIMAX without the non-analytic term (no LO-TO splitting, top of the
  spectrum 76 instead of 86 meV) and with spurious density at low energies
  (peaks near 2.3 and 4.5 meV, 10 to 25% excess from 8 to 30 meV). So it is
  too soft: Cv exceeds the measured Cp by 137% at 20K, 43% at 50K, 12.9%
  at 100K and 3.5% at 200K (Barron et al., Table 2),
  S(298.15K) +6.1%, S(100K) +25%, msd at 293K 0.00488 (Mg) and 0.00487 Aa^2
  (O), 22% and 11% above the mean of the diffraction measurements.

## Sources

- Structure: Hazen, Am. Mineral. 61 (1976) 266, COD 9000490 (24C).
- Phonons, calculated: phonondb mp-1265 (PBEsol, Born charges, A. Togo,
  NIMS MDR, CC-BY-4.0), force constants of the Materials Project mp-1265
  (pheasy, with Born charges).
- Phonons, shell models: M. J. L. Sangster, G. Peckham, D. H. Saunderson,
  J. Phys. C 3 (1970) 1026, doi:10.1088/0022-3719/3/5/017. Table 1 (LO
  frequencies measured by neutrons, with those of models A to G), Table 3
  (parameters of models A to G), Table 4 (elastic and dielectric constants,
  measured and of models F and G), transcribed into
  `input/sangster1970_table{1,3,4}.csv` and checked against the page.
- Heat capacity: T. H. K. Barron, W. T. Berg, J. A. Morrison, Proc. R.
  Soc. A 250 (1959) 70, doi:10.1098/rspa.1959.0051, adiabatic calorimetry
  on a single crystal. Appendix (all 125 measured points, 9.8 to 270K) and
  Table 2 (Cp and Cp-Cv at rounded temperatures), transcribed into
  `input/barron1959_appendix.csv` and `input/barron1959_table2.csv` and
  checked against the page. The scatter at 12.898 and 15.696K is as
  printed. The paper gives the Debye temperature at 0K as 946(4)K from Cp
  (Table 3: a = 1.096e-6 cal/(K^4 mol)), and 949K from the elastic
  constants at 0K of Durand (1936), and Cp-Cv 0.077 cal/(K mol) (0.9%) at
  270K.
- Heat capacity: E. Gmelin, Z. Naturforsch. A 24 (1969) 1794,
  doi:10.1515/zna-1969-1120, adiabatic calorimetry on sintered powder
  (1.3038 mol, impurities below 1000 ppm, Table 3) from 1.2 to 340K.
  Smoothed Cp from 4 to 320K in the table printed on p. 1799 (called
  Table 4 in the text, the captions of Tables 4 and 5 are interchanged on
  the page), uncertainty of the smoothed curve below 0.8% (Table 2),
  Debye temperature at 0K 945(1)K from 1.2 to 4.2K (p. 1797). In
  `input/gmelin1969_cp.csv` and `input/gmelin1969_text.csv` (two
  independent transcriptions, the MgO column checked against the page).
  Left out: 150K (printed 1820, 18200 meant), 180 and 210K (steps of
  1360, 2020, 1340 and of 330, 2320 in a smooth curve), the second of the
  two rows of 6K, and 5K (no value printed). Two inconsistencies of the
  paper: from 80 to 100K the table is 5 to 7% above the measured points of
  Barron et al. (+6.1% at 100K against their Table 2), while the text (p.
  1799) says Barron's values are lower by at most 3% near 100K. And the
  entropy printed for 273.15K, 27.2(1) J/(K mol) (27.19 in the abstract),
  is that of the table integrated to 298.15K (27.21, computed here), not
  to 273.15K (24.05). The same holds for CaO (38.3).
- Heat capacity and entropy: NIST-JANAF table Mg-008. Per its text, Cp
  below 270K is from Barron et al. The table gives Cp at 100, 200, 250
  and 298.15K below room temperature.
- msd, measured at room temperature on single crystals:
  - J. M. Zuo, M. O'Keeffe, P. Rez, J. C. H. Spence, Phys. Rev. Lett. 78
    (1997) 4777, doi:10.1103/PhysRevLett.78.4777: B 0.305(2) (Mg) and
    0.340(3) Aa^2 (O), text of p. 4777 (convergent beam electron
    diffraction with the X-ray structure factors of Lawrence 1973). Table
    II gives 0.306 and 0.340.
  - V. G. Tsirelson et al., Acta Cryst. B 54 (1998) 8,
    doi:10.1107/S0108768197008963: X-ray U 0.0040(1) and 0.0042(1) Aa^2
    (Table 2, kappa model, Table 1 the same with larger errors), electron
    diffraction 0.0042(2) and 0.0044(2) (p. 11).
  - S. Sasaki, K. Fujino, Y. Takeuchi, Proc. Japan Acad. B 55 (1979) 43,
    doi:10.2183/pjab.55.43: B 0.312(7) and 0.362(8) Aa^2 at 23.5C, X-ray,
    no correction for thermal diffuse scattering.
  - COD 9005513 (Boiocchi et al., Eur. J. Mineral. 13 (2001) 871) and COD
    9007058 (Merli et al., Phys. Chem. Miner. 29 (2002) 455): Uiso
    0.00443/0.00456 and 0.00410/0.00370, without temperature and
    uncertainties. Publications not checked. Extra data in the validation.
  - Used only as quoted by Tsirelson et al. (p. 13): Lawrence (1973) X-ray
    0.0038(1)/0.0043(1), and the lattice dynamics of Gupta and Haridasan
    0.0038/0.0042. No entries in `open.json`.
  - N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
    doi:10.1107/S0108767392006974: recommended B at 293K, Mg 0.37(1) and
    O 0.33(1) Aa^2 (Table 1, row MgO, `input/butt1993_table1_mgo.csv`),
    means weighted by 1/sigma^2 of ten studies from 1964 to 1988 (Baldwin
    and Tompson, Beg, Burley, Chopelas and Nicol, Lawrence, Raccah and
    Arnott, Sabine et al., Sanger, Sangster et al., Vidal-Valat et al.),
    with and without correction for thermal diffuse scattering. Extra data
    in the validation, not in the mean.
  - Hazen (1976), COD 9000490 to 9000501, 77 to 1315K: not used. At 77K
    (COD 9000500) Uiso of Mg is 0.00127 Aa^2, below the zero-point msd of
    every calculation (0.00214 or more), and another mount at 23C (COD
    9000501) gives 0.0055/0.0071, against 0.0040/0.0044 of the measurements
    listed first.
- Total cross sections in EXFOR: 13761005 (Harvey and Smith 1977, ORELA,
  single crystal, per MgO), 13761004 (another crystal, same work, about
  3.40 b per atom at 1 to 50 eV, 5% below the free atom value and not
  consistent with 13761005: left out), 11026035 (Rayburn and Wollan 1965,
  7.8(2) b per MgO at 1.44 eV, 8.8% above the curves, form of the sample
  not stated in EXFOR). The same work (EXFOR 11026, Nucl. Phys. 61 (1965)
  381, measured in 1952) gives, against the NCrystal 4.4.6 files at 293K
  and 1.44 eV, Al2O3 15.1 b (+7.2%), Si 2.22 b (+8.7%), SiO2 9.4 b
  (-1.4%), Mg 3.35 b (-2.3%), Al 1.45 b (+1.7%) and Fe 11.69 b (+1.3%),
  with uncertainties of 1 to 3%, so its values scatter by -2 to +9%
  beyond them, and its O value of 4.0(2) b comes from the pairs Mg/MgO,
  Al/Al2O3, Si/SiO2 and Fe/Fe2O3. The single crystal of Harvey and Smith
  agrees with the curves within 0.4% from 1 to 10 eV. Water taken up by
  the MgO sample would also raise the value: 0.03 H per MgO adds 9%.
  These comparisons were made once with the NCrystal 4.4.6 files and
  `ncdataprep exfor`, not by the scripts. No MgO measurement below the
  Bragg cut-off is in EXFOR (searched MGO, MG-O, 12-MG-OXI, 12-MG-CMP,
  PERICLASE). EXFOR 21660021, named in the triage as a probable MgO value at
  0.51 meV, is magnesium metal: Koester, Knopf and Waschkowski, Z. Phys. A
  292 (1979) 95, Table 4, row Mg (Debye temperature 330K). It was dropped.
- P. Thiyagarajan, R. K. Crawford, D. F. R. Mildner, J. Appl. Cryst. 31
  (1998) 841, https://doi.org/10.1107/S0021889898005858: transmission of
  a single crystal MgO filter at 77 and 300K on a pulsed source. Not held
  and closed access (no free copy found), so asked for in `open.json`: its
  300K data would test NCrystal 4.4.6 against the other candidates (see
  below). Barker, Mildner, Rodriguez and Thiyagarajan, J. Appl.
  Cryst. 41 (2008) 1003, https://doi.org/10.1107/S0021889808032858 (free
  copy at https://www.ncnr.nist.gov/programs/sans/pdf/publications/0747.pdf),
  quote its fit at 77K in their Table 3 (Freund model, A = 2.62(24) 1/(m
  nm), Sigma_fa = 38.4(2) 1/m, B = 1.3(1)e-3 nm^2, D = 0) with N = 5.357
  MgO per b m and the absorption part of A, 1.88(9), in Table 2
  (`input/barker2008_table3.csv`). They note that A is 40% above
  absorption and suggest impurities (0.001 at% of B would do). The fit
  is 7% (0.5 nm) to 17% (1.4 nm) above shell model D without Bragg
  scattering at 77K, and 5 to 16% above the curves of NCrystal 4.4.6,
  the excess growing with the wavelength like absorption. The candidates
  differ from each other by 2.1% at most there at 77K, and by 6.9% at
  293K (NCrystal 4.4.6 against the others), so only the 300K data can
  test that difference. The ratio of the cross sections at 293 and 77K at
  0.5 nm, free of a constant excess such as absorption by impurities, is
  2.41 (NCrystal 4.4.6), 2.31 (shell model D and the Materials Project),
  2.34 (phonondb) and 2.29 (shell model G), 4% between NCrystal 4.4.6 and
  shell model D. The wavelength range of the measurement is not
  given by Barker et al. The fit is not a measurement, so it is in the
  README plot `xs_cold.svg` and the comment of the total cross sections,
  not in the validation plots.
- G. Peckham, Proc. Phys. Soc. 90 (1967) 657,
  https://doi.org/10.1088/0370-1328/90/3/312: the measured dispersion of the
  acoustic and transverse optical branches, two parameters of model D
  being fitted to it and to the LO phonons. Not held. Sangster et al. show
  some of these points only in their Fig. 2 ("certain measured points are
  omitted"), as symbols on a scanned figure, which `fetch.digitised`
  (curves only) can not read. So the dispersion plot shows the LO phonons
  of Table 1 and the sound velocities of the measured elastic constants
  only. Not asked for: Table 3 of Sangster et al. already gives the fit
  of each model to all the neutron data, those of Peckham included
  (residual error 0.200e-2 for model D, 0.110e-2 for model G, which is
  fitted to them with nine parameters). The measured transverse branches
  near the zone boundary would show where D and G differ, but G, fitted
  to them, would match them better, so they would add detail, not a
  decision. Not checked.
- Elastic constants: A. Yoneda, J. Phys. Earth 38 (1990) 19,
  doi:10.4294/jpe1952.38.19, ultrasonic pulse echo on a single crystal
  (Tateho, density 3584 kg/m3, a = 421.17 pm, p. 22) at room temperature:
  C11 297.8, C12 95.1, C44 155.8(2) GPa, Ks 162.7(2) GPa (Table 4, p. 31,
  `input/yoneda1990_table4.csv`, checked against the page). The table
  also lists four earlier ultrasonic studies (Jackson and Niesler 1982,
  Spetzler 1970, Chang and Barsch 1969, Anderson and Andreatch 1966), all
  within 1.2 GPa of these values. The measured constants of Table 4 of
  Sangster et al. (no source given there), 289.17, 87.96 and 154.61 GPa,
  are 2.9% (C11), 7.5% (C12) and 0.8% (C44) below Yoneda's, Ks 155.0 GPa
  4.7% below.
- Not checked: Giauque and Archibald, J. Am. Chem. Soc. 59 (1937) 561,
  doi:10.1021/ja01282a039, and Parks and Kelley (1926), Cp from 20 and 90K
  to room temperature (Barron et al., Fig. 2, find them within about 1%).

## Structure

Rock salt, a=4.211 Aa at 24C (Hazen 1976), as in NCrystal 4.4.6. Other
room temperature cells: 4.2110 (Dubrovinsky and Saxena 1997, 298K), 4.2113
(Boiocchi et al.), 4.2122 (Merli et al.), 4.217 (Sasaki et al.). Both sites
have site symmetry m-3m, so no uij. `results/plots/structures.svg`
compares the Bragg cross sections.

## Dynamics

### Candidates

- Shell models A to G of Sangster et al. (1970), Table 3, calculated with
  `scripts/breathing.py` (written for MgO: rigid ion Mg, O with a shell
  that can also change its radius, Ewald sums of `ncdataprep.rocksalt`,
  shared with LiF and NaF). `ncdataprep.bvk` is for one atom per cell and
  does not apply. Checks: for models without breathing (D'=B', G2
  infinite) it equals `ncdataprep.rocksalt` within 4e-14 THz, and it gives the
  frequencies Sangster et al. print for models D, F and G in Table 1
  within 0.078, 0.103 and 0.067 THz. `scripts/shellmodel.py` sums over a
  Gamma-centred mesh reduced by the 48 operations of m-3m (120^3 for D and
  G, 60^3 for the others, sigma 0.3 meV): from 3 to 9 meV VDOS/E^2 varies
  by at most 5% (D) and 6% (G), max over min, while on the 60^3 mesh that
  of G varies by 70%. A shifted 40^3 mesh gave +-15% noise in VDOS/E^2.
  Below 3 meV the curves of D and G follow E^2 (`emin` of their files).
- Model C: the A' read first from the text layer (-0.122) is -0.722 on the
  page. With it, the sound velocities of C agree with the measured ones.
- phonondb mp-1265 (PBEsol, Born charges) and Materials Project mp-1265
  (pheasy, Born charges 1.951, eps_inf 3.154) with phonopy
  (`scripts/phonons.py`).

### Against the measurements

Cv/Cv-1 at 20 and 50K against Cv (Cp minus Cp-Cv, equal to Cp below 75K)
of Table 2 of Barron et al., Cv/Cp-1 at 100, 200 and 298K against
NIST-JANAF (per mol of MgO), S/S-1 against NIST-JANAF, msd at 300K (shell
models) and 293K (the others), sound
velocities against those of the measured elastic constants (largest
deviation of 7 waves along [100], [110], [111]), LO against Table 1 of
Sangster et al. (rms and largest deviation of 18 points):

| VDOS | Cv 20K | Cv 50K | Cv 100K | Cv 200K | Cv 298K | S 100K | S 298K | msd Mg/O | sound (Sangster) | sound (Yoneda) | LO rms/max (THz) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NCrystal 4.4.6 | +137% | +43% | +13.0% | +3.4% | +0.7% | +25% | +6.1% | 0.00488/0.00487 | | | |
| phonondb | +12.7% | +14.1% | +7.8% | +2.4% | +0.2% | +10.3% | +3.4% | 0.00409/0.00408 | -4.5% | -4.9% | 0.61/-1.36 |
| Materials Project | +4.4% | +5.4% | +3.3% | +0.7% | -0.7% | +4.2% | +1.2% | 0.00394/0.00398 | +4.1% | +3.8% | 0.44/-1.16 |
| shell A | +3.8% | -1.1% | +2.3% | +1.0% | -0.6% | +0.9% | +1.0% | 0.00363/0.00443 | +0.1% | -1.5% | 0.80/+2.13 |
| shell B | +4.5% | +5.3% | +5.8% | +2.0% | -0.1% | +5.8% | +2.6% | 0.00388/0.00424 | +0.1% | -1.5% | 0.70/+1.44 |
| shell C | +3.3% | -2.7% | -1.0% | -0.6% | -1.3% | -1.9% | -0.8% | 0.00363/0.00426 | +0.1% | -1.4% | 0.51/+1.21 |
| **shell D** | +4.4% | +2.7% | +2.2% | +0.2% | -1.0% | +2.4% | +0.5% | 0.00385/0.00416 | -0.1% | -1.4% | 0.43/+0.93 |
| shell E | +4.1% | +2.6% | +1.9% | +0.1% | -1.1% | +2.2% | +0.4% | 0.00383/0.00413 | -0.1% | -1.4% | 0.41/+0.90 |
| shell F | -0.5% | +0.5% | +0.5% | -0.7% | -1.5% | +0.5% | -0.6% | 0.00387/0.00395 | +4.5% | +3.0% | 0.34/+0.82 |
| shell G | +0.9% | +1.5% | +1.2% | -0.3% | -1.3% | +1.4% | -0.1% | 0.00391/0.00398 | +1.7% | +1.3% | 0.31/+0.66 |

Cv at 20 and 50K and the msd of the shell models are from the mesh sums
(the files, with E^2 below 3 meV for D and G, give +4.2% at 20K for D,
+0.6% for G, +4.2% for the Materials Project and +12.4% for phonondb),
Cv of NCrystal 4.4.6 from its file. The
msd of the shell models are at 300K (293K for the rest, through
NCrystal). Measured msd at room temperature: Mg 0.00386
(Zuo), 0.00400 and 0.00420 (Tsirelson, X-ray and electron), 0.00395
(Sasaki), mean 0.0040, O 0.00431, 0.00420, 0.00440, 0.00458, mean 0.0044
Aa^2. Ratio O/Mg: 1.12 (Zuo), 1.05 and 1.05 (Tsirelson, X-ray and
electron), 1.16 (Sasaki). Shell model D gives 1.08, G 1.02, the Materials
Project 1.01, phonondb 1.00. Against the single values, D is -1.5 to
-9.4% (Mg) and -2.0 to -9.5% (O), G -0.1 to -8.1% and -6.1 to -13.3%.

Butt et al. 1993 recommend msd 0.00469(13) (Mg) and 0.00418(13) Aa^2 (O)
at 293K from ten studies of 1964 to 1988, with Mg above O (ratio O/Mg
0.89), the opposite of the four measurements of 1979 to 1998. Against it
NCrystal 4.4.6 is +4.1% (Mg) and +16.4% (O), shell model D -18.8% and
-1.5%, shell model G -17.6% and -5.6%, the Materials Project -15.9% and
-4.9%, phonondb -12.8% and -2.4%. Their Mg value is 17% above the mean of
the four measurements of 1979 to 1998. Its sources include studies
without correction for thermal diffuse scattering and one lattice
dynamics model (Sangster et al. 1970), and the four measurements agree
with each other within 9%, so the recommendation is not used for the
choice. It is extra data in the
validation. Measured elastic constants (Table 4 of Sangster et al.): C11
289.17, C12 87.96, C44 154.61 GPa. Sound velocities with 3.585 g/cm3:
[100] L 8.981, T 6.567, [110] L 9.784, T[1-10] 5.297, [111] L 10.037, T
5.752 km/s. Those of Yoneda 1990 (297.8, 95.1, 155.8 GPa, ultrasonic,
the same density): [100] L 9.114, T 6.592, [110] L 9.912, T[1-10] 5.317,
[111] L 10.164, T 5.773 km/s, 1.3 to 1.5% faster for the longitudinal
and 0.4% for the transverse waves. Shell model D, fitted to the first
set, is within 1.4% of the second (longitudinal waves slow), model G
within 1.3%. Debye temperatures of the T^3 law (mean of v^-3 over 4000
directions): 933.8K (Sangster et al.) and 938.4K (Yoneda).

Against the heat capacity of Gmelin 1969 (sintered powder, smoothed),
Cv/Cp-1:

| VDOS | 4K | 10K | 20K | 30K | 50K | 70K | 90K | 100K | 200K | 270K | 300K | 320K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NCrystal 4.4.6 | +470% | +313% | +136% | +84% | +43% | +21% | +7.8% | +6.4% | +3.2% | +1.4% | +0.3% | -0.1% |
| **shell D** | +3.9% | +1.6% | +4.0% | +4.3% | +3.3% | -0.2% | -4.7% | -3.8% | 0.0% | -0.5% | -1.4% | -1.6% |
| Materials Project | -3.0% | +0.4% | +4.0% | +5.4% | +6.1% | +1.9% | -3.3% | -2.6% | +0.5% | -0.2% | -1.1% | -1.3% |
| phonondb | +4.0% | +7.3% | +12.2% | +14.8% | +14.8% | +8.3% | +1.3% | +1.5% | +2.1% | +0.8% | -0.3% | -0.6% |
| shell G | -0.4% | -2.3% | +0.5% | +1.4% | +2.1% | -1.1% | -5.6% | -4.6% | -0.6% | -0.9% | -1.7% | -1.9% |

Gmelin's Cp agrees with Barron et al. within 1% from 15 to 50K and from
200 to 270K (+2.6% at 10K), and his Debye temperature at 0K, 945(1)K,
with their 946(4)K. So below 10K, where Barron et al. did not measure,
model D is 4% above the measured Cp at 4K as at 20 to 50K, as expected of
room temperature phonons, and model G 0.4% below. From 80 to 100K Gmelin's table is 5 to 7% above
Barron et al. (see Sources), and all candidates dip by about 5% against
it there: these rows do not decide. The entropy of Gmelin's table at 298.15K,
27.21 J/(K mol), against 26.924 of NIST-JANAF: model D 27.07, model G
26.89, the Materials Project 27.24, phonondb 27.85, NCrystal 4.4.6 28.56. Gmelin
does not change the choice.

Total cross sections at 293K: the single crystal of Harvey and Smith lies
between the polycrystal curves with and without Bragg scattering below 1
eV (a crystal reflects neutrons at all wavelengths below 0.49 nm), so it
does not test the VDOS. From 1 to 10 eV it is within 0.4% of the
polycrystal curves of all candidates (ratio 1.004), from 10 to 100 eV
+2.6%. Rayburn and Wollan at 1.44 eV are 8.8% above. Below the Bragg
cut-off, the candidates differ from each other by 2.5% at most at 293K
(phonondb highest, shell model G lowest) and 0.3% at 77K.

### Choice

No candidate passes all checks: every one has Cv above the measured Cp of
Barron et al. (accuracy 0.5% from 10 to 20K, 0.2% above, p. 70)
somewhere below 130K, the lower bound of an error whatever Cp - Cv is.
Shell model D is proposed as the best compromise, shell model G being a
close second. Each check, for every candidate:

- Cross sections below the Bragg cut-off, where MgO is used: no
  measurement held. D and G differ by 1.0% at 293K and 0.1% at 77K, D and
  the Materials Project by 0.2% at 293K, and all four differ from
  NCrystal 4.4.6 by 3 to 7% at 293K and 1 to 2% at 77K. The 300K data of
  Thiyagarajan et al. (1998) would test this (asked for).
- msd (Bragg intensities), against four measurements at room
  temperature: D -5% (Mg) and -6% (O) from their mean, G -4% and -10%,
  the Materials Project -2% and -9%, phonondb +2% and -7%, NCrystal 4.4.6
  +22% and +11%. Ratio O/Mg measured 1.05 to 1.16: D 1.08, G 1.02, the
  Materials Project 1.01, phonondb 1.00. D is slightly ahead for O and
  the ratio, G for Mg. All are within the spread of the measurements
  (thermal diffuse scattering, extinction).
- Heat capacity against Barron et al. (Cp of Table 2), from 10 to 125K:
  G +0.3 to +1.7%, D +1.8 to +4.3%, the Materials Project +2.6 to +5.4%,
  phonondb +5.9 to +14.6%, NCrystal 4.4.6 +9 to +324%. G has the
  smallest excess.
  The measured phonons and elastic constants are at room temperature, and
  the Debye temperature at 0K of Barron et al., 946(4)K (949K from the
  elastic constants at 0K), is above that of the elastic constants at
  room temperature (938.4K from Yoneda 1990, 933.8K from Sangster et
  al.), so a VDOS of room temperature phonons should be 2.6% ((946/938)^3)
  to 3.9% ((946/934)^3) above the measured Cp below 30K. D gives +4.1 to
  +4.3% there, 1.6 points above the value from Yoneda's constants, G +0.3
  to +1.2%, 2.0 points below it (its Debye temperature at 2K is 948K,
  D 934K). So by this argument neither fits, and the heat capacity does
  not separate them. Barron et al. give 0.5% for the change of the Debye
  temperature by thermal expansion alone up to 270K, so most of the
  stiffening on cooling is explicit anharmonicity. Cp-Cv is 0.9% at 270K
  (Barron et al., Table 2), about 1% at 298K, where D gives -1.0% and G
  -1.3% against NIST-JANAF. A gives an O/Mg msd ratio of 1.22, B a too
  soft VDOS (+5.3% at 50K), C Cv below the measured Cp from 40 to 100K
  (-2.7% at 50K), which harmonic room temperature phonons can not give.
- Entropy against NIST-JANAF (26.924 J/(K mol) at 298.15K, below 270K
  from Barron et al.): at 100K G +1.4%, D +2.4%, the Materials Project +4.2%,
  phonondb +10.3%, NCrystal 4.4.6 +25%, at 298.15K G -0.1%, D +0.5%,
  +1.2%, +3.4% and +6.1%. G is closest.
- Phonons: all measured neutron data (Table 3 of Sangster et al.,
  residual error): G 0.110e-2, D 0.200e-2. LO (Table 1): G rms 0.31,
  largest 0.66 THz, D 0.43 and 0.93, the Materials Project 0.44 and 1.16,
  phonondb 0.61 and 1.36. Sound velocities of Yoneda 1990: G within 1.3%,
  D 1.4%, the Materials Project 3.8%, phonondb 4.9% (C44 shear waves 3.4%
  and 4.5% slow). D is fitted to the elastic and dielectric constants of
  Table 4 of Sangster et al. (its sound velocities within 0.1% of them),
  G to none: its static and high frequency dielectric constants are 21%
  and 20% low (their ratio, which sets the LO-TO splitting, 2% low). G
  fits the phonons better, D has two fitted parameters against nine and
  obeys the macroscopic constants.

The trade-off between D and G: G is closer in heat capacity (below 30K by
the letter of the rule, not by the argument of room temperature phonons),
entropy, LO phonons and the fit to all neutron data, D in the msd of O
and the O/Mg ratio, and in the dielectric constants. msd come before the
thermodynamics in docs/process.md, so D stays proposed, but the
difference in the cross sections (1.0% at 293K) is small. Against the
Materials Project, D is better in the heat capacity from 30 to 130K (by
1 to 3 points), the sound velocities and the LO phonons. Against NCrystal
4.4.6 every candidate is far better.

- Low temperatures: phonons 1.5% harder (the Debye temperatures of the
  heat capacity point)
  change the total cross section of D below the Bragg cut-off at 77K by
  -0.1% (scattering alone -0.4 to -0.6% from 0.5 to 1 nm), and at 293K by
  -1.5%. So one VDOS of room temperature phonons serves both, and no
  separate low temperature file is proposed.
- Incoherent approximation: Mg and O scatter almost only coherently. Below
  the Bragg cut-off the inelastic scattering is coherent, and NCrystal
  treats it as incoherent. That error is not known and could exceed the
  spread between the candidates. A measurement below the cut-off would
  test the approximation as much as the VDOS. The fit of Thiyagarajan et
  al. at 77K is 5 to 17% above all candidates, which differ by 2.1% at
  most there (see Sources).
- An own calculation (DFPT) is part of docs/process.md (for this 2-atom
  cell well within a few hours on 4 cores) and is still to be made. It
  would be one more DFT candidate, where the two held give C44 shear
  waves 4.5% (phonondb) and 3.4% (the Materials Project) slow. It is
  noted in `open.json`.

## Validation

`results/datalib/validation/MgO_sg225_Periclase.toml` (for the proposed
file), with the files of shell model G, the Materials Project and phonondb
as extra data files (G as the closest alternative, with its numbers in
its reason and in the comments):

- total_xs: Harvey and Smith 1977 (EXFOR 13761005, single crystal, /2)
  and Rayburn and Wollan 1965 (EXFOR 11026035, /2), cfg "" and
  "bragg=0", 293K. The comment explains the value of Rayburn and Wollan
  (9% above) and gives the fit of Thiyagarajan et al. at 77K. Missing:
  any measurement below the Bragg cut-off, and at 77K (Thiyagarajan et al.
  1998 asked for). EXFOR 13761004 left out (see Sources).
- heat_capacity: Barron et al. 1959 (125 points, 9.8 to 270K), Gmelin
  1969 (smoothed, 4 to 320K, flagged rows left out) and NIST-JANAF Mg-008
  (100 to 1500K, from Barron et al. below 270K), plot from 5 to 320K.
- entropy: NIST-JANAF Mg-008, 100 to 1500K.
- msd of Mg and of O: Zuo et al. 1997 (B), Tsirelson et al. 1998 (X-ray
  and electron), Sasaki et al. 1979 (B), Boiocchi et al. 2001 and Merli
  et al. 2002 extra (from COD), and Butt et al. 1993 extra (recommended
  value). Missing: reliable values at other
  temperatures (Hazen left out, reason in the comment).
- vdos: no measured phonon spectrum of MgO was found.
- dispersion: LO frequencies of Sangster et al. (Table 1) and the sound
  velocities of the measured elastic constants (Table 4 of Sangster et
  al., and Yoneda 1990), against the
  branches of shell model D, the Materials Project and phonondb, and of
  shell model G as extra data. Missing:
  the measured acoustic and transverse optical branches (Peckham 1967, not
  held, see Sources), said so in the comment.

README plots in `results/plots/`: `structures.svg`, `vdos.svg`,
`heatcapacity.svg` (Cv from 5 to 320K against Barron et al., Gmelin and
NIST-JANAF, with Cv/Cp-1 at the measured points), `thermo.svg`,
`msd.svg`, `xs.svg` (NCrystal 4.4.6 file against the proposed one, 293
and 77K), `xs_exfor.svg`, `xs_cold.svg` (single crystal curves at 77K
against the fit of Thiyagarajan et al., and 293K), `dispersion.svg`.

The `changelog` of `material.toml` describes `results/`, which keeps the
curves of NCrystal 4.4.6 until the maintainer decides. If the shell model
is adopted, `produce.py` writes it to `results/`, and `changelog` and
`nctest_reason` become those given in the question of `open.json`.

## Upstream errors

- Tsirelson et al. (1998), p. 10: "0.0042 Aa^-2" for a displacement in
  Aa^2. Kept as printed in the transcription.
- EXFOR 21660021: target given as an unnamed magnesium compound, while
  Koester et al. (1979), Table 4, give the value for Mg metal.
- Zuo et al. (1997), p. 4777: an average B of 0.319 Aa^2 is given with
  0.305 and 0.340 (mean 0.3225). Perhaps a weighted average, unclear, not
  reported.

## Open issues

- The incoherent approximation below the Bragg cut-off (see Choice).
- No measured cross section below the Bragg cut-off held, only the fit
  of Thiyagarajan et al. (1998) at 77K. The paper is asked for (its 300K
  data).
- No candidate passes all checks, and shell models D and G are close
  (see Choice): the choice is left to the maintainer, with the trade-off.
- Own calculation still to be made (see Choice).
- One VDOS for all temperatures: about 1.5% too soft below 77K (Cv 4%
  high below 30K), which changes the total cross section at 77K by 0.1%.

## References

- R. M. Hazen, Am. Mineral. 61 (1976) 266
- M. J. L. Sangster, G. Peckham, D. H. Saunderson, J. Phys. C 3 (1970)
  1026, https://doi.org/10.1088/0022-3719/3/5/017
- J. M. Zuo, M. O'Keeffe, P. Rez, J. C. H. Spence, Phys. Rev. Lett. 78
  (1997) 4777, https://doi.org/10.1103/PhysRevLett.78.4777
- V. G. Tsirelson, A. S. Avilov, Yu. A. Abramov, E. L. Belokoneva, R.
  Kitaneh, D. Feil, Acta Cryst. B 54 (1998) 8,
  https://doi.org/10.1107/S0108768197008963
- S. Sasaki, K. Fujino, Y. Takeuchi, Proc. Japan Acad. B 55 (1979) 43,
  https://doi.org/10.2183/pjab.55.43
- M. Boiocchi et al., Eur. J. Mineral. 13 (2001) 871,
  https://doi.org/10.1127/0935-1221/2001/0013/0871
- M. Merli, A. Pavese, M. Ranzini, Phys. Chem. Miner. 29 (2002) 455,
  https://doi.org/10.1007/s00269-002-0253-7
- N. M. Butt, J. Bashir, M. Nasir Khan, Acta Cryst. A49 (1993) 171,
  https://doi.org/10.1107/S0108767392006974
- T. H. K. Barron, W. T. Berg, J. A. Morrison, Proc. R. Soc. A 250 (1959)
  70, https://doi.org/10.1098/rspa.1959.0051
- E. Gmelin, Z. Naturforsch. A 24 (1969) 1794,
  https://doi.org/10.1515/zna-1969-1120
- W. F. Giauque, R. C. Archibald, J. Am. Chem. Soc. 59 (1937) 561,
  https://doi.org/10.1021/ja01282a039 (not held)
- L. Koester, K. Knopf, W. Waschkowski, Z. Phys. A 292 (1979) 95
- NIST-JANAF Thermochemical Tables, table Mg-008,
  https://doi.org/10.18434/T42S31
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, J. Phys. Soc. Jpn. 92 (2023) 012001,
  https://doi.org/10.7566/JPSJ.92.012001
- A. Yoneda, J. Phys. Earth 38 (1990) 19,
  https://doi.org/10.4294/jpe1952.38.19
- A. Jain et al., APL Materials 1 (2013) 011002,
  https://doi.org/10.1063/1.4812323
