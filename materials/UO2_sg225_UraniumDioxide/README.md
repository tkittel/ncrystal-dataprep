# UO2_sg225_UraniumDioxide

A header update with the Materials Project reference (see "Quick fixes" in
`docs/process.md`): the data lines of NCrystal 4.4.6 are kept as they are
(`matutils.with_header`).

## Summary

Changes of `results/UO2_sg225_UraniumDioxide.ncmat` against
UO2_sg225_UraniumDioxide.ncmat of NCrystal 4.4.6:

- **Header** rewritten in the usual style: title with formula, mineral name
  and space group, the phase range (melting point 3138(15)K, Fink et al.
  1977) and the antiferromagnetic order below 30.4K (Huntzicker and Westrum
  1971), the Wyckoff reference with its COD address (COD 9009049 is the copy
  of AMCSD 0011728, so not an additional reference), the cell against that
  of stoichiometric UO2, mp-1597 as compatible, the VDOS curves at 600K
  against those at 300K of the same paper and against the measured
  displacements of Willis 1963 and those recommended by Butt et al. 1993,
  and what NCrystal leaves out: the magnetic
  scattering of the U ions and the anharmonic displacements of O along
  <111> above about 600K. Lines of at most 80 characters.
- **Data lines unchanged**: cell a=5.4682 Aa, density 10.9694 g/cm3, VDOS
  curves of U and O at 600K. No cross section or Bragg edge changes. Hence
  no `nctest_reason`.
- **Tested against the tables of Noguere et al. 2020, Pang et al. 2014
  and Willis 1963** (see Dynamics): the curves of the file are Tables I and
  II of Noguere et al. at 600K (identical above 4 and 7.2 meV), which can
  therefore replace the ncrystal-extra file as the source. Their peaks lie
  within 1 to 3 meV of those Pang et al. measured, but their lowest
  energies follow a Debye temperature of 432K against 386K from the
  measured sound velocities, and the characteristic temperature of Willis
  1963 (377(10)K above 400C) is 6% below that of the file (399K). Kept,
  question in `open.json`.

## Review of the existing file

The triage of 2026-12-17 asked for the header to say what NCrystal leaves
out (magnetic order below about 30K, the cubic O sites). Its claims were
checked:

- Cell: 5.4682 Aa (Wyckoff) is 0.06% below the 5.47127(8) Aa of
  stoichiometric UO2 at 20C (G. Leinders, T. Cardinaels, K. Binnemans and
  M. Verwerft, J. Nucl. Mater. 459 (2015) 135,
  https://doi.org/10.1016/j.jnucmat.2015.01.029, from the abstract, not
  checked against the page) and above the 5.465 Aa of natural uraninite (COD
  1541665, Wasserstein 1951, not stoichiometric UO2: not listed as
  compatible). COD 2310001 is at 993K (5.512 Aa, +0.8%). mp-1597 (DFT) has
  5.4540 Aa (-0.26%). Bragg cross sections differ by 0.24% (uraninite),
  1.19% (mp-1597) and 3.5% (993K) on average
  (`results/plots/structures.svg`).
- U on 4a (m-3m), O on 8c (-43m): both cubic, so harmonic displacements
  are isotropic (no uij), as the triage says.
- VDOS: the curves of Noguere et al. 2020 at 600K, with authors checked
  on Crossref. The paper gives curves from 300 to 1675K, and data files
  with each are in ncrystal-extra (Apache-2.0), from which the 300K file is
  taken (`input/UO2_sg225_UraniumOxide_vdos300K.ncmat`).
- Magnetism: U4+ moments order antiferromagnetically below 30.4K
  (Huntzicker and Westrum 1971: 30.44K, abstract and p. 66, checked
  against the page). Above, the paramagnetic scattering of the U ions remains.
  NCrystal has no magnetic scattering.
- Anharmonicity: Willis 1963 found the O atoms displaced along <111> from
  about 600K (325C) upwards, which an isotropic harmonic model can not
  describe.

