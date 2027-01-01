# ZrO2_sg137_Zirconia

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied** (`output/ZrO2_sg137_Zirconia.ncmat`): the same
  structure and VDOS curves, with the anisotropic displacements (uij) of O
  from phonondb mp-2574 (U11 : U22 : U33 = 0.008605 : 0.004325 : 0.005288
  Aa^2 at 293 K, anisotropy 0.70, Zr calculated isotropic within 0.1%),
  and a header
  following `docs/ncmat_style.md`. The validation page is written for this
  file. Cross sections change little: coherent elastic by -0.3% to +1.7%
  below 6 Aa (rms 0.4%), total by at most 0.27%.
- The measured anisotropic displacements of the stable tetragonal phase,
  Boysen et al. 1991 (neutron powder, 1190 to 1900 K, deposited
  supplement), support the calculated shape of O: largest along a,
  smallest along b, U11 : U22 : U33 = 1.72 : 1 : 1.14 at 1190 K to 2.65 :
  1 : 1.41 at 1900 K against 1.99 : 1 : 1.22 (phonondb, 293 K). Frey et al. 1990 (1545 to
  1800 K) agree. Igawa et al. 1993 (neutron, room temperature,
  nanocrystalline) give O and Zr largest along c, with a U13 for O which
  the site symmetry forbids. Zr is measured elongated along c (U33/U11
  1.20 to 1.28), calculated isotropic: a uij of Zr of that shape changes
  the coherent elastic cross section by at most 0.23%, but F^2 of single
  reflections by up to 3.4% with d > 1 Aa, 6.3% with d > 0.75 Aa, and by
  73 to 95% for the weak (008), (208) and (228) at 0.58 to 0.65 Aa. Both
  calculations
  (phonondb and the Materials Project) agree on the shape of O within
  1.6%. A decision for the maintainer (`open.json`).
- The VDOS curves of the file are good: the PBEsol calculation of phonondb
  and the force constants of the Materials Project (both with LO-TO
  splitting from their Born charges) give msd within 4%, Cv within 0.9% at 100 K and entropies within 0.3% at
  1500 to 2600 K. Neither is better against the measurements, so no VDOS
  change is proposed.
- Header problems of the file, to fix with any change of it: doubled
  parenthesis in the title line ("P4_2/nmc))", shown on the website), a
  tool name which no longer exists, dead phonondb address, a third author
  (Kolesnikov) wrongly given for the OCLIMAX paper, a line of 81
  characters, a compatible entry (COD 1526427) at 773 K without saying so,
  the phase range not that of the curated ZrO2_sg14_Zirconia.ncmat, and
  neither the metastability of the structure at room temperature nor the
  start of the VDOS grid (11.5 meV) stated.

## Review of the existing file

Structure: COD 2300612 (Lutterotti and Scardi 1990, J. Appl. Cryst. 23,
246) is a Rietveld refinement of X-ray powder diffraction of undoped
zirconia made by a sol-gel route, tetragonal at room temperature because
of its small crystallites (about 9 nm), with a = 3.5961(2), c = 5.1770(4)
Aa and O at z = 0.203(1). The file has these values (O at 0 1/2 .203,
origin choice 1), and its density, 6.1124 g/cm3, follows from them. Other
structures of undoped tetragonal zirconia at room temperature agree within
0.2% in the cell: Igawa et al. 1993 (neutron, 16 nm, a = 3.591, c = 5.169
Aa, z = 0.204(4)), COD 1539831 (Bondars et al. 1995, plasma sprayed,
3.5916, 5.179 Aa, origin choice 2, z equivalent to 0.204). COD 9015117
(Howard et al. 1988) is Y-doped (Zr0.935Y0.065O1.968, 3.6055, 5.1797 Aa).
mp-2574 (Materials Project, a = 3.6002, c = 5.2252 Aa, z equivalent to
0.198) is cited and compatible. Bragg cross sections of these
structures, with the dynamics of the file:

![Structures compared](results/plots/structures.svg)

