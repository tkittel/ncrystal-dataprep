# MgCO3_sg167_MagnesiumCarbonate

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error that needs a quick fix was found. The cell of the file, c=15.002
  Aa, is that of COD 9007692, while the paper it comes from (Maslen et al.
  1995) prints c=15.007(2) Aa: 0.03% in the Bragg edges along c.
- **Proposed, not applied**
  (`output/MgCO3_sg167_MagnesiumCarbonate.ncmat`): the same structure with
  the cell of the paper, the measured shapes of the anisotropic
  displacements (uij) of all three sites (the file has none, while O is
  strongly anisotropic), other VDOS curves, the phase range up to the
  decomposition at about 680K (the file says 623K, without a source), and
  a header following `docs/ncmat_style.md`. Two sets of VDOS curves from
  the same force constants of the Materials Project (mp-5348) are the
  candidates: A with the non-analytic term from its Born charges (in the
  output file) and B without it
  (`output/MgCO3_sg167_MagnesiumCarbonate_mp_nonac.ncmat`). Neither agrees
  with all measurements, and the choice between them is left to the
  maintainers (`open.json`). The validation page is written for A as the
  data file, with B and the curves of phonondb as extra data files.
- The VDOS curves of the file are much too soft at low energies: their
  harmonic heat capacity is 31% above the measured Cp at 50K and 11% at
  100K, and the measured entropy implies phonon energies 5.5% above those
  of the curves at room temperature. A and B are 6.9% and 4.8% above Cp
  at 50K, both 1.9% at 100K, and within 0.5% by the entropy. The trade-off
  between A and B is set out under Validation.
- Header problems of the file, to fix with any change of it: dead phonondb
  address, Togo and Tanaka 2015 without DOI, a third author (Kolesnikov)
  wrongly given for the OCLIMAX paper, a line of 81 characters, the name
  of a tool which no longer exists, "Maslen, E. N., et al." for four
  authors, the start of the VDOS grids at 18.0 and 18.75 meV not stated, O
  written at (0,x,1/4) instead of (x,0,1/4) of the CIF file (same orbit
  18e, so no change of the structure), and the phase range of 0 to 623K.

## Review of the existing file

Structure: COD 9007692 (via AMCSD 0009893) is the synchrotron X-ray
refinement of Maslen, Streltsov, Streltsova and Ishizawa (Acta Cryst. B51
(1995) 929, 295K, Table 2 and 3, read in the original). The COD entry has
c=15.002 Aa, the paper a=4.632(1) and c=15.007(2) Aa in the abstract and in
Table 2: a typo of the database entry (to be listed in UPSTREAM_ERRORS.md).
Positions and uij of the entry agree with the paper (O at x=0.27748, U11,
U22, U33, U13 of O 0.00548, 0.0077, 0.0096, -0.00057 Aa^2). Other
refinements give c between 15.016 and 15.023 Aa (table under Sources), so
the paper value is itself at the low end, and the entry 0.03% lower still.
The density of the file, 3.0136 g/cm3, follows from its cell (3.0126 with
the cell of the paper).

The file lists O at (0,0.27748,1/4), an equivalent position of the orbit
18e (the CIF has (0.27748,0,1/4)): the same structure, but uij taken from
the CIF would need transforming for it, so the proposed file uses the CIF
position. The file has no uij at all, while the O site is strongly
anisotropic in every measurement and calculation (anisotropy 0.73 to 0.89
measured, 0.70 to 0.79 calculated, `matutils.anisotropy`), and Mg clearly
so (0.19 to 0.34 measured).

Phase range: the file says 0 to 623K. With the Gibbs energy of formation of
magnesite of Robie and Hemingway 1995 and those of MgO (NIST-JANAF Mg-008)
and CO2 (C-095), the reaction MgCO3 -> MgO + CO2 has zero Gibbs energy at
about 680K under 1 bar of CO2 (`produce.decomposition()`). In air, with
much less CO2, decomposition is possible at lower temperatures, and
kinetics decide where it is seen (Markgraf and Reeder refined magnesite at
773K). No source for 623K was found.