## Sources

- COD 9009049 (used), 1541665, 2310001 (CC0), mp-1597 structure (CC BY
  4.0, Materials Project, no phonon DOS for UO2).
- G. Noguere et al., Phys. Rev. B 102 (2020) 134312,
  https://doi.org/10.1103/PhysRevB.102.134312 (VDOS curves), and the
  ncrystal-extra data file at 300K. Tables I and II (pp. 8 to 11), the
  partial DOS of U and O (1/eV) at 300, 350, 420, 600, 900, 1200 and 1675K
  in steps of 0.4 meV up to 80 meV, fitted to inelastic
  neutron scattering of depleted UO2 pellets (IN6 and IN4, ILL) with an ab
  initio prior, are in `input/` (`scripts/fetch.py`, two independent
  transcriptions checked against the page). In Table I the 1675K column
  rises from 8.8 to 10.4 meV in equal steps, which looks interpolated (as
  printed).
- J. W. L. Pang, A. Chernatynskiy, B. C. Larson, W. J. L. Buyers, D. L.
  Abernathy, K. J. McClellan and S. R. Phillpot, "Phonon density of states
  and anharmonicity of UO2", Phys. Rev. B 89 (2014) 115132,
  https://doi.org/10.1103/PhysRevB.89.115132: phonon energies and
  linewidths of a single crystal along [001], [110] and [111] at 295 and
  1200K (Tables A1 to A3, 115 rows), in `input/` (`scripts/fetch.py`, two
  independent transcriptions checked against the page), and the peaks of
  their neutron weighted PDOS of a sintered sample (text of p. 3: 12, 21,
  33, 56 and 72 meV and a cut-off at 81 meV at 295K, 11, 19, 30, 55 and 70
  meV at 1200K). In Table A1 the TA point at (0.8,0.8,0) is 19.8(1) meV at
  1200K, above its 18.26(7) meV at 295K, while all neighbours soften by
  0.6 to 1.1 meV: probably a misprint, left out here.
- B. T. M. Willis, "Neutron diffraction studies of the actinide oxides II.
  Thermal motions of the atoms in uranium dioxide and thorium dioxide
  between room temperature and 1100 C", Proc. R. Soc. A 274 (1963) 134,
  https://doi.org/10.1098/rspa.1963.0118: Table 2 (page 138), B of U and
  O with standard deviations at nine temperatures from 20 to 1087C (0.31(4)
  and 0.49(6) Aa^2 at 20C), and the characteristic temperature 377(10)K
  of UO2 above 400C (p. 143), in `input/` (`scripts/fetch.py`, two
  independent transcriptions checked against the page). From 325C the
  refinement also displaces O along <111> (relaxation parameter 0.007 to
  0.016).
- N. M. Butt, J. Bashir and M. Nasir Khan, "Compilation of temperature
  factors of cubic compounds", Acta Cryst. A49 (1993) 171,
  https://doi.org/10.1107/S0108767392006974: Table 1 (page 172), row UO2,
  recommended B at 293K of U 0.22(1) and O 0.43(1) Aa^2 (mean 0.25(1),
  Debye temperature 400(8)K), combined from Ahmed et al. 1977 (J. Nucl.
  Mater. 68, 365), Faber and Lander 1976 (Phys. Rev. B 14, 1151) and Rouse,
  Willis and Pryor 1968 (Acta Cryst. B24, 117), with and without
  correction for thermal diffuse scattering. The three studies were not
  read. In `input/butt1993_table1_uo2.csv`.
- J. K. Fink, "Tables of thermodynamic and transport properties of UO2",
  report ANL-CEN-RSD-82-3 (1982), https://doi.org/10.2172/7086620: tables
  from the recommended equations of Fink et al. (no new measurements),
  first row (298K, page 1 of the tables): Cp 63.597, Cv 62.899 J/(K mol),
  volume expansion coefficient 2.1711e-5/K, isothermal compressibility
  4.9532e-12/Pa, density 10970 kg/m3. In `input/fink1982_298K.csv`.
