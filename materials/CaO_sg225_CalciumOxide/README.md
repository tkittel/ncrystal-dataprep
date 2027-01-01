# CaO_sg225_CalciumOxide

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied**: the VDOS curves of the shell model II of
  Saunderson and Peckham 1971 (J. Phys. C 4, 2009), fitted to the phonons
  they measured by inelastic neutron scattering at 293K, with a header
  following `docs/ncmat_style.md` (`output/CaO_sg225_CalciumOxide.ncmat`).
  It gives the measured phonons with an rms deviation of 0.28 THz, Cv
  within 2.6% of the measured Cp (Gmelin 1969) from 60 to 300K, the
  entropy of NIST-JANAF at 298.15K within 0.5%, and the displacements of
  Vidal-Valat et al. 1978 (X-ray, single crystal, 293K) within 2.3%.
  **No candidate agrees with the measurements within their
  uncertainties**, this one included: its Cv is above the measured Cp
  by more than its uncertainty (0.8%) from 90 to 220K (up to +2.6% at
  130K), which a harmonic Cv can not be, and 35 to 42% below it at 4 to
  20K. It also gives 9.0 to 9.7% less scattering than the file beyond
  the Bragg cut-off at 293K (6 to 10 Aa), 6 to 7% less than any other
  candidate, with no measurement to check it. The
  curves of the file are 14 to 31% above the measured Cp from 40 to 100K,
  +8.2% in entropy at 298.15K and +27% (Ca) and +14% (O) in msd. The weak
  point of the shell model II: transverse sound waves 11 to 14% faster than those of the
  ultrasonic elastic constants, so Cv is 35 to 42% too low below 20K.
- Alternatives compared (validation page, extra data files): phonondb
  mp-2605 with Born charges, the Materials Project mp-2605 force constants
  and the shell model I of the same paper. phonondb and the shell model I
  have the right sound waves (the Materials Project within 8%), but all
  are 10 to 16% too high in Cv at 60 to 100K and 6 to 15% too high in
  msd.
- Header problems of the file, to fix with any change of it: phase range
  "0 to 2886K" (the handbook melting point of 2613C, while Fiquet et al.
  1999 measured solid CaO at 3073K and NIST-JANAF puts the melting point
  at 3200K), the name of a tool which no longer exists, no authors and
  journal for the cited paper, which refined CaO as a secondary phase of a
  CaD2 sample, a third author (Kolesnikov) wrongly given for the OCLIMAX
  paper and a line of 81 characters, a dead phonondb address, the start of
  the VDOS grid at 15.0 (Ca) and 17.0meV (O) and the missing LO-TO
  splitting not stated, O written at (0,0,1/2) instead of (1/2,1/2,1/2) of
  the CIF file (same orbit 4b), the title without the mineral name.
- Element data: NCrystal 4.4.6 has b(Ca) = 5.795 fm, equal to b(O), so the
  odd reflections of CaO vanish. Already decided (4.70 fm, see
  `elements/Ca`): no further report upstream.

## Review of the existing file

Structure: COD 7200686 (M. C. Verbraeken, E. Suard and J. T. S. Irvine,
J. Mater. Chem. 19 (2009) 2766) has a=4.81072(13) Aa from neutron powder
diffraction (D1A, ILL) at 298K. The paper is on CaH2 and SrH2: CaO was
refined as a secondary phase of a CaD2 sample (p. 2767 of the paper), so
its Uiso (0.003(3)
and 0.005(3) Aa^2) are not used. The cell agrees within 0.01% with the
NBS powder pattern at 27C (a=4.8105 Aa, density 3.345 g/cm3, H. E.
Swanson and E. Tatge, NBS Circular 539, vol. I (1953), p. 43, read in the
original, and COD 9008605, Wyckoff 1963, gives the same cell) and with the
cells of Fiquet et al. 1999 at 298 to 300K (4.811 to 4.815 Aa). The file
density, 3.3455 g/cm3, follows from its cell. The compatible entries of
the file agree (Bragg cross sections within 0.2% of the file on average
from 0.5 to 6 Aa), except the early cells of Primak et al. 1948 (4.799,
1.5%, no uncertainty given), Natta and Passerini 1929 (4.805(5), 0.9%)
and Gerlach 1922 (4.778(50), 3.5%), which agree with the file within
about their stated uncertainties. COD 9008605 is added to the list in the
proposed header.