COD 1526427 (Igawa and Ishii 2001), listed as compatible in the file, has
a = 3.612, c = 5.212 Aa, the 773 K values of Table I of that paper, but
the entry gives no temperature: its volume is 1.6% larger. The proposed
header marks it "(at 773K)".

Displacements: COD 2300612 gives B = 0.18(2) Aa^2 for Zr and 0.86(9) Aa^2
for O. The Zr value is about half of any harmonic estimate (the file
gives 0.35 Aa^2 at 298 K) and the X-ray data of 9 nm crystallites can not
separate displacements of O well: these are not used.

Header, against `docs/ncmat_style.md`:

- Title line "Zirconium dioxide (ZrO2, Zirconia, tetragonal, SG-137 /
  P4_2/nmc))": a doubled closing parenthesis, and "Zirconia" written
  differently from ZrO2_sg14_Zirconia.ncmat ("zirconia").
- "exists from 1443K to 2643K": ZrO2_sg14_Zirconia.ncmat says "about
  1440-1480K" for the monoclinic to tetragonal transition (NIST-JANAF O-052
  has 1478 K). The structure and phonons are those of the metastable phase
  at room temperature, which the header does not say.
- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The reference gives no journal.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/c83522d9-dd7e-4f0c-991c-f8e4c90cf312).
- The OCLIMAX reference gives three authors: Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J. Ramirez-Cuesta.
  Its line has 81 characters.
- The VDOS grid starts at 11.5 meV for both elements (NCrystal fills the
  part below with E^2), not stated. The E^2 part carries 37% of the msd of
  Zr and 17% of that of O at 293 K, against 35% and 18% below 11.5 meV
  in the phonondb calculation, so the filling is reasonable.
- The site of O (4d, site symmetry mm2) allows three different
  displacements along a, b and c. The file has no uij.

None of these is an error of the data, so the file stays as it is until
the maintainer decides (`open.json`). The proposed file fixes all of them.

## Sources

- COD 2300612, 1526427, 1539831, 9015117 (CC0), mp-2574 (CC BY 4.0).
- phonondb mp-2574 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/c83522d9-dd7e-4f0c-991c-f8e4c90cf312
  (the triage found its phonopy_params.yaml.xz byte-identical to the one
  behind the file).
- Materials Project mp-2574: total phonon DOS, force constants (pheasy),
  and the Born effective charges and electronic dielectric tensor of the
  same phonon document (`mp-2574_born.json`, applied by
  `phonons.load_mp`), CC BY 4.0.
- NIST-JANAF table O-052 (ZrO2): monoclinic up to 1478 K (not this
  phase), tetragonal (phase II) above, with a constant Cp of 74.475 J/(K
  mol), liquid at 2950 K. Used from 1500 to 2600 K (the tetragonal phase
  turns cubic at about 2640 K).
- N. Igawa, Y. Ishii, T. Nagasaki, Y. Morii, S. Funahashi and H. Ohno, J.
  Am. Ceram. Soc. 76 (1993) 2673, doi 10.1111/j.1151-2916.1993.tb03999.x:
  neutron powder diffraction (HRPD, JRR-3M) of undoped tetragonal zirconia
  (alkoxide route, 16 nm, 1 at.% Hf) at 298 K, Rietveld refinement with
  anisotropic temperature factors (Table I, model 2, p. 2674) and
  equivalent B (Table II, p. 2675). In `input/igawa1993_table1.csv`, from
  an independent transcription checked against the page images.
- N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, doi
  10.1111/j.1151-2916.2001.tb00808.x: the same kind of powder at 773, 973,
  1273 and 1473 K, equivalent isotropic B without uncertainties (Table I,
  p. 1170). In `input/igawa2001_table1.csv`, from an independent
  transcription.
- A. Kuwabara, T. Tohei, T. Yamamoto and I. Tanaka, Phys. Rev. B 71
  (2005) 064301, doi 10.1103/PhysRevB.71.064301 (open access copy in the
  Kyoto University repository): Tables II and III collect the measured
  infrared (Pecharroman et al. 1996) and Raman (Merle et al. 2002, Bouvier
  and Lucazeau 2000, Kjerulf-Jensen et al. 1996) frequencies of tetragonal
  ZrO2. In `input/kuwabara2005_table2.csv` and
  `input/kuwabara2005_table3.csv`, from an independent transcription
  checked against the page images (p. 4). Their reference 55 gives
  Pecharroman et al. as J. Appl. Phys. 80, 15 (1996), which is 80 (1996)
  3479 (Crossref). The original papers were not read.
