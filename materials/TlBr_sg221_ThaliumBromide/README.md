# TlBr_sg221_ThaliumBromide

## Summary

- **File unchanged** (`results/TlBr_sg221_ThaliumBromide.ncmat` is the
  file of NCrystal 4.4.6). The structure is right: CsCl type, a=3.98 Aa
  (Wyckoff 1963, COD 9008825).
- **VDOS too soft**: the curves (phonondb of 2018 and OCLIMAX, by K.
  Ramic) are the phonondb force constants without the LO-TO splitting,
  with excess weight below 1 meV. Their harmonic Cv is 35%, 19%, 10% and
  2% above the Cp measured by Takahashi and Westrum 1965 at 5, 10, 20 and
  50K, and their msd at 293K (Tl 0.0466, Br 0.0309 Aa^2) are 18% and 19%
  above the room temperature msd that the measured entropy implies (Tl
  0.0396, Br 0.0259 Aa^2: the mean of the shell model and phonondb, each
  with its phonon energies scaled to the entropy at 298.15K). Bragg
  intensities below d=1 Aa are
  20 to 27% lower than with the proposed curves at 293K. Total cross
  sections change by under 0.8%.
- **Proposed, not applied** (`output/TlBr_sg221_ThaliumBromide.ncmat`):
  the curves of the shell model "model 14" that Cowley and Okazaki 1967
  fitted to the phonon frequencies they measured at 100K by inelastic
  neutron scattering (126 modes, rms deviation 3.4%). Its Cv is within 3%
  of the calorimetry from 10 to 100K (+2.0% to +2.7% from 10 to 20K,
  above the 0.1 to 0.5% accuracy of the measurement), and its entropy
  within 2% from 20 to 200K. The phonons soften by a few per cent from
  100 to 295K, so its msd at 293K (Tl 0.0370, Br 0.0250 Aa^2) are 6% and
  4% below the entropy-implied values. Plus header fixes (title, melting
  point, dead phonondb address, OCLIMAX authors, DOIs, COD 9008793, tool
  name, line length).
- **Alternatives** (output/, extra data files on the validation page):
  phonondb mp-22875 with the LO-TO splitting (msd at 293K Tl +5%, Br +2%
  from the entropy-implied values, so closer than the shell model at room
  temperature, but Cv 15% too high at 10K, frequencies
  3.9% below the 100K measurements, TO(Gamma) and the M point 15 to 18%
  low) and the Materials Project phonons of mp-22875 with its Born
  charges (worse than phonondb in every check: frequencies 7.0% low, Cv
  22% too high at 10K, msd Tl +11%, Br +7%).
- None of the candidates agrees with every measurement within its
  uncertainty. The only measured displacement (X-ray powder, Subhadra and
  Sirdeshmukh 1978, B=2.718+-0.09 Aa^2 for both elements) is below all of
  them (effective common B: shell model 3.07, phonondb 3.48, file 3.92
  Aa^2), probably biased low (strongly absorbing powder).
- No measured total cross sections of TlBr exist in EXFOR. Tl element data
  are 2.1% below Knopf and Waschkowski 1995 at 1.26 and 5.19 eV, which the
  neutron-electron term (+2.4% of the scattering) explains.

## Review of the existing file

The file cites COD 9008825 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD 0011503), a=3.98 Aa, density 7.488 g/cm3. COD 9008793 (same
compilation, AMCSD 0011471) has 3.97 Aa. Neither gives a temperature.
Cowley and Okazaki give 3.948 Aa at 100K, which with the large thermal
expansion of TlBr is consistent with 3.98 Aa at room temperature.
mp-22875 (DFT) has 4.000 Aa, phonondb (PBEsol) 3.898 Aa.

| Source | a [Aa] |
| --- | --- |
| COD 9008825 (Wyckoff 1963, file) | 3.98 |
| COD 9008793 (Wyckoff 1963) | 3.97 |
| Cowley and Okazaki 1967, 100K | 3.948 |
| mp-22875 (Materials Project, DFT) | 4.000 |
| phonondb mp-22875 (PBEsol) | 3.898 |
| Materials Project phonons (pheasy) | 3.9145 |