Phase range: the file gives 0 to 2886K, the melting point of 2613C of
handbooks (Saunderson and Peckham 1971 give 2572C). Fiquet et al. 1999
(COD 9006694 to 9006746) measured cells of solid CaO up to 3073K, and
NIST-JANAF (table Ca-029) puts the melting point at 3200K, which the
proposed header gives.

mp-2605 is cited and compatible (same compound and structure, relaxed
cell a=4.8071 Aa, 0.07% below measured, Bragg cross sections within 0.7%).
Its force constants (pheasy, with Born charges) are fetched as a
candidate, analysed at their own cell (a=4.7750 Aa). Its phonondb entry
has the PBEsol cell a=4.7663 Aa, 0.9% smaller than measured at room
temperature.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The reference has neither the authors nor the
  journal (Crossref, doi 10.1039/b820173k: M. C. Verbraeken, E. Suard,
  J. T. S. Irvine, J. Mater. Chem. 19 (2009) 2766-2770), and does not say
  that CaO is a secondary phase there.
- The OCLIMAX reference gives three authors: Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J.
  Ramirez-Cuesta. Its second line has 81 characters.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/36b17b1b-02dc-41de-b6d0-436ed08644b9),
  a calculation of the same entry made after 2018.
- The VDOS grids start at 15.0 meV (Ca) and 17.0 meV (O), where NCrystal
  fills the part below with E^2, and the curves lack the LO-TO splitting:
  neither is stated.
- O is at (0,0,1/2), the CIF file has (1/2,1/2,1/2): the same orbit (4b),
  so nothing changes.
- The title lacks the mineral name (lime) of the agreed title
  (`docs/titles.md`).

None of these is an error of the data, so the file stays as it is until
the maintainer decides on the VDOS (see `open.json`). The proposed file
fixes all of them.

Element data: with the coherent scattering length of Ca of NCrystal 4.4.6
(5.795 fm), b(Ca) equals b(O) (5.803 fm) within 0.01 fm, so the odd
reflections of CaO (111, 311) vanish. The NCrystal of
`ncrystal/ncrystal.toml` (4.4.7 in development) has 4.70 fm (Sears 1992,
decided in `elements/Ca`), which lowers the scattering of CaO by about
18%. The plots of this folder use 4.70 fm.

## Sources

