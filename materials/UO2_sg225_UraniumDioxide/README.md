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

## Review of the existing file

The triage of 2026-12-17 asked for the header to say what NCrystal leaves
out (magnetic order below about 30K, the cubic O sites). Its claims were
checked:

- Cell: 5.4682 Aa (Wyckoff) is 0.06% below the 5.47127(8) Aa of
  stoichiometric UO2 at 20C (Leinders et al. 2015, from the abstract, not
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
  ncrystal-extra data file at 300K.
- B. T. M. Willis, "Neutron diffraction studies of the actinide oxides II.
  Thermal motions of the atoms in uranium dioxide and thorium dioxide
  between room temperature and 1100 C", Proc. R. Soc. A 274 (1963) 134,
  https://doi.org/10.1098/rspa.1963.0118: Table 2 (page 138), B of U and
  O with standard deviations at nine temperatures from 20 to 1087C (0.31(4)
  and 0.49(6) Aa^2 at 20C), transcribed and checked against the page. From
  325C the refinement also displaces O along <111> (relaxation parameter
  0.007 to 0.016).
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
differs by more than 1%. The header now gives both measurements. The
higher temperatures (213 to 1087C) are only in Willis 1963, where the
file is 7 to 20% below for U.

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