Header defects: title "Thalium Bromide" (the misspelt file name is already
in FILE_NAMES.md, not renamed), "Valid temperatures" instead of the usual
phrase with the melting point (733K), the conversion tool named, OCLIMAX
reference with a third author (Kolesnikov) whom the publication
(https://doi.org/10.1021/acs.jctc.0c00569) does not list, dead phonondb
address (http://phonondb.mtl.kyoto-u.ac.jp/ph20180417/d022/mp-22875.html,
the entry is at https://mdr.nims.go.jp/datasets/29e3dea4-3723-4f61-9766-e35b685378bd),
no DOIs, line 28 with 81 characters, COD 9008793 not listed. None of these
is an error of the data, so the header is not changed on its own: all are
fixed in the proposed file.

## Sources

- COD 9008825 and 9008793 (CC0), mp-22875 structure, phonon DOS and force
  constants (Materials Project, CC BY 4.0).
- phonondb mp-22875 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/29e3dea4-3723-4f61-9766-e35b685378bd,
  and the version of 2018-04-17 as archived by the WMD group
  (github.com/WMD-group/phonondb, 22875-tlbr-pm-3m-221), to compare the
  force constants behind the file.
- Y. Takahashi and E. F. Westrum 1965, Table II: smoothed Cp and S of TlBr
  from 5 to 350K (`input/takahashi1965_table2.csv`). Probable error 3% at
  5K, 0.5% at 10K, under 0.1% above 20K. The NIST-JANAF tables and the NIST
  WebBook have no solid TlBr.
- E. R. Cowley and A. Okazaki 1967, Table 1: phonon frequencies of TlBr at
  100K along the symmetry directions and the zone edges (z,z,1/2) and
  (1/2,1/2,z), with the change nu(100K)-nu(295K) for some modes
  (`input/cowley1967_table1.csv`), and Table 2: the parameters of the shell
  models (`input/cowley1967_table2.csv`, model 14 used). The error of the
  LO mode at (0.15,0.15,0.15) is printed 0.01 THz (neighbours 0.06 to 0.10,
  perhaps a misprint), kept as printed. It only enters the uncertainty shown
  on the validation page.
- K. G. Subhadra and D. B. Sirdeshmukh 1978, Table 1: B of TlBr at room
  temperature from X-ray powder intensities (Cu K-alpha), one B for both
  elements, corrected for thermal diffuse scattering
  (`input/subhadra1978_table1.csv`).
- R. P. Lowndes and D. H. Martin 1969, Tables 2, 3 and 6: eps0, TO
  frequency and eps_inf of TlBr at 2 and 290K (`input/lowndes1969_tlbr.csv`).
- EXFOR search (`ncdataprep exfor`): `'\bTLBR\b|TL-BR|THALL.*BROM'
  --process ''` (only 12625005 and 13579002, coherent scattering lengths
  from TlBr powder), `'81-TL-CMP'` (22782019, TlCl only), `'35-BR-CMP'`
  and `'KRS'` (none). No total cross sections of TlBr. Tl: Knopf and
  Waschkowski 1995 (22782026, same values as 22622002) and Wu et al. 1947
  (11751008, 11751034, Tl metal). Br: Egelstaff and Taylor 1950 (21376002,
  liquid bromine) and Koester et al. 1981 (21842019).

## Structure

CsCl type (Pm-3m), Tl at (0,0,0), Br at (1/2,1/2,1/2), a=3.98 Aa. Bragg
cross sections of the structures compared (the entries differ only by the
cell, the NCrystal 4.4.6 file by its curves):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

### Candidates

The VDOS curves of the file come from the phonondb force constants of
2018 without the LO-TO splitting: the force constants of the 2018 archive
are identical to those of the NIMS entry (largest difference 0), its
phonopy.conf has only the DIM tag (no NAC), and the curves of the file
follow those calculated without NAC (Br peak at 10.3 meV), with more weight
below 1 meV from the OCLIMAX processing. The NIMS entry was analysed with
phonopy (`scripts/phonons.py`, Born charges Z*=+-2.194, eps_inf 6.50
(measured 5.34 at 290K), 4x4x4 supercell, PBEsol a=3.8982 Aa, 2.1% below
the file cell, no imaginary modes), and so were the Materials Project
force constants (pheasy, a=3.9145 Aa, with their Born charges). The shell model is
described in Own calculation.

| | msd at 293K, file | shell model | phonondb | Materials Project | mean energy, file | shell model | phonondb | Materials Project |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tl | 0.0466 | 0.0370 | 0.0414 | 0.0439 Aa^2 | 4.46 | 4.72 | 4.54 | 4.42 meV |
| Br | 0.0309 | 0.0250 | 0.0264 | 0.0276 Aa^2 | 8.57 | 8.97 | 8.70 | 8.42 meV |

Below the first grid point of the file (0.70 meV) lies 9% (Tl) and 12%
(Br) of its msd at 293K, and below 1 meV 13% and 17% (proposed file: grid
from 0.50 meV, 2.3% and 3.3% below it, 4.7% and 6.5% below 1 meV). The
E^2 extension of the file corresponds to a Debye temperature of 84 K
(shell model 127 K, phonondb 131 K):

![VDOS](results/plots/vdos.svg)

### Phonon dispersion

Cowley and Okazaki measured the dispersion of TlBr at 100K (Harwell,
triple-axis) along the three symmetry directions and two zone edges, and
some modes again at 295K. The modes of the calculations are named by
their polarisation, as in the publication: L along the wave vector, T
across it (along [zz0] T along [001], as measured), on (z,z,1/2) S1 with
Tl along [110] and Br along [001] and S4 the reverse, on (1/2,1/2,z) T1
with Tl along [001], T2' with Br along [001] and T5 both across [001]. The
TO frequency at the zone centre by infrared transmission (Lowndes and
Martin 1969) is 1.415 THz at 2K and 1.436 THz at 290K (+1.5%):

![Dispersion](results/plots/dispersion.svg)

Against the 126 modes of Table 1:

| | mean | rms | largest | TO(Gamma) | LO(Gamma) | TA(X) | TA(M) | LA(M) | TO(M) | TA(R) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured [THz] | | | | 1.39 | 3.37 | 0.68 | 0.54 | 1.24 | 1.50 | 1.32 |
| shell model | -0.2% | 3.4% | -13.0% | -2.0% | +2.5% | +6.7% | -5.8% | -7.5% | -0.4% | -0.6% |
| phonondb | -3.9% | 5.9% | -17.9% | -17.9% | -1.9% | -5.4% | -16.1% | -17.8% | -14.9% | -3.0% |
| phonondb without NAC (the file) | -6.1% | 13.7% | -66.1% | -17.9% | -66.1% | -5.4% | -16.1% | -17.8% | -14.9% | -3.0% |
| Materials Project | -7.0% | 8.8% | -25.7% | -25.7% | -5.3% | -10.6% | -24.4% | -15.6% | -20.7% | -5.3% |

Cowley and Okazaki fitted model 14 to the symmetry directions only: on
the zone edges it is off by rms 4.5% (phonondb 4.8%). From 100 to 295K the
frequencies of the 25 acoustic modes measured at both temperatures fall by
4.1% on average (from -13.6% to +1.0%), those of the 12 others by 2.7%,
while the infrared TO frequency rises by 1.5% from 2 to 290K. phonondb
(-3.9% on average against 100K) is about as soft as the crystal at room
temperature, but not uniformly: its TO(Gamma) is 20% below the 290K
infrared value and its M-point modes are 15 to 18% low, where the
measured change is 1 to 4%.

### Displacements

The only measured displacement is the B of Subhadra and Sirdeshmukh
1978 from X-ray powder intensities, 2.718+-0.09 Aa^2, one B for both
elements. To compare, the B of each element of the candidates at 293K
was put into a fit of one B to the X-ray intensities of all reflections up
to 2 theta=140 degrees (Cu K-alpha, neutral atom form factors):

| | B_Tl | B_Br | common B [Aa^2] |
| --- | --- | --- | --- |
| measured | | | 2.718(90) |
| file | 3.682 | 2.439 | 3.920 |
| shell model | 2.924 | 1.970 | 3.073 |
| phonondb | 3.266 | 2.085 | 3.482 |
| Materials Project | 3.469 | 2.182 | 3.722 |

All candidates are above it, the shell model by 13%. X-ray B of strongly
absorbing powders tend to be low (surface roughness), so this is weak
evidence. Where most phonons are excited (above the Debye temperature of
about 100 K), the measured entropy gives the mean softening of the
phonons: at 298.15K it implies phonon energies 2.5% below the shell model
and 1.5% above phonondb. Scaled by these factors, the shell model gives at
293K Tl 0.0390, Br 0.0262 Aa^2, phonondb Tl 0.0402, Br 0.0256 Aa^2. The
two are weighed evenly: against their mean (Tl 0.0396, Br 0.0259 Aa^2),
and against each, the curves differ by:

| | Tl, mean | Br, mean | Tl, scaled shell model | Br | Tl, scaled phonondb | Br |
| --- | --- | --- | --- | --- | --- | --- |
| file | +17.9% | +19.1% | +19.7% | +17.7% | +16.1% | +20.5% |
| shell model | -6.4% | -3.8% | -4.9% | -4.9% | -7.8% | -2.6% |
| phonondb | +4.6% | +1.8% | +6.2% | +0.6% | +3.0% | +3.0% |
| Materials Project | +11.1% | +6.6% | +12.8% | +5.3% | +9.4% | +7.8% |

At room temperature, where TlBr is mostly used and the msd weighs most,
phonondb is closer to these values than the shell model.

![msd](results/plots/msd.svg)

Bragg intensities of the proposed file against the file at 0.6, 0.8, 1,
1.5, 2 and 4 Aa: +26.8%, +26.6%, +25.9%, +20.3%, +14.3% and +4.2% at
293.15K, +22.4%, +18.0%, +13.5%, +7.2%, +4.3% and +1.1% at 77K. phonondb
is 8.4 to 8.6% below the proposed file below d=1 Aa at 293.15K. Total cross
sections differ by at most 0.78% (proposed) and 0.47% (phonondb) at
293.15K from 0.3 to 10 Aa.

### Decision

The curves of the file are kept (it is wrong by 18 to 19% in msd at room
temperature and by 10 to 35% in Cv below 20K, but replacing curves is the
maintainer's decision). Proposed, not applied: the shell model, which
matches the dispersion measured at 100K, the calorimetry from 10 to 100K
within 3% and the entropy within 2% up to 200K. At room temperature its
msd are 6% (Tl) and 4% (Br) below the entropy-implied values, those of
phonondb 5% and 2% above, so phonondb is somewhat closer there, and the
one measured B is lower than both. The proposal rests on the low
temperature data (Cv from 5 to 50K, the dispersion at 100K), where the
shell model is much better. phonondb is the alternative if the room
temperature msd should weigh more (see `open.json`). The shell model with
its energies scaled by -2.5% (to the entropy at 298.15K) would give Tl
0.0390 and Br 0.0262 Aa^2, but Cv +8.0%, +6.0% and +1.3% at 10, 20 and
50K (unscaled +2.0%, +2.6%, +0.3%): a hand adjustment, not proposed.

## Validation

Heat capacity: Cv per mol of atoms against Cp of Takahashi and Westrum
(divided by 2):

| | 20K | 50K | 100K | 200K | 298.15K |
| --- | --- | --- | --- | --- | --- |
| file | +9.9% | +2.1% | -0.5% | -3.0% | -5.6% |
| shell model | +2.6% | +0.3% | -1.0% | -3.2% | -5.7% |
| phonondb | +7.9% | +1.5% | -0.7% | -3.1% | -5.6% |
| Materials Project | +12.1% | +2.7% | -0.4% | -3.0% | -5.6% |

The phonon energies that give the measured entropy are higher than those
of the curves by:

| | 50K | 100K | 200K | 298.15K | 350K |
| --- | --- | --- | --- | --- | --- |
| file | 7.4% | 6.8% | 5.1% | 3.2% | 2.2% |
| shell model | 1.2% | 0.8% | -0.7% | -2.5% | -3.5% |
| phonondb | 5.6% | 5.0% | 3.3% | 1.5% | 0.5% |
| Materials Project | 9.0% | 8.3% | 6.6% | 4.7% | 3.6% |

The entropy holds the softening with rising temperature, which makes the
shell model (100K frequencies) too stiff above 200K:

![Heat capacity](results/plots/thermo.svg)

Below 100K, Cv of the curves against the measured Cp, and the Debye
temperatures from Cv:

| | 5K | 10K | 20K | 50K | 100K |
| --- | --- | --- | --- | --- | --- |
| Debye temperature, measured | 87.1 | 87.2 | 99.4 | 109.1 | 101.1 K |
| file | +34.6% | +19.0% | +9.9% | +2.1% | -0.5% |
| shell model | -6.2% | +2.0% | +2.6% | +0.3% | -1.0% |
| phonondb | +19.8% | +15.1% | +7.9% | +1.5% | -0.7% |
| Materials Project | +35.8% | +22.4% | +12.1% | +2.7% | -0.4% |

The accuracy of the measurements is 3% at 5K, 0.5% at 10K and under 0.1%
above 20K. The shell model, fitted only to the frequencies, comes within
3% from 10 to 100K, but is 2.0 to 2.7% above the measured Cp from 10 to
25K (outside the accuracy) and 6.2% below at 5K.

Cp - Cv = T V beta^2 K_T is estimated from the mean linear expansion
from 100 to 298.15K, 4.71e-5 /K, from the lattice parameters 3.948 Aa at
100K (as taken by Cowley and Okazaki 1967, p. 51) and 3.9850 Aa at 25C
(NBS Circular 539 vol. 7, p. 57), scaled with Cv (Grueneisen), and the
bulk modulus of the shell model, 25.1 GPa (C11 47.2, C12 14.0, C44 9.4
GPa from its sound velocities, at the 100K cell). It is 0.3%, 1.6%, 3.7%
and 11.1% of Cp at 20, 50, 100 and 298.15K (2.9 J/(K mol atoms) at
298.15K). Both inputs are rough (the 100K cell is not a measurement of
Cowley and Okazaki, the model bulk modulus is for 100K), so the estimate
is good to perhaps a third. Against Cp minus this estimate, the Cv of the
shell model is 1.8 to 2.9% high from 20 to 100K, that of phonondb 2.8 to
8.3%, so the -1.0% of the shell model against Cp at 100K hides a
softness of about 3%. From 60K the estimate exceeds the spread of Cv of
the shell model, phonondb and the Materials Project (2.0% against 1.7%
of Cp), so the heat capacity plot of the validation page ends at 60K.
The dotted line in the lower panel is -(Cp - Cv)/Cp, where an exact
harmonic Cv would lie:

![Heat capacity below room temperature](results/plots/heatcapacity_low.svg)

No measured total cross sections of TlBr (see Sources). File and
candidates at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Element data: NCrystal free atoms against EXFOR. Tl: Knopf and Waschkowski
1995 measured 1.021 times NCrystal at 1.26 and 5.19 eV. NCrystal leaves out
the neutron-electron scattering, which adds about 2 Z |b_ne| / b = 2.4% to
the Tl scattering cross section at eV energies (see
proposals/element_data/README.md), so the Tl data are consistent. Wu et al.
1947 (Tl metal): 0.992 (0.1 to 1 eV) and 1.018 (1 to 12 eV), and 0.885
below 0.1 eV, where the crystal structure of the metal matters. Br: liquid
bromine (Egelstaff and Taylor 1950) 0.982 (0.01 to 0.1 eV), 1.009 (0.1 to 1
eV) and 1.011 (1 to 12 eV). Koester et al. 1981: 1.028 at 1.26 eV and 1.069
at 5.19 eV (the neutron-electron term is 1.4% for Br, the rest rising with
energy, probably the tail of the Br-79 resonance at 35.8 eV).

![Elements](results/plots/elements.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against Takahashi and
Westrum from 4 to 60K, of the entropy from 10 to 400K, of the msd of Tl
and of Br against Subhadra and Sirdeshmukh, of the phonon dispersion
(Cowley and Okazaki at 100 and 295K and the infrared TO frequencies of
Lowndes and Martin against the shell model and phonondb, phonondb without
NAC on request), and of the phonon spectra (no measured spectrum), and the
summary of `results/summary.md`. They are written for the proposed
`output/TlBr_sg221_ThaliumBromide.ncmat` as the data file of the material,
with phonondb and the Materials Project phonons as extra data files, so the
curves of NCrystal 4.4.6 appear only in the README plots.

## Own calculation

`scripts/shellmodel.py` calculates the phonons of the shell model "model
14" of Cowley and Okazaki 1967 with the 14 parameters of their Table 2
(A12 9.30, B12 -0.89, A11 -2.15, B11 0.13, A22 1.25, B22 -0.25, Z 1.02,
alpha_1 3.01, d_1 0.11, alpha_2 3.76, d_2 0.24, S0/R0 3.49, gamma_T 0.93,
gamma_S 1.34, short range force constants in units of e^2/2v,
polarisabilities in units of v=a^3), with the matrix elements R, T and S of
their appendix and Coulomb terms from Ewald sums for the simple cubic
lattice, at a=3.948 Aa (100K). The shells are eliminated as
D = (R+ZCZ) - (T+ZCY)(S+k+YCY)^-1 (T'+YCZ), with the shell charges and
core-shell springs from alpha = Y^2 e^2/(k+T0) and d = -T0 Y/(k+T0). Three
points of the appendix needed a reading: Table 2 states the force
constants in units of e^2/2v, the appendix its matrix elements in units of
e^2/v, and the numbers of Table 2 go into the appendix formulas as printed
(halved, they give imaginary modes and eps_inf 7.8). The appendix prints
alpha with Y e^2 in the numerator, where the units need Y^2 e^2. The first
of two lines "R_xy(22)" is R_xx(22), the second (= 0) is R_xy(22). Checks against the publication:
eps_inf 4.718 (paper 4.74), and model 14 reproduces the measured
frequencies with rms 2.9% along the symmetry directions, as the fit of the
paper (chi^2 1.77). The VDOS per element and the msd come from a 100^3 mesh
of the irreducible octant with a Gaussian broadening of 0.1 meV
(`output/vdos_shellmodel.txt`, `output/shellmodel.json`), and
`scripts/produce.py` writes `output/TlBr_sg221_ThaliumBromide.ncmat` from
them (grid from 0.5 meV, E^2 below, where g/E^2 is flat). The script takes
about 2.5 CPU minutes on one core.

## Open issues

- Keep the curves of the file, or take those of the shell model (proposed)
  or of phonondb: a choice for the maintainer, the default (keep) was taken
  (see `open.json`). If one is taken, the validation page is to be written
  for it as the data file (the files in `results/datalib/` are written for
  the shell model).
- A single VDOS can not follow the softening of the phonons from 100K to
  room temperature (3 to 4% on average, not uniform).
- No precise displacement measurement (single crystal or neutron) of TlBr
  was found. Not checked: the low temperature heat capacity of Lawless
  1984 (Phys. Rev. B 30, 6057) and of Brade and Yates 1971 (J. Phys. C 4,
  417, https://doi.org/10.1088/0022-3719/4/4/003), the thermal expansion
  of Redmond and Yates 1972 (J. Phys. C 5, 1589) and the elastic constants
  of Morse and Lawson 1967 (J. Phys. Chem. Solids 28, 939,
  https://doi.org/10.1016/0022-3697(67)90209-0), which would give a
  measured Cp-Cv in place of the estimate. None would change the ranking
  below 50K, where Cp-Cv is under 1.6% of Cp. Pandey et al. 2020 (Phys. Rev.
  Materials 4, 045403) compare DFT phonons with Cowley and Okazaki in
  figures only.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), via COD 9008825 and
  9008793.
- A. Togo and I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-22875,
  https://mdr.nims.go.jp/datasets/29e3dea4-3723-4f61-9766-e35b685378bd
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- Y. Takahashi and E. F. Westrum, J. Chem. Eng. Data 10, 244 (1965),
  https://doi.org/10.1021/je60026a012
- E. R. Cowley and A. Okazaki, Proc. R. Soc. Lond. A 300, 45 (1967),
  https://doi.org/10.1098/rspa.1967.0156
- K. G. Subhadra and D. B. Sirdeshmukh, Pramana 10, 597 (1978),
  https://doi.org/10.1007/BF02879547
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308, 473 (1969),
  https://doi.org/10.1098/rspa.1969.0021
- H. E. Swanson, N. T. Gilfrich and M. I. Cook, Standard X-ray diffraction
  powder patterns, NBS Circular 539 vol. 7 (1957), p. 57,
  https://doi.org/10.6028/NBS.CIRC.539v7
- K. Knopf and W. Waschkowski, Z. Phys. A 352, 449 (1995) (EXFOR 22782026)
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 301, 215 (1981)
  (EXFOR 21842019)
- P. A. Egelstaff and B. T. Taylor, Nature 166, 825 (1950) (EXFOR 21376002)
- C. S. Wu, L. J. Rainwater and W. W. Havens, Phys. Rev. 71, 174 (1947)
  (EXFOR 11751008, 11751034)