- J. K. Fink, M. G. Chasanov and L. Leibowitz, "Thermophysical properties
  of thorium and uranium systems for use in reactor safety analysis",
  report ANL-CEN-RSD-77-1 (1977), https://doi.org/10.2172/5291605: melting
  point 3138(15)K (Latta and Fryxell) and Cp at 298K, 63.6 J/(K mol).
- CODATA Key Values for Thermodynamics (J. D. Cox, D. D. Wagman and V. A.
  Medvedev, 1989): standard entropy 77.03(20) J/(K mol).
- J. J. Huntzicker and E. F. Westrum, J. Chem. Thermodyn. 3 (1971) 61,
  https://doi.org/10.1016/S0021-9614(71)80067-8: Neel temperature 30.44K,
  Table 2 (smoothed Cp and S from 5 to 350K, cal/(K mol UO2)), transcribed
  and checked against the page, converted with 1 cal = 4.184 J. The 30K
  row (in the transition, Cp printed in parentheses, no S) is left out.
  Their resolution of Cp (pp. 69 to 73): magnons below TN, an excess from
  TN to about 120K (short-range magnetic order, coupling of the U4+
  triplet to the lattice), and above 120K harmonic lattice (from the
  dispersion of Dolling et al.), crystal-field part (0.38 cal/(K mol) at
  300K) and Cp - Cv (Grueneisen parameter 2.1, expansivity
  25.4e-6/K at 298K) within 1% of the measured Cp.
- EXFOR (EXFOR of 2026-09-08): `ncdataprep exfor
  'UO2|U-O2|URANIUM.?DIOX|URANIUM OXIDE' --process '' --emax 1` (134
  subentries, nearly all of Pu or U isotopes in oxide samples) and
  `'92-U-(OXI|CMP)' --emax 1` (3 subentries): Rodriguez et al. 1967
  (30168002, sintered, 1.3 to 82 meV), Beshai 1966 (20161004, sintered,
  digitised from a figure, not corrected for the resolution) and Adib et
  al. 1982 (30636004, powder, 293 and 483K). The U metal of Adib et al.
  (30636002) checks their normalisation.

## Structure

Unchanged: Wyckoff (1963), a=5.4682 Aa.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves at 600K are kept. Against the curves at 300K of the same
paper and the measurements:

![VDOS](results/plots/vdos.svg)

| | NCrystal 4.4.6 (600K) | Noguere et al. 300K | measured |
| --- | --- | --- | --- |
| mean energy U, O | 17.4, 46.2 meV | 18.6, 46.5 meV | |
| msd U at 293.15K | 0.00272 Aa^2 (-31%) | 0.00249 Aa^2 (-37%) | 0.0039(5) Aa^2 (Willis 1963) |
| msd O at 293.15K | 0.00605 Aa^2 (-3%) | 0.00600 Aa^2 (-3%) | 0.0062(8) Aa^2 (Willis 1963) |
| msd U at 293K | 0.00272 Aa^2 (-2.3%, -0.5 sigma) | 0.00249 Aa^2 (-10.6%, -2.3 sigma) | 0.00279(13) Aa^2 (Butt et al. 1993) |
| msd O at 293K | 0.00605 Aa^2 (+11.1%, +4.8 sigma) | 0.00600 Aa^2 (+10.1%, +4.4 sigma) | 0.00545(13) Aa^2 (Butt et al. 1993) |
| S + R ln3 at 298.15K | 77.25 J/(K mol) (+0.3%) | 75.72 J/(K mol) (-1.7%) | 77.03 J/(K mol) (Huntzicker and Westrum, as CODATA 77.03(20)) |
| Cv at 298.15K | 61.77 J/(K mol) | 61.50 J/(K mol) | Cp 63.60 J/(K mol) (Huntzicker and Westrum, Fink et al. 63.6) |
| Cv at 298K | 61.76 J/(K mol) (-1.8%) | 61.49 J/(K mol) (-2.2%) | Cv 62.90 J/(K mol) (Fink 1982, Cp 63.60) |
| scattering at 293.15K, 1 meV | | -1.7% | |