VDOS: phonondb entry mp-5348 of 2018 through OCLIMAX (by K. Ramic),
starting at 18.75 meV (C) and 18.0 meV (Mg, O) with the E^2 extrapolation
of NCrystal below. Its msd at 293K are C 0.00560, O 0.00749, Mg 0.00624
Aa^2, its heat capacity is far above the measured one at low temperatures
(Validation). The curves have no LO-TO splitting, as OCLIMAX did not use
the Born charges.

mp-5348 (DFT, a=4.641, c=14.887 Aa) is cited and compatible: its Bragg
cross section differs from that of the proposed file by 1.2% on average
from 0.5 to 6 Aa, mostly from the 0.8% shorter c.

EXFOR (2026-09-08 copy): no total cross sections of MgCO3 or magnesite
(searches for MGCO3, MG-C-O3, MAGNESITE, 12-MG-CMP and CARBONAT: the
carbonate entries are other compounds or absorption measurements). NIST-JANAF
has no table of MgCO3.

## Sources

| Source | T | a, c [Aa] | uij | used for |
| --- | --- | --- | --- | --- |
| Maslen et al. 1995 (COD 9007692), synchrotron, sphere, no significant extinction | 295K | 4.632, 15.007 (COD 15.002) | yes | structure, uij shapes, msd |
| Markgraf and Reeder 1985 (COD 9000971-9000975, Tables 1 and 4), natural crystal, Mo Ka, no extinction or absorption correction | 297, 473, 573, 673, 773K | 4.635, 15.019 at 297K | yes | msd, uij, cells |
| K. D. Oh, Morikawa, Iwai and Aoki 1973 (COD 9000380), synthetic crystal | not stated | 4.637, 15.023 | yes | compared only |
| Maslen et al. 1993 (COD 2101057) | room | 4.633, 15.023 | no | compatible |
| Graf 1961 (COD 9000096), Ross 1997 (COD 9001849), Bromiley 2007 (COD 9010210) | room | 15.016-15.019 | no | not used |
| mp-5348 (Materials Project) | DFT | 4.641, 14.887 | | compatible |

Phonons:

- phonondb mp-5348 (PBEsol, hexagonal cell of 30 atoms, 2x2x1 supercell,
  Born charges and dielectric constant), entry in the NIMS Materials Data
  Repository https://mdr.nims.go.jp/datasets/461961af-f73e-4665-9e6e-2c17a2b0bb4b
  (CC BY 4.0).
- Materials Project mp-5348: force constants (pheasy, 3x3x3 supercell of
  the rhombohedral cell) and the Born charges and dielectric constant of
  the same phonon document (CC BY 4.0). Its own phonon DOS agrees with the
  curves made here with the non-analytic term (Cv at 50K 4.729 against
  4.74 J/(K mol), 4.648 without it), so the Materials Project uses the
  force constants with the Born charges.

Measurements:

- Heat capacity and entropy: Hemingway, Robie, Fisher and Wilson 1977
  (synthetic magnesite, adiabatic calorimetry 13 to 380K, Table 6,
  smoothed, S(298.15K) = 65.09(13) J/(K mol)), Robie and Hemingway 1994
  (natural crystals from Brazil, (Mg0.991Fe0.005Ca0.003Mn0.001)CO3,
  smoothed values for MgCO3 from the corrected data, Table 5, S(298.15K) =
  64.98 J/(K mol)), Robie and Hemingway 1995 (evaluation, 298.15 to 1000K,
  with the Gibbs energy of formation, starting from the 298.15K values of
  the 1977 table). All open (USGS). The 1994 Cp is 3.9 to 4.0% above the
  1977 one at 40 and 50K, 3.9 to 4.8% below at 25 and 30K and within 1%
  from 70K on. Only the smoothed tables are used. Table 3 of 1977 lists 90
  measured points while the text says 88: two of them (46.07 and 55.68K)
  are 14 to 16% above the smoothed table and were presumably left out,
  all others are within 1.4% of it. The Gibbs energy function of the 1994
  table is misprinted at 80K (1.28 for 1.38) and probably at 140K (not
  used here).