- COD 7200686, 9008605, 1000044, 1011094, 1011095, 1011327, 9006694,
  9006712 to 9006715, 9006731, 9006746 (CC0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 43 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: CaO section (cell and density at
  27C, earlier values).
- G. Fiquet, P. Richet and G. Montagnac, Phys. Chem. Minerals 27 (1999)
  103 (via COD): cells of CaO from 298 to 3073K.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb mp-2605 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/36b17b1b-02dc-41de-b6d0-436ed08644b9
- Materials Project mp-2605 (CC BY 4.0): relaxed structure and force
  constants (pheasy, with Born charges and dielectric constant).
- NIST-JANAF tables Ca-027 (CaO, crystal) and Ca-029 (crystal and
  liquid, melting point 3200K), Cp and S per mol of CaO. Below 300K from
  the calorimetry of Gmelin 1969 (per the text of the table).
- E. Gmelin, Z. Naturforsch. A 24 (1969) 1794: heat capacity of a
  sintered CaO powder (impurities below 300 ppm) from 1.2 to 300K by
  adiabatic calorimetry, smoothed values in the heat capacity table of p.
  1799 (total uncertainty of the smoothed curve below 0.8%, Table 2),
  Debye temperature at 0K 605(2) K from the T^3 law from 1.2 to 4.2K (p.
  1797). From an independent transcription
  (`input/gmelin1969_table4.csv`, `input/gmelin1969_text.csv`). As
  printed: the captions of Tables 4 and 5 are interchanged on the page
  (the CaO heat capacities stand under the caption of Table 5), the CaO
  column is headed "~ CaO", the row of 6K is printed twice with the same
  value, 8K is printed with five digits (8.8852 mJ/(K mol), kept as
  printed, it fits the trend), and 50K is printed 263 mJ/(K mol), between
  1354 at 40K and 4720 at 60K: a misprint, kept in the CSV file with the
  flag `misprint` and left out of the comparisons and of the literature
  data (said in its origin). The value at 230K (36790) is used as
  printed. A second independent transcription of the table agrees in
  every value. The entropy printed for 273.15K, 38.3 J/(K mol) (also in
  the abstract), equals the integral of the CaO column to 298.15K (38.2),
  not to 273.15K (34.6), as for MgO (see MgO_sg225_Periclase). It is not
  used here.
- D. H. Saunderson and G. E. Peckham, J. Phys. C 4 (1971) 2009: phonon
  frequencies of a single crystal at 293K by inelastic neutron scattering
  along [100], [110] and [111] (Table 1), the elastic and dielectric
  constants used (Table 2: Hite and Kearney 1967 and Jacobson and Nixon
  1968, used only as quoted there), and the parameters of the shell models
  I and II and of MgO (Table 3). From an independent transcription
  (`input/saunderson1971_table{1,2,3}.csv`). The text (p. 2014) says that
  the eight points below 5.0 THz were left out of the fit (second order
  resolution effects shift them up) and replaced by the elastic
  constants.
- G. Vidal-Valat, J. P. Vidal and K. Kurki-Suonio, Acta Cryst. A34
  (1978) 594: X-ray diffraction on a single crystal of CaO at room
  temperature (293K), corrected for thermal diffuse scattering:
  temperature factors B+ = 0.35(1) Aa^2 (Ca) and B- = 0.44(1) Aa^2 (O)
  (Table 2, from an independent transcription,
  `input/vidalvalat1978.csv`).
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171:
  recommended B at 293K, Ca 0.35(1) and O 0.44(1) Aa^2 (Table 1, row CaO,
  `input/butt1993_table1_cao.csv`), combined from Baldwin and Tompson
  1964 (J. Chem. Phys. 41, 1420, not read) and Vidal-Valat et al. 1978,
  with and without correction for thermal diffuse scattering.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'\bCAO\b'`, `'\bCA-O\b'`, `'CALCIUM.?OXIDE'`, `'\bLIME\b'`,
  `'QUICKLIME'`, `'20-CA-CMP'`, `'20-CA-OXI'`, `'8-O-CMP'` with `'\bCA'`,
  and `'20-CA-0'` below 10 eV. Found: a slow neutron cross section of Ca
  from a CaO sample (Dunning et al. 1935, 12634019, one value at an
  undetermined energy), coherent amplitudes from CaO powders (Shull and
  Wollan 1951, Winsberg 1949), MeV transmissions of 48Ca and 42Ca oxide
  samples, concrete spectra, Ca from CaCO3 (Rodriguez Palomino et al.
  2019, 23531002, the source of the 5.795 fm of NCrystal 4.4.6) and Ca
  metal (Abdel-Kawi et al. 1972). No total cross sections of CaO in the
  thermal or epithermal range.
- Searched without result for: measured phonon spectra of CaO (inelastic
  neutron scattering on powder), other measured displacements of CaO with
  numbers (only calculated ones, by shell models, were found, and the
  study of Baldwin and Tompson 1964 only through Butt et al. 1993).

## Structure

Rock salt (Fm-3m), Ca at (0,0,0), O at (1/2,1/2,1/2), a=4.81072 Aa.
Bragg cross sections of the COD structures and of mp-2605 against the
file:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

### Candidates

| | source | made by |
| --- | --- | --- |
| NCrystal 4.4.6 | phonondb 2018 (PBEsol), OCLIMAX, no Born charges, grids from 15.0 (Ca) and 17.0 meV (O) | K. Ramic |
| shell model II (proposed) | Saunderson and Peckham 1971, Table 3, both ions polarisable | `scripts/shellmodel.py`, 100^3 mesh |
| shell model I | the same, Ca rigid, set by the macroscopic constants alone | `scripts/shellmodel.py`, 100^3 mesh |
| phonondb | mp-2605 in the NIMS repository, PBEsol, with Born charges | `scripts/phonons.py` (phonopy) |
| Materials Project | mp-2605 force constants, pheasy, with Born charges | `scripts/phonons.py` (phonopy) |

![VDOS](results/plots/vdos.svg)

Mean energies of the curves (Ca, O) in meV: NCrystal 4.4.6 28.80 and
41.57, shell model II 31.02 and 43.81, shell model I 29.71 and 42.11,
phonondb 29.37 and 42.15, Materials Project 29.40 and 42.45. The
optical peak of O lies at 41 meV in the shell model II, at 38 meV in
phonondb and the Materials Project, which makes most of the difference in
msd and heat capacity at 60 to 200K.

### Shell models

The shell models are computed with `ncdataprep.rocksalt` (rigid-ion
Coulomb part by Ewald sums, short-range forces A, B between nearest
neighbours and A', B' between second-neighbour O, shells on Ca and O with
charges Y1, Y2 and core-shell constants k1, k2, Z = 2). Table 3 gives the
short-range force constants in 1e3 dyn/cm. The model reproduces the
macroscopic constants of Table 2 only when they are converted to units of
e^2/2v with the cell implied by the B_nc column of the table (B_nc = B +
2B' + 1.166 Z^2, printed with the parameters): a = 4.780 Aa for model I
(model II's row gives 4.795 Aa, the MgO row 4.209 Aa, near the cell of
MgO, 4.211 Aa). With that conversion and the dynamics at a = 4.81072 Aa,
model I gives C11 2.02, C12 0.60, C44 0.76 x 1e12 dyn/cm^2 (Table 2: 2.03,
0.61, 0.76), (LO/TO)^2 3.31 (eps0/einf 3.33) and TO 8.81 THz (Table 1:
8.8(4) THz). Converted with a = 4.81072 Aa instead, C11 is 2.13 (+5%).
The polarisabilities Y^2 e^2/(k + R) come out as printed (model I O 2.871,
printed 2.89, model II Ca 0.314 and O 2.514, printed 0.32 and 2.51, MgO O
1.753, printed 1.73 x 1e-24 cm^3). Model II is converted in the same way
(a = 4.780 Aa).

Model II as printed gives C11 2.20, C12 0.44 and C44 0.99 x 1e12
dyn/cm^2: C44 is 30% above the ultrasonic value, while the text says that
the fit gives C11 and C44 5 to 20% above. Its transverse sound waves are
11 to 14% faster than those of the elastic constants, its longitudinal
ones 4 to 6%. It fits the measured phonons best (rms 0.28 THz over the 63
points of Table 1, mean -0.06 THz), including the low points left out of
the fit, which lie above the elastic constants line (see the dispersion
plot). TO and LO at Gamma: 9.04 and 16.64 THz (measured: TO 8.8(4) THz at
zeta = 0, LO 16.40(25) and 16.3(5) THz at zeta = 0.2).

The VDOS curves of both models have VDOS/E^2 constant within 3% from 2
to 4.5 meV on the 100^3 mesh, so they start at 2 meV and NCrystal extends
them as E^2 below. msd at 293K from the curves: model II Ca 0.00451, O
0.00545 Aa^2, model I Ca 0.00511, O 0.00616 Aa^2.

### DFT

phonondb (Born charges included) has no imaginary modes, TO 8.14 and LO
16.52 THz at Gamma, and acoustic branches whose sound velocities are
within 1% of those of the elastic constants for the transverse waves and
4 to 5% above for the longitudinal ones, but optical branches 0.2 to 1.0
THz below the measured ones. Without Born charges (as the curves of the
file), phonopy gives 1% more msd (Ca 0.00495 against 0.00490 Aa^2). The
Materials Project force constants (with Born charges 2.361, eps_inf
3.855, no imaginary modes) have TO 8.28 and LO 16.56 THz at Gamma,
optical branches 0.2 to 0.8 THz below the measured ones, and transverse
waves 6 to 8% too fast.

![Dispersion](results/plots/dispersion.svg)

Deviations from the 63 measured frequencies (nearest calculated mode,
calculated minus measured): shell model II rms 0.28 THz, max +0.62,
shell model I 0.58 THz (max -1.08), phonondb 0.47 THz (max -1.03),
Materials Project 0.40 THz (max -0.83). Sound velocities against those
of the elastic constants (7.79 and 4.77 km/s along [100]): shell model II
+4 to +14%, shell model I within 0.3%, phonondb -0.9 to +4.9%, Materials
Project +3.0 to +8.3%.

## Validation

### Heat capacity and entropy

Gmelin 1969 (sintered powder, 4 to 300K) and NIST-JANAF Ca-027 (which
follows Gmelin below 300K), per mol of atoms:

![Heat capacity](results/plots/heatcapacity.svg)

| Cv/Cp-1 | 10 K | 20 K | 40 K | 60 K | 100 K | 200 K | 300 K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +18.6% | +19.5% | +30.6% | +21.5% | +14.1% | +5.2% | +0.5% |
| shell model II | -41.9% | -35.5% | -8.1% | -2.2% | +1.8% | +1.1% | -1.4% |
| shell model I | -18.5% | -10.1% | +19.3% | +16.0% | +10.6% | +3.9% | -0.2% |
| phonondb | -20.9% | -13.8% | +10.8% | +12.0% | +11.0% | +4.3% | +0.0% |
| Materials Project | -33.4% | -23.1% | +8.3% | +11.1% | +10.3% | +4.0% | -0.1% |

The shell model II is above the measured Cp from 90 to 250K, by more
than the uncertainty of Gmelin (below 0.8%) from 90 to 220K: +2.0% (90
K), +1.8% (100 K), +2.2% (110 K), +2.4% (120 K), +2.6% (130 K), +1.9%
(140 K), +1.7% (150 K), +1.1% (200 K). A harmonic Cv above the measured
Cp is wrong, so it does not agree with the measurements within their
uncertainties, nor does any other candidate (they are 10 to 16% above Cp
at 60 to 100K).

Apparent Debye temperatures: Gmelin gives 605(2) K at 0 K (and 554 to
587 K from 60 to 250K from the table), the measured elastic constants
give 644 K (Christoffel equation, room temperature values). At 2K the
curves give 561 K (NCrystal 4.4.6), 714 K (shell model II), 637 K (shell
model I), 643 K (phonondb) and 685 K (Materials Project). The measured Cp
at 4 to 8K is thus about 20% above what the sound waves of the elastic
constants give. A contribution of the sintered sample (CaO takes up
water and CO2) is possible, but was not checked.

Above 300K, Cp - Cv = T V beta^2
K grows: with the thermal expansion of the cells of Fiquet et al. 1999
(beta = 3.08e-5 /K at 300K) and K = (C11+2C12)/3 it is 0.51 J/(K mol
CaO), 1.2% of Cp at 298.15K, close to the spread of the candidates there
(1.4% without the NCrystal 4.4.6 curves), so the validation plot ends at
300K.

The mean change of the phonon energies of each curve that gives the
entropy of NIST-JANAF (`thermo.svg`): at 100, 298.15 and 1000K NCrystal
4.4.6 +7.8%, +7.8%, +0.7%, shell model II -0.8%, +0.5%, -5.9%, phonondb
+4.4%, +5.5%, -1.3%. The harmonic entropy itself is +19.0%, -1.9%,
+10.9% and +9.7% from NIST-JANAF at 100K (file, shell model II,
phonondb, Materials Project). The harmonic entropy at 298.15K is +8.2%
(file), +0.5% (shell model II), +5.9% (phonondb), +5.4% (Materials
Project) from NIST-JANAF.

![Thermodynamics](results/plots/thermo.svg)

### Displacements

Vidal-Valat et al. 1978 (X-ray, single crystal, TDS corrected, 293K):
U(Ca) = 0.00443(13), U(O) = 0.00557(13) Aa^2, from B = 0.35(1) and
0.44(1) Aa^2 (Table 2). On the same page (p. 596) they repeat the
refinement with cut-offs from 0.6 to 1.1 1/Aa in sin(theta)/lambda and
find the B moving by +-5 to 7%, "the inaccuracy of the B values due to
random errors", larger than the quoted errors. The crystals were grown
by arc fusion and quenched to make them mosaic, with "a large number of
lattice defects" (p. 595), and no extinction correction was applied (a
test correction changed the first reflections by 1 to 2%, pp. 595 to
596). sigma below is the quoted error, sigma(6%) 6% of the value. At
293K:

| | Ca | O |
| --- | --- | --- |
| NCrystal 4.4.6 | 0.00562 (+26.8%, +9.4 sigma, +4.5 sigma(6%)) | 0.00636 (+14.1%, +6.2 sigma, +2.3 sigma(6%)) |
| shell model II | 0.00451 (+1.7%, +0.6 sigma, +0.3 sigma(6%)) | 0.00545 (-2.3%, -1.0 sigma, -0.4 sigma(6%)) |
| shell model I | 0.00511 (+15.3%, +2.5 sigma(6%)) | 0.00616 (+10.4%, +1.7 sigma(6%)) |
| phonondb | 0.00502 (+13.2%, +2.2 sigma(6%)) | 0.00605 (+8.5%, +1.4 sigma(6%)) |
| Materials Project | 0.00491 (+10.8%, +1.8 sigma(6%)) | 0.00590 (+5.9%, +1.0 sigma(6%)) |

So the data favour the shell model II, but with the spread of 5 to 7%
the others are 1.0 to 2.5 sigma(6%) off, and the file 2.3 to 4.5.

![msd](results/plots/msd.svg)

Butt et al. 1993 recommend B = 0.35(1) (Ca) and 0.44(1) Aa^2 (O) at
293K from Vidal-Valat et al. and Baldwin and Tompson 1964 (X-ray, not
read): the values of Vidal-Valat et al., so the comparison above holds
for them as it stands, and Baldwin and Tompson did not move the
recommendation. Not shown separately in the plots.

The Uiso of COD 7200686 (0.003(3) and 0.005(3) Aa^2, CaO as a secondary
phase) are not used. Only calculated displacements of CaO (shell models
and other lattice dynamics) were found otherwise.

### Cross sections

No measured total cross sections of CaO were found (see Sources). The
proposed curves change the total cross section of the file by -0.1%,
+0.2%, -0.4% and -2.7% at 1, 2, 4 and 6 Aa at 293K (within 0.3% at 77K),
and the coherent elastic one by +7.1% (1 Aa) and +2.1% (2 Aa) at 293K.
Beyond the Bragg cut-off (5.55 Aa) absorption grows as 1/v and hides the
change of the scattering: the scattering cross section alone of the
proposed file is 9.7%, 9.2% and 9.0% below that of the file at 6, 8 and
10 Aa at 293K (7.5 to 8.6% at 77K), where phonondb is 2.7 to 3.1%, the
Materials Project 3.5 to 4.1% and the shell model I 2.4 to 2.7% below.
So the shell model II gives 6 to 7% less cold-neutron scattering than
every other candidate, from its fewer low-energy phonons (transverse
sound waves 11 to 14% fast, Cv 35 to 42% low below 20K) and its smaller
msd. No measured cross section decides it:

![Total cross sections](results/plots/xs.svg)

## Open issues

- The VDOS (open.json): no candidate agrees with the measurements within
  their uncertainties. Shell model II proposed as the closest, phonondb
  the main alternative. A shell model refitted to Table 1 with the elastic
  constants enforced (or a Born-von Karman fit) could combine the right
  sound waves with the measured optical branches, not made.
- The header update if the curves are kept (open.json).
- The treatment of the misprint at 50K of Gmelin 1969 (open.json).
- No measured inelastic spectrum and no total cross sections of CaO were
  found.

## Scripts

- `scripts/fetch.py`: NCrystal file, COD and Materials Project entries,
  phonondb and Materials Project force constants, NIST-JANAF tables, and
  the transcribed tables (CSV files with provenance).
- `scripts/phonons.py`: phonondb (with and without Born charges) and
  Materials Project with phonopy (VDOS, msd, branches, sound velocities,
  frequencies at the points of Table 1).
- `scripts/shellmodel.py`: shell models I and II (unit conversion, VDOS on
  100^3 meshes, elastic constants, branches, Table 1 frequencies).
- `scripts/produce.py`: the data files (results/ unchanged, output/ the
  proposed file and the candidates).
- `scripts/plots.py`: plots, printed numbers, files for ncrystal-datalib.