- H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, doi
  10.1107/S010876819100856X: neutron powder diffraction (D2B, ILL, 60 um
  undoped powder) on cooling from 1900 to 1100 K, Rietveld refinement
  with anisotropic displacements. Deposited supplement SUP 54414: z of O,
  isotropic B and occupations (p. 3), anisotropic temperature factors
  beta_ij (p. 5) and lattice constants (p. 6, C-centred cell) of the
  tetragonal phase, in `input/boysen1991_*_tetragonal.csv` (two
  independent transcriptions, spot-checked against the page). The betas
  refer to the primitive cell (a = A/sqrt(2)): with it, 4/3 (B11 a^2 + B22
  a^2 + B33 c^2) gives the printed B at every temperature. At 1150 and 1100
  K the tetragonal phase is the minority (large uncertainties, B22 of O
  negative at 1100 K): left out. O/Zr refines to 1.06 at all temperatures
  (text, p. 883).
- F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, doi
  10.1107/S0108768190007509: the same kind of sample on heating from 1100
  to 1800 K. Deposited supplement SUP 53479 (a poor microfilm, many digits
  doubtful): lattice constants and anisotropic temperature factors of the
  tetragonal phase, in `input/frey1990_*_tetragonal*.csv`. The
  temperature labels of the tables differ, the O values flip between axes
  near the transition (1445 and 1450 K): used only as a check of the
  shapes from 1545 K, Boysen et al. 1991 preferred.
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 301 (1981) 215,
  EXFOR 21842023 (total) and 21842032 (scattering) of Zr at 1.26 and 5.19
  eV, a check of the element data of NCrystal (see Validation).
- EXFOR search (`ncdataprep exfor`, below 20 eV): `'ZRO2|ZR-O2|ZR
  O2|ZR-O\(2\)|ZIRCONIA|ZIRCONIUM.?OX|BADDELEY'` and, with `--process ''`,
  `'40-ZR-CMP|40-ZR-OXI'`. Found: Havens 1947 (12184024 to 12184027,
  ZrO2 powder of unknown phase, 0.55 eV and above), Harvey 1977 and 1998
  (13761009, 14225003, a ZrO2 single crystal of unstated composition, most
  likely stabilised cubic zirconia), Koester et al. 1981 (Zr from ZrO2
  powders, used for the element data), and Hf oxide samples with Zr
  impurity. No total cross section of tetragonal ZrO2.
- Searched without result: measured phonon dispersion or inelastic
  spectra of tetragonal ZrO2 (no single crystals of the undoped phase
  exist), heat capacity of undoped tetragonal ZrO2 at low temperature (Tojo
  et al. 1999, J. Chem. Thermodyn. 31, 831, have only monoclinic ZrO2 and
  cubic YSZ).

## Structure

P4_2/nmc (origin choice 1), Zr at 2a (0,0,0), O at 4d (0,1/2,0.203).
Each O has two Zr neighbours at 2.08 Aa in the bc plane and two at 2.37
Aa in the ac plane. The site of O has symmetry mm2, so U11, U22 and U33
can all differ (U12 = U13 = U23 = 0). The site of Zr has symmetry -4m2
(U11 = U22).

## Dynamics

The VDOS curves of the file come from phonondb (version of 2018-04-17)
through OCLIMAX (K. Ramic), on a grid from 11.5 to 90.1 meV for both
elements. The phonondb entry of the NIMS repository and the force
constants of the Materials Project are analysed with phonopy
(`scripts/phonons.py`, no imaginary modes in either, cells: phonondb a =
3.5869, c = 5.1758 Aa, Materials Project a = 3.5858, c = 5.1731 Aa, both
within 0.3% of the measured cell). Their curves (Gaussian smearing) are
the candidates `output/ZrO2_sg137_Zirconia_phonondb.ncmat` and
`output/ZrO2_sg137_Zirconia_mp.ncmat` (with the structure and uij of the
proposed file).