- Elastic constants: Sanchez-Valle, Ghosh and Rosa 2011 (Brillouin
  spectroscopy, magnesite from Brumado, Table 1, column Sid0, open through
  the ETH repository). They agree with Yang et al. 2014 within 2% (C12
  2%) and with Humbert and Plicque 1972 within 4% except C44 (7%), as
  compiled by Pennacchioni 2022 (Chen et al. 2006 differ more and have no
  chemical analysis).
- Displacements: the CIF files above (uij as given in COD, no standard
  uncertainties there). For Markgraf and Reeder 1985 the beta_ij of Table
  4 (p. 593, anisotropic refinements) with the cells of Table 1 (p. 591)
  are in `input/`: converted to uij they agree with the COD entries within
  0.00001 Aa^2 at all five temperatures, and give the errors of the Ueq
  (0.0002 Aa^2 for Mg and O, 0.0003 to 0.0005 for C). The caption of Table
  4 says Aa^2, but the values are the dimensionless beta_ij of its
  footnote. Two printed oddities: beta11 of C at 500 C is 0.01360(6), an
  error ten times smaller than all others (probably 0.0136(6)), and in the
  rigid-body columns (not used) beta11 of Mg at 200 C is 0.0027(3), where
  the anisotropic value 0.0087(3) and the neighbouring temperatures
  suggest 0.0087. The crystal is natural magnesite from Brumado
  (Mg0.984Mn0.008Fe0.007Ca0.001CO3).
- Phonon dispersion: Stekiel, Girard, Nguyen-Thanh, Bosak, Milman and
  Winkler 2019 measured the transverse acoustic branch along Gamma-F of
  synthetic magnesite by inelastic X-ray scattering at ambient conditions
  (Fig. 2, five points, figure only, no table). The text (p. 5) gives the
  lowest energy at F as 22.4 meV, against 21.1 meV of their own
  calculation (CASTEP, Wu-Cohen GGA). F is the end of Gamma-D here
  (rhombohedral (1/2,0,1/2), hexagonal (1/2,0,2) in the paper). Only this
  number is used, no points read off the figure.
- No inelastic spectrum or neutron diffraction displacements of magnesite
  were found. Raman and infrared frequencies at Gamma are in the
  literature, but no open tabulation was used.

## Structure

The proposed file keeps the structure of the file (Maslen et al. 1995,
the reference refinement: synchrotron data, sphere, no significant
extinction) with the c of the paper, 15.007 Aa. O at (0.27748,0,1/4) as in
the CIF file. The uij are those of the paper for all three sites (the
shapes only are used): Mg U11=U22=0.00623, U33=0.0075, U12=U11/2 (site
-3), C U11=U22=0.0056, U33=0.0059, U12=U11/2 (site 32, anisotropy 0.053,
just above `matutils.ANISO_THRESHOLD`), O U11=0.00548, U22=0.0077,
U33=0.0096, U12=U22/2, U13=-0.00057, U23=2 U13 (site 2 along a). The
relations follow from the site symmetries and hold in the CIF values.

Bragg cross sections (`plots/structures.svg`, with the dynamics of the
proposed file): Markgraf and Reeder at 297K and Oh et al. differ from the
proposed structure by 0.4% on average from 0.5 to 6 Aa. C-O 1.285 Aa, Mg-O
2.101 Aa.

![structures](results/plots/structures.svg)

## Dynamics

`scripts/phonons.py` runs phonopy on both calculations, with and without
the non-analytic term, in the hexagonal setting of the CIF files (Mg at
0,0,0, C at 0,0,1/4, O at x,0,1/4, with the rhombohedral cell of the Materials
Project converted to the obverse hexagonal cell). No imaginary modes.
VDOS per element and per principal axis of the uij of each site in
`output/vdos_*.txt`, msd on 15^3 to 27^3 meshes extrapolated in 1/mesh,
branches along Gamma-Z [xi,xi,xi], Gamma-A [0,xi,0] and Gamma-D [xi,0,xi]
(reciprocal vectors of the rhombohedral cell, as used for corundum) at
steps of 0.01, followed through crossings by eigenvector overlap.