![msd](results/plots/msd.svg)

msd against all of Table 2 of Willis 1963, as file/measured (with the
standard deviation of the measurement):

| T [C] | 20 | 213 | 325 | 455 | 608 | 763 | 908 | 995 | 1087 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U, 600K curves | 0.69(13) | 0.93(5) | 0.85(4) | 0.86(3) | 0.80(3) | 0.88(4) | 0.83(3) | 0.81(4) | 0.81(4) |
| U, 300K curves | 0.64 | 0.85 | 0.77 | 0.79 | 0.73 | 0.80 | 0.76 | 0.74 | 0.74 |
| O, 600K curves | 0.98(12) | 0.97(4) | 1.00(3) | 1.00(3) | 1.00(2) | 0.96(5) | 0.95(3) | 0.97(5) | 0.93(5) |

O agrees within 3% up to 608C. U is below the measurement at every
temperature, by 7 to 31% (1.4 to 8 standard deviations), 15% at 325C
(598K, about the temperature of the curves). This holds over the whole
table, not only at 20C. The data file keeps the curves of 600K and the
cell of room temperature at all temperatures, so far above 600K it misses
the further softening and expansion: the ratios there (U 0.81 to 0.88, O
0.93 to 0.97) are lower bounds of what curves for those temperatures would
give, not a test of the 600K curves. From 325C the B of O comes from a
refinement with O displaced along <111>, so it is not a plain isotropic
msd. The U deficit is not changed in a header-only pass: the header gives
the 20C values, and the deficit is stated here and on the validation page.

Butt et al. 1993 recommend for 293K B = 0.22(1) Aa^2 for U and 0.43(1)
Aa^2 for O (msd 0.00279(13) and 0.00545(13) Aa^2), from three later
diffraction studies, one of them a reanalysis by Willis and coworkers
(Rouse, Willis and Pryor 1968). Both are well below Willis 1963 at 20C
(0.31(4) and 0.49(6) Aa^2): U by 2.2 and O by 1 standard deviation of
the 1963 values. Against the recommended values the 600K curves are 2%
below for U (0.5 standard deviations) and 11% above for O (4.8), the 300K
curves 11% below for U and 10% above for O. So at room temperature the U
deficit rests on Willis 1963 alone, and the measurements disagree with
each other by more than their stated errors. The recommendation again
favours the 600K curves over those at 300K for U, and for O neither set
differs by more than 1%. The header gives both measurements. The
higher temperatures (213 to 1087C) are only in Willis 1963, where the
file is 7 to 20% below for U.

Willis 1963 also gives one characteristic temperature from the mean of m
B over the atoms (his eq. (3), with T replaced by the reduced temperature
T (V/V0)^(2 gamma), gamma 1.7, for the thermal expansion): 377(10)K above
400C. Recomputed from his Table 2, eq. (3) gives 364 to 377K with T and
377 to 393K with the reduced temperature (expansion 3.24e-5/K, p. 136)
from 455 to 1087C. The same equation gives 399K for the 600K curves at
every temperature (415K for the 300K curves), 6% above his value (about 2
standard deviations), and at 293K 400K, the 400(8)K Butt et al. 1993
derive from their recommended B (their mean B is the same mass weighted
mean).

### Partial DOS of Noguere et al. 2020

The curves of the file are those of Tables I and II of Noguere et al. at
600K, and the ncrystal-extra file those at 300K: above the first point of
the data file (4 meV for U, 7.2 meV for O) they agree to 5e-7 of the
maximum. Below, the data file has the E^2 law of NCrystal from that
point, the tables have their own points from 0.4 meV. The full tables
give a slightly larger msd at 293K (600K: U 0.00277, O 0.00610 Aa^2, file
0.00272 and 0.00604, +1.8% and +1.0%). Mean energies and msd at 293K of
the full tables:

