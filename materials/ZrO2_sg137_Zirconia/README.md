# ZrO2_sg137_Zirconia

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied** (`output/ZrO2_sg137_Zirconia.ncmat`): the same
  structure and VDOS curves, with the anisotropic displacements (uij) of O
  from phonondb mp-2574 (U11 : U22 : U33 = 0.008605 : 0.004325 : 0.005288
  Aa^2 at 293 K, anisotropy 0.70, Zr isotropic within 0.1%), and a header
  following `docs/ncmat_style.md`. The validation page is written for this
  file. Cross sections change little: coherent elastic by -0.3% to +1.7%
  below 6 Aa (rms 0.4%), total by at most 0.27%.
- The two measurements of anisotropic displacements found do not support
  the calculated shape: Igawa et al. 1993 (neutron, room temperature,
  nanocrystalline) give O and Zr largest along c, with a U13 for O which
  the site symmetry forbids. Frey, Boysen and Vogt 1990 (neutron, 1100 to
  1800 K) give their anisotropic values only in figures and a deposited
  supplement. Both calculations (phonondb and the Materials Project)
  agree on the shape within 1.6%. A decision for the maintainer
  (`open.json`).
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
  `input/kuwabara2005_table3.csv`, from an independent transcription. The
  original papers were not read.
- F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, doi
  10.1107/S0108768190007509: neutron powder diffraction of undoped
  zirconia from 1100 to 1800 K, with anisotropic displacements. The
  values are in figures and in the deposited supplement SUP 53479 only.
  For the tetragonal phase above 1600 K the text calls the anisotropy of
  the ellipsoids very small, right after discussing Zr, so possibly of Zr
  only. Not used for numbers.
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
bonds, and least along b, in that plane. The shape barely changes with
temperature (phonondb: 0.00229, 0.00279, 0.00397 Aa^2 at 20 K, 0.01805,
0.02275, 0.03928 Aa^2 at 1473 K, for b, c and a). The VDOS of O along
each axis and the msd against the temperature, with the isotropic B of
O measured by Igawa et al.:

![uij](results/plots/uij.svg)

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
are strained). Frey et al. 1990 give no numbers in the text (see
Sources). With uij of phonondb, NCrystal
scales the shape to the msd of the VDOS, and `check_uij` (structure
factors against an independent sum, spglib Hall number 420) agrees to
7e-14.

## Validation

Entropy: above 1478 K NIST-JANAF O-052 gives the tetragonal phase, from
the monoclinic entropy, the transition enthalpy and a constant Cp. The
harmonic entropy of the file at 1500, 2000 and 2600 K is 166.66, 187.98
and 207.50 J/(K mol ZrO2), against 168.22, 189.65 and 209.19: the entropy
implies phonon energies 2.1 to 2.3% lower than those of the file (2.5 to
2.7% for phonondb, 2.7 to 2.9% for the Materials Project), as expected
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
60% above it (3.09 Aa^2 at 1473 K against 2.15 Aa^2): the O site of
metastable tetragonal zirconia near the transition has static or
anharmonic displacements that no harmonic VDOS gives. The phonondb and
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
those of Merle et al. within 2%. Infrared
(Pecharroman et al. 1996): Eu 164, A2u 339, Eu 467 cm-1 against phonondb
117.7 (-28%), 328.7 (-3%), 437.0 cm-1 (-6%), the Materials Project 122.4,
326.7, 435.6 cm-1. Both calculations put the lowest Eu mode far below the
measurement, as do Kuwabara et al. (76 cm-1), while other calculations
quoted there give 146 to 154 cm-1. With the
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
1993 and Igawa and Ishii 2001, Lutterotti and Scardi 1990 on request),
uij of O (Igawa et al. 1993, U11, U22 and U33), dispersion (Raman and
infrared frequencies as collected by Kuwabara et al. 2005, branches of
phonondb and of the Materials Project) and phonon spectra (no measured
data). Extra data files: the phonondb and Materials Project curves.

## Open issues

- The uij of O: see `open.json`. The deposited supplement of Frey et al.
  1990 (SUP 53479, anisotropic displacements of tetragonal ZrO2 from 1350
  to 1800 K) would settle whether the measured shape at high temperature
  agrees with the calculations. It is not available online.
- No measured heat capacity, phonon dispersion, inelastic spectrum or
  total cross section of undoped tetragonal ZrO2 was found. Tetragonal
  zirconia used in practice is doped (Y, Ce), which this file does not
  describe.
- The Zr element data (1.0 to 1.4% above Koester et al. 1981) could be
  looked at together with the neutron-electron term for all elements.

## References

- L. Lutterotti and P. Scardi, J. Appl. Cryst. 23 (1990) 246, doi
  10.1107/S0021889890002382.
- N. Igawa et al., J. Am. Ceram. Soc. 76 (1993) 2673, doi
  10.1111/j.1151-2916.1993.tb03999.x.
- N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, doi
  10.1111/j.1151-2916.2001.tb00808.x.
- F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, doi
  10.1107/S0108768190007509.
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