| Candidate | msd Mg, C, O at 293K [Aa^2] | anisotropy Mg, C, O |
| --- | --- | --- |
| NCrystal 4.4.6 (OCLIMAX) | 0.00624, 0.00560, 0.00749 | (no uij) |
| A: Materials Project, Born charges | 0.00582, 0.00484, 0.00653 | 0.09, 0.17, 0.70 |
| phonondb, Born charges | 0.00579, 0.00488, 0.00662 | 0.14, 0.21, 0.73 |
| B: Materials Project, no LO-TO term | 0.00543, 0.00448, 0.00616 | 0.14, 0.25, 0.76 |
| phonondb, no LO-TO term | 0.00542, 0.00456, 0.00629 (phonopy) | 0.20, 0.29, 0.79 |
| Maslen et al. 1995 (Ueq, 295K) | 0.00666, 0.00570, 0.00735 | 0.19, 0.05, 0.73 |
| Markgraf and Reeder 1985 (Ueq, 297K) | 0.00535, 0.00577, 0.00688 | 0.30, 0.02, 0.86 |

(msd of the data files from NCrystal, the extrapolated phonopy values
agree within 0.3%.) The mean phonon energies are the same in all four
phonopy calculations within 0.5% (Mg 37.9, C 126.0, O 66.5 to 66.9 meV). The
calculations give O the measured shape (U33/U11 1.66 to 1.84 against
1.75 Maslen, 1.98 Markgraf) but Mg and C nearly the reverse of the
measurements: C more anisotropic (0.17 to 0.29 against 0.02 to 0.05), Mg
less (0.09 to 0.20 against 0.19 to 0.30). The proposed file takes the
measured shapes.

The non-analytic term softens both calculations: it raises the msd by 5
to 8%. For phonondb this brings the acoustic velocities closer to those
of the elastic constants (rms deviation 6% against 11% without it), for
the Materials Project it makes the transverse waves along Gamma-A and
Gamma-D 20 to 25% too slow (rms 15% against 9%). The files use the
method of Gonze for the term (the phonopy default). With the method of
Wang et al. instead (a phonopy option), the two transverse branches of
the Materials Project along Gamma-A and Gamma-D at xi=0.02 and 0.05 stay
within 2.4% of those without the term (Gonze: 20 to 34% lower), and the
longitudinal one is 4 to 7% lower (Gonze: 6 to 10%). Both methods give
the same LO-TO splitting at Gamma (within 0.001 THz at xi=1e-4, where
the term shifts modes by up to 3.9 THz), so the change of the acoustic branches
comes from how the term is combined with these force constants, not from
the splitting itself.

![vdos](results/plots/vdos.svg)

## Validation

Heat capacity and entropy against Hemingway et al. 1977 (per mol of atoms,
`plots/heatcapacity.svg`), Cv/Cp-1:

| Candidate | 20K | 30K | 50K | 100K | 200K | 298.15K | dE/E from S, 298.15K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +102% | +51% | +31% | +10.6% | +2.8% | +0.4% | +5.5% |
| A: Materials Project, Born charges | +41% | +8.9% | +6.9% | +1.9% | -0.3% | -1.3% | +0.5% |
| phonondb, Born charges | +44% | +17% | +13% | +4.2% | +0.3% | -1.1% | +1.6% |
| B: Materials Project, no LO-TO term | +4.5% | -3.8% | +4.8% | +1.9% | -0.2% | -1.3% | +0.4% |

Against Robie and Hemingway 1994 (natural crystals), Cv/Cp-1, and the
Debye temperature at 0 K of the curves (from Cv/T^3 at 1K), against 744K
from the elastic constants of Sanchez-Valle et al. 2011:

| Candidate | 25K | 30K | 40K | 50K | 70K | 100K | theta0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +72% | +58% | +35% | +26% | +17% | +10.5% | 612K |
| A: Materials Project, Born charges | +20.7% | +13.4% | +4.3% | +2.9% | +2.6% | +1.8% | 620K |
| phonondb, Born charges | +28% | +22% | +11.8% | +8.9% | +6.5% | +4.1% | 684K |
| B: Materials Project, no LO-TO term | -0.9% | +0.1% | -0.6% | +0.9% | +2.2% | +1.8% | 809K |

B is within -1.5 to +2.2% of this data set from 25 to 340K, and within
-5.7 to +4.8% of that of Hemingway et al. from 25 to 100K. Below 70K the
two data sets differ by -4.8 to +4.0%, as much as B differs from either.
The Debye temperatures order the low-energy modes as the transverse
sound velocities do (below): A has 1.73 times the low-energy VDOS of the
elastic constants ((744/620)^3), B 0.78 times.

Below 20K the measured Cp falls below the Debye heat capacity of the
elastic constants (0.189 against 0.169 J/(K mol MgCO3) at 20K), so the
15 and 20K values are less reliable than the rest. With Robie and
Hemingway 1995 the entropy implies phonon energies 1.8% and 5.7% below
those of A at 600 and 1000K (B 1.9% and 5.8%, thermal expansion,
metastable above 680K).

Cp - Cv = T V beta^2 K, with the volume expansion of the cells of
Markgraf and Reeder 1985 (Table 1: 2.85(57)e-5/K from 24 to 200 C,
3.92e-5/K from 200 to 400 C) and the Reuss bulk modulus of the elastic
constants of Sanchez-Valle et al. 2011 (112 GPa), is 1.0% of Cp at
298.15K and 2.7% at 600K. Cv/(Cp - (Cp - Cv)) - 1:

| Candidate | 298.15K (Hemingway et al. 1977) | 600K (Robie and Hemingway 1995) |
| --- | --- | --- |
| NCrystal 4.4.6 | +1.4% (Cv/Cp-1 +0.4%) | -1.5% (-4.2%) |
| A: Materials Project, Born charges | -0.3% (-1.3%) | -2.1% (-4.7%) |
| phonondb, Born charges | -0.0% (-1.0%) | -2.1% (-4.7%) |
| B: Materials Project, no LO-TO term | -0.3% (-1.3%) | -2.1% (-4.7%) |

With the Cp - Cv term the three phonopy candidates match the room
temperature heat capacity within 0.3%. The error of the expansion
coefficient (20%) makes that of Cp - Cv about 40%, so the term does not
separate them. With beta proportional to Cv (a constant Grueneisen
parameter), Cp - Cv exceeds the largest difference between the Cv of A,
B and phonondb above about 210K (0.56% of Cv against 0.54% at 210K), so
the heat capacity plot of the validation page ends there.

![heat capacity](results/plots/heatcapacity.svg)

Displacements (`plots/msd.svg`), msd/Ueq-1 of the data files against
Maslen et al. 1995 at 295K (Mg, C, O):

| Candidate | Maslen 295K |
| --- | --- |
| NCrystal 4.4.6 | -6%, -1%, +2% |
| A: Materials Project, Born charges | -12%, -15%, -11% |
| phonondb, Born charges | -13%, -14%, -9% |
| B: Materials Project, no LO-TO term | -18%, -21%, -16% |

and against Markgraf and Reeder 1985 (Table 4, Mg, C, O):

| Candidate | 24C (297K) | 200C (473K) | 300C (573K) | 400C (673K) | 500C (773K) |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +18%, -2%, +10% | +22%, +13%, +22% | +18%, +14%, +21% | +11%, +12%, +14% | +4%, +7%, +9% |
| A: Materials Project, Born charges | +10%, -15%, -4% | +14%, -4%, +5% | +10%, -3%, +4% | +3%, -5%, -2% | -4%, -9%, -6% |
| phonondb, Born charges | +10%, -15%, -3% | +13%, -3%, +7% | +9%, -2%, +6% | +3%, -4%, 0% | -4%, -8%, -5% |
| B: Materials Project, no LO-TO term | +3%, -22%, -10% | +6%, -12%, -1% | +2%, -11%, -2% | -4%, -13%, -8% | -11%, -17%, -12% |
| Ueq measured [Aa^2] | 0.00535, 0.00577, 0.00688 | 0.00780, 0.00734, 0.00931 | 0.00965, 0.00859, 0.01123 | 0.01197, 0.01010, 0.01383 | 0.01465, 0.01204, 0.01660 |
| error [Aa^2] | 0.00020, 0.00047, 0.00022 | 0.00020, 0.00036, 0.00022 | 0.00020, 0.00036, 0.00020 | 0.00020, 0.00036, 0.00023 | 0.00023, 0.00027, 0.00027 |