| msd at 293.15 K [Aa^2] | Zr | O |
| --- | --- | --- |
| file (NCrystal 4.4.6) | 0.00432 | 0.00619 |
| phonondb curves | 0.00417 | 0.00614 |
| phonopy, phonondb (extrapolated) | 0.00417 | 0.00614 |
| Materials Project curves | 0.00417 | 0.00610 |
| phonopy, Materials Project (extrapolated) | 0.00418 | 0.00611 |

The msd of phonopy are extrapolated linearly in 1/mesh from meshes 31 x 31
x 21 and 41 x 41 x 29 (23 x 23 x 15: Zr 0.00410, O 0.00607). The mean
energies are 25.73 (Zr) and 54.58 meV (O) for the file, 25.76 and 54.85
meV for phonondb, 25.81 and 54.92 meV for the Materials Project. The Zr
msd of the file is 3.6% above phonopy, mostly from the E^2 filling below
11.5 meV. The harmonic Cv of the file is 22.18, 44.62 and 56.88 J/(K mol
ZrO2) at 100, 200 and 298.15 K, of phonondb 22.06, 44.49 and 56.77, of the
Materials Project 21.98, 44.43 and 56.74.

![VDOS](results/plots/vdos.svg)

### Anisotropic displacements

Principal msd at 293 K from phonopy (axes along a, b and c of the file
for the O at (0,1/2,0.203)):

| | O along a | O along b | O along c | Zr, largest/smallest - 1 |
| --- | --- | --- | --- | --- |
| phonondb | 0.00860 | 0.00432 | 0.00529 | 0.1% |
| Materials Project | 0.00846 | 0.00433 | 0.00524 | 1.6% |

O moves most along a, perpendicular to the plane of its two short Zr-O
bonds, and least along b, in that plane. The order of the axes is the
same at all temperatures, but the shape changes appreciably (phonondb):
U11 : U22 : U33 = 1.73 : 1 : 1.22 at 20 K, 1.99 : 1 : 1.22 at 293 K and
2.18 : 1 : 1.26 at 1473 K, anisotropy 0.56, 0.70 and 0.80 (Materials
Project 0.55, 0.69, 0.78). NCrystal uses the shape of the uij at all
temperatures, so the proposed file (shape at 293 K) overstates the
anisotropy at low temperature and understates it at high temperature,
within these bounds. The VDOS of O along
each axis and the msd against the temperature, with the isotropic B of
O measured by Igawa et al.:

![uij](results/plots/uij.svg)

Boysen et al. 1991 measured the stable tetragonal phase on cooling
(primitive cell, the axes of the file for this O site, uncertainties
from those of the betas):

| T [K] | O U11 | O U22 | O U33 | U11 : U22 : U33 | Zr U11 | Zr U33 | U33/U11 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1190 | 0.0459(27) | 0.0267(26) | 0.0304(13) | 1.72 : 1 : 1.14 | 0.0172(11) | 0.0220(15) | 1.28 |
| 1270 | 0.0504(14) | 0.0255(13) | 0.0290(7) | 1.98 : 1 : 1.14 | 0.0186(6) | 0.0234(8) | 1.26 |
| 1450 | 0.0593(17) | 0.0240(13) | 0.0335(8) | 2.47 : 1 : 1.40 | 0.0224(7) | 0.0280(10) | 1.25 |
| 1600 | 0.0667(18) | 0.0273(14) | 0.0365(8) | 2.45 : 1 : 1.34 | 0.0236(7) | 0.0294(11) | 1.25 |
| 1900 | 0.0813(19) | 0.0306(14) | 0.0432(10) | 2.65 : 1 : 1.41 | 0.0285(7) | 0.0352(11) | 1.24 |