| T [K] | 300 | 350 | 420 | 600 | 900 | 1200 | 1675 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U mean energy [meV] | 18.56 | 18.35 | 18.05 | 17.39 | 16.52 | 15.70 | 14.54 |
| O mean energy [meV] | 46.48 | 46.40 | 46.35 | 46.22 | 45.66 | 45.04 | 44.49 |
| U msd at 293K [Aa^2] | 0.00252 | 0.00257 | 0.00264 | 0.00277 | 0.00295 | 0.00314 | 0.00356 |
| O msd at 293K [Aa^2] | 0.00604 | 0.00609 | 0.00629 | 0.00610 | 0.00629 | 0.00649 | 0.00684 |

So the tables, published with the paper, can replace the ncrystal-extra
file as the source of the curves (`open.json`).

### Phonon dispersion of Pang et al. 2014

The file has VDOS curves only, so no branch can be compared. Its curves
are tested against the measured dispersion in three ways.

Peaks. The neutron weighted PDOS Pang et al. measured has peaks at 12,
21, 33, 56 and 72 meV at 295K (11, 19, 30, 55 and 70 meV at 1200K), which
they relate to the TA, LA, TO1, TO2 and LO2 zone boundaries. The curves
(meV):

| | U peaks | O peaks | O upper edge (1% of max) |
| --- | --- | --- | --- |
| file (600K curves) | 12.0, 19.2, 30.0 | 32.0, 41.6, 47.6, 55.2, 69.2 | 79.6 |
| 300K curves | 12.4, 16.8, 20.0, 30.8 | 32.0, 42.4, 47.2, 55.6, 69.6 | 79.6 |

The peaks of the 600K curves are those of Pang et al. at 1200K rather than
295K, 1 to 3 meV (5 to 9%) below the 295K values from 20 to 72 meV.

Softening. E(1200K)/E(295K) - 1, mean over the points of each branch
(without the flagged TA point): TA -6.6% (11 points), LA -5.7% (14), TO1
-3.8% (13), LO1 -4.5% (17), TO2 -3.3% (9), LO2 -0.1% (16). The mean energy
of the U curves of Noguere et al. falls by 15.4% from 300 to 1200K (6.3%
from 300 to 600K), that of O by 3.1%. The acoustic branches, which hold
most of the U weight, soften by 6 to 7%, so the U curves soften about
twice as much with temperature as the measured phonons.

Sound velocities. Fits E = c1 q + c3 q^3 to the points up to 0.4 r.l.u.
at 295K give C11 = 385, C12 = 176 and C44 = 72 GPa (LA [001], TA [001],
LA [110], with the density of the file. TA [110] gives 77 GPa, so it is
polarised along [001]), a mean sound velocity of 3095 m/s and a Debye
temperature at 0K of 386K. The curves of the file follow 432K below 6 meV
(the 300K curves 448K), so they have about 30% too little weight at the
lowest energies. With that weight restored below 6 meV, the msd of U at
293K would rise by about 5% and that of O by 3%. The Debye temperature of
the heat capacity at 0K of the file (432K, set by the E^2 law below its
first point) is not testable by calorimetry: below 30K the measured Cp
is magnetic.

![Heat capacity and entropy](results/plots/thermo.svg)

Heat capacity and entropy against Table 2 of Huntzicker and Westrum 1971
(per mol UO2. The plot is per mol of atoms, its entropy less R ln3 per mol
UO2 from 120K only):