The rise from 297 to 773K does not depend on static offsets such as
extinction or bonding density, which are largely the same at all
temperatures in one refinement (Aa^2, measured rise over calculated in
brackets):

| | Mg | C | O |
| --- | --- | --- | --- |
| Markgraf and Reeder (Ueq) | 0.00930 | 0.00627 | 0.00972 |
| NCrystal 4.4.6 | 0.00892 (1.04) | 0.00725 (0.86) | 0.01047 (0.93) |
| A: Materials Project, Born charges | 0.00825 (1.13) | 0.00605 (1.04) | 0.00892 (1.09) |
| phonondb, Born charges | 0.00819 (1.14) | 0.00611 (1.03) | 0.00907 (1.07) |
| B: Materials Project, no LO-TO term | 0.00761 (1.22) | 0.00545 (1.15) | 0.00831 (1.17) |

Thermal expansion softens the phonons, so the measured rise should be
larger than a harmonic one. With the mean softening implied by the
measured entropy (Hemingway et al. at 297K, Robie and Hemingway 1995 at
773K, msd scaled by (1 + dE/E)^-2 at both), a rise of about 1.12 to 1.13
times the harmonic one is expected for A and B (1.10 to 1.11 for
phonondb, 1.04 to 1.05 for the file). With the errors of the Ueq the
measured ratios of A are 1.13(4), 1.04(9) and 1.09(4), those of B
1.22(4), 1.15(10) and 1.17(4) (Mg, C, O). A is within 1.0 standard
deviations of the estimate for all three elements. For B the measured
rise exceeds it by 2.5 standard deviations for Mg, 1.1 for O and 0.2 for
C. The curves of the file are 2.5 and 3.5 standard deviations below for
C and O. The estimate rests on one series of refinements without
extinction correction and on a uniform softening of all modes.

A and B have the same mean phonon energies within 0.2% (Mg 37.96 and
37.91, C 125.99 and 125.94, O 66.88 and 66.87 meV), so the 6 to 8%
larger msd of A come from its softer low-energy modes, those that put
its Cv above Cp below 50K.

Cells of Markgraf and Reeder (Table 1): a from 4.635(2) to 4.650(1) Aa
and c from 15.019(3) to 15.186(2) Aa between 24 and 500 C, mean linear
expansion 6.8e-6/K along a and 2.34e-5/K along c, volume 3.76e-5/K. At
24 C their cell is 0.06% (a) and 0.08% (c) above that of Maslen et al.
used in the proposed file. The data file has one cell for all
temperatures: at 773K its Bragg edges along c are 1.1% off.

The two refinements at room temperature differ by 24% for Mg, 7% for O
and 1% for C. Markgraf and Reeder did not correct for extinction, which
lowers refined displacements. All calculations give C about 15% less than
the three X-ray refinements (Oh et al. 0.0059 Aa^2), with the measured
anisotropy of C much smaller than calculated: X-ray displacements of C
next to O may carry bonding density, but neutron values would be needed
to tell.

![msd](results/plots/msd.svg)