(all eight temperatures in the output of `scripts/plots.py`). phonopy
at 1473 K: O 0.0393, 0.0181, 0.0228 Aa^2 (2.18 : 1 : 1.26, phonondb) and
2.14 : 1 : 1.25 (Materials Project), Zr isotropic within 0.1% and 1.7%.
The order of the axes of O is that of the calculations at every
temperature. The measured anisotropy is 0.84 to 0.98 at six of the eight
temperatures, 0.56 at 1190 K and 0.71 at 1270 K, against 0.78 at 773 K
and 0.80 at 1473 K calculated (phonondb). Frey et
al. 1990 give 2.18 : 1 : 1.23 to 2.32 : 1 : 1.30 from 1545 to 1800 K (1.72
: 1 : 1.12 in two runs at 1590 K). Zr is elongated along c in both:
U33/U11 = 1.20 to 1.28 (Boysen et al., 1190 to 1900 K, no trend with
temperature) and 1.14 to 1.29 (Frey et al., 1553 to 1800 K), while both
calculations keep it isotropic. A shape that does not change while the
displacements grow by 60% points to thermal motion rather than static
displacements, but these are measurements of the stable phase at high
temperature, not of the metastable phase at room temperature. A uij of
Zr with U33/U11 = 1.246 (the mean of Boysen et al.) changes the coherent
elastic cross section at 293.15 K by at most 0.23% below 6 Aa. Single
reflections change more: F^2 by up to 3.4% for d > 1 Aa, 6.3% for d >
0.75 Aa, and the weak (008), (208) and
(228) at 0.65, 0.61 and 0.58 Aa by +73%, +82% and +95% (NCrystal at
293.15 K, output of `scripts/plots.py`).

Igawa et al. 1993 refined anisotropic temperature factors of both sites:
converted with their cell to U11, U22, U33 (and U13) they give Zr
0.0025(7), 0.0025(7), 0.0103(14) Aa^2 and O 0.0037(13), 0.0041(13),
0.0091(14) Aa^2 with U13 = 0.0043(19) Aa^2. The uncertainties of the
betas are printed as e.g. "3.84 x 10^-3 +- 0.001" and are read as
absolute (sharing the power of ten would make them 0.03%, far below what
a powder refinement gives). The calculated O displacement along a
(0.0086 Aa^2) is 3.7 of their standard deviations above their U11. The
U13 of O is not allowed by the symmetry of its site, and Zr, isotropic
within 1.6% in both calculations, comes out four times larger along c. Their
equivalent B (0.40 and 0.44 Aa^2) is close to the harmonic msd, but the
shape looks like that of static displacements along c (the free z of O
is the coordinate of the tetragonal distortion, and crystallites of 16 nm
are strained). Boysen et al. 1991 and Frey et al. 1990 also find
Zr elongated along c, but by 25%, not by a factor of four, and O
largest along a. With uij of phonondb, NCrystal
scales the shape to the msd of the VDOS, and `check_uij` (structure
factors against an independent sum, spglib Hall number 420) agrees to
7e-14.

## Validation

Entropy: above 1478 K NIST-JANAF O-052 gives the tetragonal phase, from
the monoclinic entropy, the transition enthalpy and a constant Cp. The
harmonic entropy of the file at 1500, 2000 and 2600 K is 166.66, 187.98
and 207.50 J/(K mol ZrO2), against 168.22, 189.65 and 209.19: the entropy
implies phonon energies 2.1 to 2.2% lower than those of the file (2.5 to
2.6% for phonondb, 2.7 to 2.9% for the Materials Project), as expected
from thermal expansion and anharmonicity at these temperatures. The
three candidates differ by 0.3% in entropy: the entropy can not choose
between them.

![Entropy](results/plots/entropy.svg)

There is no measured heat capacity of undoped tetragonal ZrO2 below the
transition (NIST-JANAF below 1478 K is monoclinic), so there is no heat
capacity plot.