| T [K] | 10 | 20 | 35 | 50 | 80 | 120 | 200 | 298.15 | 350 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/Cp - 1, 600K curves | -0.712 | -0.694 | -0.444 | -0.188 | -0.044 | -0.002 | -0.005 | -0.029 | -0.045 |
| Cv/Cp - 1, 300K curves | -0.744 | -0.735 | -0.496 | -0.242 | -0.079 | -0.022 | -0.014 | -0.033 | -0.048 |
| (S + R ln3)/S - 1, 600K curves | | | | | | +0.019 | +0.010 | +0.003 | -0.002 |
| (S + R ln3)/S - 1, 300K curves | | | | | | -0.016 | -0.015 | -0.017 | -0.020 |

Below 120K the measured Cp is mostly magnetic (magnons, the transition at
30.44K, the excess to about 120K): the deficit of the harmonic Cv there
says nothing about the phonons. Above 120K Huntzicker and Westrum account
for Cp within 1% by lattice, crystal-field (2.5% of Cp at 300K) and Cp -
Cv (about 1.6% at 300K from their Grueneisen parameter and expansivity)
parts, so a harmonic Cv about 4% below Cp is expected at 300K. The tables
of Fink 1982 give Cp - Cv = 1.1% of Cp at 298K (Cv 62.90 J/(K mol), from
the recommended expansion and compressibility), which with the
crystal-field part puts the harmonic Cv 3.6% below Cp. Both sets of curves
are within 1 to 2% of that (600K curves 2.9% below Cp, 300K curves
3.3%), which this split can not resolve.
The entropy adds R ln3 (9.13 J/(K mol)) for the triplet ground state of
U4+, released by the magnetic order and the excess heat capacity, and
leaves out the small entropy of the excited crystal-field levels. With it
the 600K curves are 0.3% above at 298K and the 300K curves 1.7% below,
which favours the 600K curves, as the U msd does. Neither comparison
tests the 600K curves at 600K: the measurements stop at 350K.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of sintered UO2 at room temperature: Rodriguez et
  al. 1967 1.3% below on average from 2.05 to 82 meV (scatter 4%, Bragg
  edges at the right energies), 7.2% above below the Bragg cut-off (2.05
  meV, 6.31 Aa, scatter 1.7%). NCrystal leaves out the paramagnetic
  scattering of the U ions, and the sample (10.45 g/cm3, 95% of the crystal
  density) may scatter from its pores. Beshai 1966 12% above on average,
  with a scatter of 20%, mostly at the Bragg edges (no resolution
  correction).
- the powder of Adib et al. 1982 on request: 23% below above 0.1 eV and
  erratic below, while their U metal (30636002) is 1.5% below free U atoms
  above 0.1 eV. The powder normalisation is in doubt.
- msd: Willis 1963 from 20 to 1087C and Butt et al. 1993 at 293K, for U
  and O.
- heat capacity and entropy: Huntzicker and Westrum 1971 from 5 to 350K
  (per mol UO2, divided by 3), with comments on the magnetic and
  crystal-field parts and R ln3.
- the curves at 300K as an extra data file, with their reason.
- the VDOS (the measured spectra are only in figures).

![EXFOR](results/plots/xs_exfor.svg)

Missing: heat capacities and entropies above 350K (where the 600K curves
apply), and a measured phonon spectrum in numbers.
`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- The msd of U is 7 to 31% below Willis 1963 at all his temperatures,
  15% at 598K, but only 2% below the value Butt et al. 1993 recommend at
  293K from three later studies, while O is 11% above that. The
  measurements disagree among themselves. A new VDOS is outside a
  header-only pass.
- The curves have too little weight below 6 meV against the sound
  velocities of Pang et al. 2014 (Debye temperature 432K against 386K),
  and their peaks are 1 to 3 meV below those measured at 295K. Correcting
  the low energies would raise the msd of U by about 5% (towards Willis
  1963) and of O by 3% (away from Butt et al. 1993). Kept, question in
  `open.json`.
- The source of the curves: Tables I and II of Noguere et al. 2020 hold
  them (and those of five more temperatures), so the ncrystal-extra file
  is not needed as a source (`open.json`).