Sound velocities (`plots/dispersion.svg`): from the elastic constants of
Sanchez-Valle et al. 2011 along the three directions. The paper prints
C14 = +19.8(3) GPa for the obverse setting and puts the opposite sign of
earlier work down to the reverse setting, but describes the Cartesian
axes in two ways (section 2.1: X 30 degrees from a1, a frame in which
C14 would vanish by symmetry, Figure 2 caption: x1 along a1). C14 is therefore
taken negative in the axes of the file (x along a, O at x,0,1/4), as all
four calculations show: their slowest transverse wave is slower along
Gamma-A than along Gamma-D, which needs C14 < 0 in these axes. With C14 >
0 the rms deviations below would be 14%, 9%, 11% and 14% instead of 15%,
6%, 9% and 11%, so the order of A, B and phonondb does not depend on it.
Calculated/measured - 1, Gamma-Z TA, TA, LA, Gamma-A TA1, TA2, LA,
Gamma-D TA1, TA2, LA:

| Candidate | deviations | rms |
| --- | --- | --- |
| A: Materials Project, Born charges | -1 -1 -1, -20 -23 -4, -20 -25 -1 % | 15% |
| phonondb, Born charges | -2 -2 -1, -2 -16 +2, -1 0 -4 % | 6% |
| B: Materials Project, no LO-TO term | -6 -6 0, +12 +17 +6, +6 +13 +6 % | 9% |
| phonondb, no LO-TO term | -2 -2 +11, +4 +17 +7, +10 +23 +1 % | 11% |