Displacements: Igawa et al. 1993 (room temperature) give B = 0.40 Aa^2
for Zr and 0.44 Aa^2 for O, against 0.35 and 0.49 Aa^2 from the file at
298 K (msd 0.00439 and 0.00626 Aa^2: -13% and +12%). Igawa and Ishii 2001
give, at 773 to 1473 K, Zr within -6% to +18% of the file, but O 30 to
60% above it (3.09 Aa^2 at 1473 K against 2.15 Aa^2). Boysen et al.
1991 (coarse powder, 1190 to 1900 K) agree with Igawa and Ishii where
they overlap: Zr 11 to 18% and O 45 to 55% above the msd of the file
(O 3.08 Aa^2 at 1450 K, 4.08 Aa^2 at 1900 K against 2.12 and 2.77 Aa^2).
The O site of tetragonal zirconia at high temperature has static or
anharmonic displacements that no harmonic VDOS gives (Boysen et al.
refine 6% excess O at all temperatures). The phonondb and
Materials Project curves give 3% smaller msd for Zr and 1% smaller for O,
which do not change this.

![msd](results/plots/msd.svg)

Frequencies at Gamma (phonopy irreducible representations, without the
non-analytic term) against the Raman frequencies of Merle et al. 2002 in
order of frequency:

| | Eg | A1g | B1g | Eg | B1g | Eg |
| --- | --- | --- | --- | --- | --- | --- |
| Merle et al. 2002 [cm-1] | 146 | 270 | 318 | 458 | 602 | 648 |
| phonondb | 135.2 (-7.4%) | 278.7 (+3.2%) | 306.8 (-3.5%) | 440.1 (-3.9%) | 586.3 (-2.6%) | 637.5 (-1.6%) |
| Materials Project | 135.9 (-6.9%) | 314.8 (A1g, +16.6%) | 306.8 (B1g, -3.5%) | 441.4 (-3.6%) | 569.6 (-5.4%) | 639.3 (-1.3%) |

The Materials Project has A1g above B1g (in order of frequency: 306.8,
314.8 against 270, 318). Bouvier and Lucazeau 2000 and Kjerulf-Jensen et
al. 1996 assign some modes differently, but their frequencies agree with
those of Merle et al. within 2.1%. In order of frequency, phonondb is 1.6
to 7.4% from Merle et al., 1.6 to 9.3% from Bouvier and Lucazeau and 0.7
to 8.7% from Kjerulf-Jensen et al., lowest for the lowest Eg mode. Infrared
(Pecharroman et al. 1996): Eu 164, A2u 339, Eu 467 cm-1 against phonondb
117.7 (-28%), 328.7 (-3%), 437.0 cm-1 (-6%), the Materials Project 122.4,
326.7, 435.6 cm-1. Both calculations put the lowest Eu mode far below the
measurement, as do Kuwabara et al. (76 cm-1), while other calculations
quoted there give 146 to 154 cm-1. This Eu mode (14.6 meV in phonondb,
20.3 meV measured) is the lowest optical mode: 80% of the msd of Zr at
293 K comes from below 20.3 meV in the file. How much of its branch is too soft away from Gamma
is not known (no measured dispersion). With the
non-analytic term, phonondb gives Eu LO modes at 238 and 723 cm-1, the
Materials Project at 236 and 724 cm-1 (measured 232 and 650 cm-1).

![Dispersion](results/plots/dispersion.svg)

With their Born charges, the Materials Project force constants follow
the optical branches of phonondb above 65 meV within 2.1 meV (the
highest within 0.3 meV) along all three directions. Without them they gave optical branches along
Gamma-X and Gamma-M which rose steeply from about 71 to 92 meV, and
branches up to 6 meV higher at Z, which phonondb does not have: these
force constants are meant to be used with the non-analytic term.

Cross sections of the file and the proposed file (uij of O):

![Cross sections](results/plots/xs.svg)

At 293.15 K the coherent elastic cross section changes by -0.3% to +1.7%
below 6 Aa (rms 0.4%, the largest change at the shortest wavelengths), the
total by -0.27% to +0.23%. At 20 K: -0.15% to +1.2% and +-0.14%.

Element data: Koester et al. 1981 measured the free-atom scattering
cross section of Zr as 6.261 b at 1.26 eV and 6.233 b at 5.19 eV, the
total as 6.287 and 6.246 b. NCrystal gives 6.322 b (scattering) and
6.348 and 6.335 b (total), 1.0% and 1.4% higher. The neutron-electron
scattering (b_ne = -1.32e-3 fm, Z = 40) lowers measured cross sections at
these energies below the nuclear value by up to 1.5%, which may explain
this. Not pursued here (no total cross sections of ZrO2 to compare with).