Lowest phonon energy at F (the end of Gamma-D) against 22.4 meV
measured by Stekiel et al. 2019 (p. 5): A 20.6 meV (-8.0%), phonondb
21.1 meV (-5.7%, with or without the non-analytic term, the same as the
21.1 meV of the paper's own calculation), B 20.8 meV (-7.2%).
All calculations are too soft at F by 6 to 8%, in line with their heat
capacity above Cp at low temperatures. One number does not separate the
candidates: the measured branch is a figure only.

![dispersion](results/plots/dispersion.svg)

Total cross sections of the file and of A at 293.15 and 77K
(`plots/xs.svg`). No measurements exist to compare with.

![xs](results/plots/xs.svg)

### A or B

| Measurement | A (with the term) | B (without it) | phonondb |
| --- | --- | --- | --- |
| Cv/Cp-1, Hemingway et al. 1977, 25, 30, 50K | +14.8, +8.9, +6.9% | -5.7, -3.8, +4.8% | +21.9, +17.1, +13.2% |
| Cv/Cp-1, Robie and Hemingway 1994, 25, 30, 50K | +20.7, +13.4, +2.9% | -0.9, +0.1, +0.9% | +28.1, +21.9, +8.9% |
| Cv/Cp-1 at 100K, 1977 and 1994 | +1.9, +1.8% | +1.9, +1.8% | +4.2, +4.1% |
| Debye temperature at 0 K (elastic 744K) | 620K | 809K | 684K |
| dE/E from the entropy at 298.15K | +0.5% | +0.4% | +1.6% |
| msd/Ueq-1, Maslen et al., 295K (Mg, C, O) | -12, -15, -11% | -18, -21, -16% | -13, -14, -9% |
| msd/Ueq-1, Markgraf and Reeder, 297K | +10, -15, -4% | +3, -22, -10% | +10, -15, -3% |
| msd rise 297-773K, measured/harmonic | 1.13, 1.04, 1.09 | 1.22, 1.15, 1.17 | 1.14, 1.03, 1.07 |
| expected from the entropy | 1.12-1.13 | 1.12-1.13 | 1.10-1.11 |
| sound velocities, rms (TA along Gamma-A, Gamma-D) | 15% (-20 to -25%) | 9% (+6 to +17%) | 6% (-16 to 0%) |
| lowest energy at F (22.4 meV measured) | -8.0% | -7.2% | -5.7% |
| LO-TO splitting | yes | no | yes |

No candidate agrees with all measurements. A follows the measured rise
of the msd with temperature and is closer to the absolute X-ray msd, but
its low-energy modes are too soft: Cv 15 to 21% above Cp at 25K, Debye
temperature 620K against 744K, transverse sound waves along Gamma-A and
Gamma-D 20 to 25% too slow. Its larger msd come from these modes (same
mean energies as B). B is within -5.7 to +4.8% of Hemingway et al. and
-1.5 to +2.2% of Robie and Hemingway from 25K, where the two data sets
differ by up to 4.8%, but its Debye temperature is 9%
above that of the elastic constants, its transverse waves are 6 to 17%
too fast, its msd are 16 to 21% below the refinement of Maslen et al.,
and the measured rise of Mg exceeds its estimate by 2.5 standard
deviations. The missing LO-TO splitting changes the VDOS little: the Cv
of A and B agree within 0.05% from 100K on and their entropies at
298.15K within 0.2%. The difference at low energies comes from how the
term is combined with these force constants (Dynamics). phonondb has
the best sound velocities and energy at F, but a Cv 9 to 13% above Cp
at 50K. The curves of the file are far too soft by the heat capacity and
entropy, although their msd match the X-ray values. All three are on the
validation page. Taking B means `proposed = 'mp_nonac'` in
`scripts/produce.py` and swapping the names of A and B in the page texts
of `scripts/plots.py`.

## Open issues

- Apply the proposed file with the VDOS curves A or B (or those of
  phonondb), or keep the curves of the file with a header fix:
  `open.json`.
- The low temperature heat capacity of A and phonondb is above Cp (B is
  within about 2% of that of the natural crystals), the lowest energy at
  F is 6 to 8% below the measured one in all calculations, and all of
  them give the msd of C 14 to 21% below the Ueq of Maslen et al. (the
  measured rise to 773K is 1.03 to 1.15 times theirs): neutron
  displacements or a tabulated dispersion would settle which part of the
  spectrum is wrong. The dispersion of Stekiel et al. 2019 is a figure
  only.
- The COD 9007692 cell (c=15.002 against 15.007 Aa in the paper), for
  UPSTREAM_ERRORS.md.
- With their Born charges (Gonze method), the force constants of the
  Materials Project give transverse acoustic waves along Gamma-A and
  Gamma-D 20 to 25% slower than the elastic constants, while phonondb with
  its Born charges is within 6% rms (see Validation). With the method of
  Wang et al. they stay within 2.4% of those without the term. Whether
  other files made from Materials Project force constants with Born
  charges show the same is a question for all of them, not for this file
  alone.

## References

- E. N. Maslen, V. A. Streltsov, N. R. Streltsova and N. Ishizawa, Acta
  Cryst. B51 (1995) 929, https://doi.org/10.1107/S0108768195006434, COD
  9007692.
- S. A. Markgraf and R. J. Reeder, Am. Mineral. 70 (1985) 590, COD 9000971
  to 9000975.
- K. D. Oh, H. Morikawa, S. Iwai and H. Aoki, Am. Mineral. 58 (1973) 1029,
  COD 9000380.
- B. S. Hemingway, R. A. Robie, J. R. Fisher and W. H. Wilson, J. Research
  U.S. Geol. Survey 5 (1977) 797,
  https://pubs.usgs.gov/journal/1977/vol5issue6/report.pdf
- R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Open-File Report
  94-223 (1994), https://doi.org/10.3133/ofr94223
- R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Bulletin 2131 (1995),
  https://doi.org/10.3133/b2131
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), tables Mg-008 and C-095.
- C. Sanchez-Valle, S. Ghosh and A. D. Rosa, Geophys. Res. Lett. 38 (2011)
  L24315, https://doi.org/10.1029/2011GL049981
- L. Pennacchioni, Elastic properties of carbonates, thesis, Frankfurt
  (2022), https://doi.org/10.21248/gups.70780
- M. Stekiel, A. Girard, T. Nguyen-Thanh, A. Bosak, V. Milman and B.
  Winkler, Phys. Rev. B 99 (2019) 054101,
  https://doi.org/10.1103/PhysRevB.99.054101
- A. Togo, phonondb, mp-5348,
  https://mdr.nims.go.jp/datasets/461961af-f73e-4665-9e6e-2c17a2b0bb4b
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Jain et al., APL Materials 1 (2013) 011002,
  https://doi.org/10.1063/1.4812323 (Materials Project).
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