Validation page (`results/datalib/`), written for the proposed file:
entropy (NIST-JANAF, tetragonal phase), msd of Zr and of O (Igawa et al.
1993, Igawa and Ishii 2001 and Boysen et al. 1991, Lutterotti and Scardi
1990 on request), uij of O (Igawa et al. 1993 and Boysen et al. 1991,
U11, U22 and U33), dispersion (Raman and
infrared frequencies as collected by Kuwabara et al. 2005, branches of
phonondb and of the Materials Project) and phonon spectra (no measured
data). Extra data files: the phonondb and Materials Project curves.

## Open issues

- The uij of O and Zr: see `open.json`. The measured shapes are of the
  stable phase from 1190 K up (Boysen et al. 1991, Frey et al. 1990): O
  agrees in the order of its axes with the calculations, Zr is elongated
  along c by about 25%. No measurement of the metastable phase at room
  temperature other than that of nanocrystals (Igawa et al. 1993).
- No measured heat capacity, phonon dispersion, inelastic spectrum or
  total cross section of undoped tetragonal ZrO2 was found. Tetragonal
  zirconia used in practice is doped (Y, Ce), which this file does not
  describe.
- The Zr element data (1.0 to 1.4% above Koester et al. 1981) could be
  looked at together with the neutron-electron term for all elements.
- There is no own calculation (`open.json` says what it needs). The two
  force constant sets agree on the shape of O within 1.6%, so it would
  not change the decision on the uij. It would be a third candidate for
  the VDOS, judged against the Raman and infrared frequencies (the lowest
  Eu mode, 28% low in phonondb) and the entropy of NIST-JANAF.

## References

- L. Lutterotti and P. Scardi, J. Appl. Cryst. 23 (1990) 246, doi
  10.1107/S0021889890002382.
- N. Igawa et al., J. Am. Ceram. Soc. 76 (1993) 2673, doi
  10.1111/j.1151-2916.1993.tb03999.x.
- N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, doi
  10.1111/j.1151-2916.2001.tb00808.x.
- F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, doi
  10.1107/S0108768190007509, deposited supplement SUP 53479.
- H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, doi
  10.1107/S010876819100856X, deposited supplement SUP 54414.
- B. Bondars, G. Heidemane, J. Grabis, K. Laschke, H. Boysen, J. Schneider
  and F. Frey, J. Mater. Sci. 30 (1995) 1621, doi 10.1007/BF00375275.
- C. J. Howard, R. J. Hill and B. E. Reichert, Acta Cryst. B44 (1988)
  116, doi 10.1107/S0108768187010279.
- A. Kuwabara, T. Tohei, T. Yamamoto and I. Tanaka, Phys. Rev. B 71
  (2005) 064301, doi 10.1103/PhysRevB.71.064301.
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 301 (1981) 215, doi
  10.1007/BF01416296.
- C. Pecharroman, M. Ocana and C. J. Serna, J. Appl. Phys. 80 (1996) 3479,
  doi 10.1063/1.363218 (as quoted by Kuwabara et al. 2005).
- T. Merle, R. Guinebretiere, A. Mirgorodsky and P. Quintard, Phys. Rev. B
  65 (2002) 144302, doi 10.1103/PhysRevB.65.144302 (as quoted by Kuwabara
  et al. 2005).
- P. Bouvier and G. Lucazeau, J. Phys. Chem. Solids 61 (2000) 569, doi
  10.1016/S0022-3697(99)00242-5 (as quoted by Kuwabara et al. 2005).
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, doi 10.1021/acs.jctc.0c00569.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5, doi
  10.1016/j.scriptamat.2015.07.021.
- A. Togo, J. Phys. Soc. Jpn. 92 (2023) 012001, doi
  10.7566/JPSJ.92.012001.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table O-052, doi 10.18434/T42S31.
