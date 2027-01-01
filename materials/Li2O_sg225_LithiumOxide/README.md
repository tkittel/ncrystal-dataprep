# Li2O_sg225_LithiumOxide

## Summary

- **Dynamics: the choice is left to the maintainer** (`open.json`).
  **No candidate agrees with all measurements within their
  uncertainties.** The curves of NCrystal 4.4.6 (phonondb of 2018 through
  OCLIMAX, grid from 24.7 meV, E^2 below) have a harmonic Cv above the
  measured Cp of Johnston and Bauer 1951 by 2.3% to 6.6% from 46 to 97 K,
  where the measurements are given as accurate within 0.2%, and an msd of O
  17.5% (7 sigma) above the one measured by neutron diffraction on a single
  crystal at 293 K (Farley et al. 1991). The three lattice dynamical
  candidates (phonondb, Materials Project, shell model fitted to the
  measured dispersion) have the msd of O 8.4% to 9.3% (3.4 to 3.7 sigma)
  above the measured one, and Cv 6% to 12% below the measured one from 46
  to 58 K. phonondb and the Materials Project are not told apart by the
  msd (0.4 sigma apart). The Materials Project is closer in heat capacity
  (1.1% to 2.1% below from 74 to 156 K, phonondb 2.1% to 3.6%) and
  entropy, phonondb in the Raman and LO modes. The shell model has Cv
  above the measured Cp by up to 5.3% from 74 to 156 K. Table of all
  checks in "Comparison of the candidates".
- `output/Li2O_sg225_LithiumOxide.ncmat`, the data file of the validation
  page, has the phonondb curves (phonopy, with Born charges) because they
  come from the same calculation as those of NCrystal 4.4.6, not because
  the measurements favour them over the Materials Project.
- Structure unchanged (Wyckoff 1963 from Zintl et al. 1934, a=4.619 Aa,
  0.2% above the 4.610 to 4.6124 Aa of neutron and X-ray diffraction at
  room temperature, not an error a quick fix would correct). A question
  in `open.json` offers the cell of Farley et al. 1991.
- `results/` holds the file of NCrystal 4.4.6 unchanged: its header has
  errors (below), but none of its data. With the curves kept, the header
  alone could be updated (`output/Li2O_sg225_LithiumOxide_oclimax.ncmat`).
- Two upstream errors in COD (entries 1514098 and 1537984, both from Farley
  et al. 1991), see Sources.
- Other candidates as extra data files of the validation page: the curves of
  the Materials Project force constants and Born charges (mp-1960,
  pheasy) and of the shell model of Farley et al. 1988 (`scripts/shellmodel.py`).

## Review of the existing file

The file has the antifluorite structure (O at 4a, Li at 8c) with a=4.619 Aa
from COD 9009059 (Wyckoff 1963, Crystal Structures 1, p. 239), which cites
Zintl et al. 1934 (COD 1011372, a=4.619 Aa): the structure corresponds to
its references. Density 2.0140 g/cm^3. The Materials Project entry mp-1960
is cited.

Header problems (all fixed in the headers of `output/`):

- "Files for LiO2" for Li2O.
- The phonondb address http://phonondb.mtl.kyoto-u.ac.jp/ph20180417/... is
  dead. The calculation in the NIMS repository is at
  https://mdr.nims.go.jp/datasets/48e44fc4-465b-471f-af63-83589cfc2e7a.
- The OCLIMAX paper (doi 10.1021/acs.jctc.0c00569) is given a third author,
  Kolesnikov: it has only Cheng and Ramirez-Cuesta.
- "converted with ncrystal_onlinedb2ncmat", the title of the structure
  reference and the phonopy reference not in the style of
  `docs/ncmat_style.md`, two lines of 81 characters.
- Phase range "0 to 1711K": the melting point is uncertain (NIST-JANAF
  Li-014 selects 1843 K, other measurements give 1700 to 1711 K, Hull et al.
  1988 use 1705 K). 1711 K is kept. The proposed header says that from about
  1200 K Li ions leave their sites (Frenkel defects, Farley et al. 1991) and
  become mobile (fast ion conduction, elastic constant C11 falling sharply
  above about 1350 K, Hull et al. 1988), which the file does not describe.

The VDOS curves of the file and those of the phonondb entry at NIMS agree
above the grid start of the file (same peaks at 33, 48 to 56 and 74 meV,
mean energies Li 57.3 and 58.1 meV, O 46.6 and 47.5 meV): the same force
constants, processed differently. The difference is below the grid start
(24.7 meV), where NCrystal extends the curves of the file as E^2: their
Debye temperature at 0 K is 851 K (from Cv at 2 K), against 970 K for the
phonopy curves (same method) and 950 K from the elastic constants measured at 293 K.

## Sources

Structures (`scripts/fetch.py`, `input/`):

| entry | source | a [Aa] | note |
| --- | --- | --- | --- |
| COD 9009059 | Wyckoff 1963 | 4.619 | used (from Zintl et al. 1934) |
| COD 1011372 | Zintl et al. 1934 | 4.619 | |
| COD 1514086 | Farley et al. 1991, 293 K | 4.610 | neutron, single crystal of 7Li2O, B of Li 0.74(2), O 0.40(1) Aa^2 |
| COD 4121515 | David et al. 2007 | 4.6124(1) | X-ray powder, Li2O a minor phase |
| COD 4311895 | Cabana et al. 2004 | 4.627(3) | neutron powder, Li2O a side phase, Uiso fixed at 0 |
| mp-1960 | Materials Project (PBE) | 4.6537 | relaxed, 0.9% above the measured one |

Other COD entries of Li2O (1010064, 1514087, 1514092 to 1514097, 4121514)
agree (a=4.61 to 4.623 Aa at room temperature, high temperature entries of
Farley et al. with Frenkel disorder models).

Upstream errors (for `UPSTREAM_ERRORS.md`):

- COD 1514098 (Farley et al. 1991, 873 K): B of Li and O swapped (O 2.34,
  Li 1.36 Aa^2, where Table 4 of the paper gives B(Li) 2.34(3), B(O)
  1.36(1) for its second data set at 873 K), and no uncertainties.
- COD 1537984 (Farley et al. 1991, 873 K): formula "Li O2", with Li at 4a
  and O at 8c: the composition and the sites are swapped.

Measurements:

- Heat capacity: Johnston and Bauer, J. Am. Chem. Soc. 73 (1951) 1119,
  https://doi.org/10.1021/ja01147a070: adiabatic calorimetry on 99.90% Li2O
  from 17 to 299 K, Table I (39 measured points) and Table II (smoothed),
  entropy at 298.16 K 9.056 cal/(K mol) in Table II (9.06(3) in the text).
  The printed entropy does not follow from the measured heat capacity: its
  steps from 100 to 175 K differ from the integral of Cp/T (0.792 against
  0.734, 0.984 against 0.908 and 0.945 against 1.021 cal/(K mol)), and the
  integral of Table I gives 8.985 cal/(K mol) = 37.59 J/(K mol) at 298.16 K
  (`produce.johnston_s298`: trapezoid of Cp/T from 16 K, with the smoothed
  Cp at 16 K, plus the 0.003 cal/(K mol) the paper gives below 16 K). That
  value is used here, with the uncertainty of the paper. H-H0 of Table II
  agrees with the integral of Cp within 0.7 cal/mol. Also misprinted:
  (H-H0)/T at 125 K (1.173 for 147.25/125 = 1.178). The smoothed values
  are given as accurate within 0.2% above 45 K and to 2% at 20 K. Below 30 K
  the empty calorimeter took about 90% of the heat, and the measured points
  lie up to twice the smoothed values (0.0358 against 0.024 cal/(K mol) at
  25 K). NIST-JANAF Li-014 (`compare.janaf`) takes its low temperature
  values from this work (S at 298.15 K 37.890 J/(K mol), the printed
  value).
- Displacements: Farley et al., J. Phys.: Condens. Matter 3 (1991) 4761,
  https://doi.org/10.1088/0953-8984/3/26/001: neutron diffraction (D15,
  ILL, 0.854 Aa) on a single crystal of 7Li2O from 293 to 1603 K, with
  extinction and thermal diffuse scattering corrections, B of Table 4
  (model Ia: harmonic B with an anharmonic term for Li, no Li off its
  site). The triage took these values for powder data: they are single
  crystal ones, and the temperature (293 K) is stated. Also the lattice
  constant from 293 to 1603 K (Table 1, transcribed): 4.610(5) and
  4.612(5) Aa at 293 K. B of O at 1603 K (model IV) is 3.84(3) Aa^2 (the
  file of this folder had the error as 2 in the last digit, corrected).
- Elastic constants: Hull et al., J. Nucl. Mater. 160 (1988) 125,
  https://doi.org/10.1016/0022-3115(88)90039-6: slopes of the acoustic
  branches of 7Li2O (inelastic neutron scattering) from 293 to 1603 K, Table
  3 (C11 202.0(55), C12 21.5(66), C44 58.7(8) GPa at 293 K), linear thermal
  expansion at 293 K 2.782e-5 1/K (eq. 5, the value of a fit whose form
  makes d alpha/dT zero at 293 K, see Heat capacity). The densities of Table 3 are
  those of 7Li2O (scaled here to natural Li for sound velocities). Its eq.
  (6) prints the bulk modulus as (C11-C12)/3, a misprint for (C11+2 C12)/3,
  which is used here. The density of Table 3 at 293 K, 2.046(1) g/cm3,
  does not follow from its a0 = 0.4606(3) nm (2.041 for 7Li2O), while the
  other eight rows agree with their a0 within 0.001 g/cm3: the densities
  are taken from a0 (sound velocities at 293 K 0.12% higher than with the
  printed density). Their fit of the lattice parameter (eq. 4) gives
  0.4611 nm at 293 K, 0.1% above the a0 of Table 3.
- Ishii et al., Physica B 213-214 (1995) 436,
  https://doi.org/10.1016/0921-4526(95)00362-D (read): phonon dispersion
  of 7Li2O by inelastic neutron scattering, in figures only. Not used.
- Phonon dispersion and shell model: Farley et al., Solid State Ionics
  28-30 (1988) 189, https://doi.org/10.1016/S0167-2738(88)80031-6: 55
  measured points at 293 K in a figure only, the shell model fitted to them
  in Table 1, and the elastic constants it gives in the text (c11 20.5,
  c12 2.7, c44 5.8 x 10^10 N/m^2).
- Zone centre modes: Osaka and Shindo, Solid State Commun. 51 (1984) 421,
  https://doi.org/10.1016/0038-1098(84)90126-1: TO 425, LO 737 and Raman
  523 cm^-1 at room temperature (abstract).
- Inelastic neutron scattering: Gupta et al., Phys. Rev. B 99 (2019)
  224304 (open access as arXiv:1903.08980), polycrystalline Li2O on IN4C
  (ILL) from 300 to 1273 K in neutron energy gain, shown in a figure only
  (the text gives peaks of the neutron weighted density of states at about
  30, 50, 65 and 90 meV).
  Not digitised: Li2O scatters mostly coherently (O), so the spectra are
  weak evidence for the VDOS (docs/process.md).
- EXFOR (2026-09-08): `ncdataprep exfor 'LI2O|LI-2-O|LI2-O|LITHIUM.?OXIDE'
  --process '' --emax 0`, `ncdataprep exfor '3-LI-CMP'` and `ncdataprep
  exfor '8-O-CMP' 'LI'` find no subentries, so there is no total cross
  section of Li2O to validate against, nor a test of the element data of
  NCrystal for Li2O.
- Phonons: phonondb mp-1960 (A. Togo, PBEsol, with Born charges, CC BY
  4.0), https://mdr.nims.go.jp/datasets/48e44fc4-465b-471f-af63-83589cfc2e7a,
  described in A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021.

The numbers read from the tables of these papers are in `input/*.csv`
(written by `scripts/fetch.py`, with provenance).

## Structure

The cell of the file (a=4.619 Aa, Zintl et al. 1934) is kept: it is 0.2%
above the neutron single crystal value at 293 K (4.610 Aa, Farley et al.
1991, while Hull et al. 1988 give 4.606(3) Aa from their neutron data and
4.611 Aa from their fit of the lattice parameters from 293 to 1603 K) and the
X-ray powder value at room temperature (4.6124(1) Aa, David et al. 2007).
With 4.610 Aa the density is 2.0258 g/cm3 instead of 2.0140 (0.6% more).
The Bragg cross sections of the structures differ from those of the file by
0.48% (David et al. 2007) to 0.97% (Cabana et al. 2004) on average, 0.67%
for Farley et al. 1991, mp-1960 (PBE) by 3.6%. Keeping 4.619 Aa or taking
4.610 Aa is a question in `open.json`:

![structures](results/plots/structures.svg)

Both sites are cubic (m-3m for O, -43m for Li), so their displacements are
isotropic: no `uij`.

## Dynamics

Candidates (`scripts/phonons.py`, `scripts/shellmodel.py`):

- **NCrystal 4.4.6**: phonondb of 2018 (mp-1960) through OCLIMAX (K.
  Ramic), grid from 24.7 meV.
- **phonondb** (the data file of the validation page): the phonondb calculation of mp-1960 at NIMS
  (PBEsol, with Born charges, a=4.5772 Aa, 0.7% below the measured one at
  293 K), phonopy on a 61^3 mesh (VDOS 99^3), no imaginary modes.
- **Materials Project**: force constants and Born charges of mp-1960
  (pheasy, a=4.5807 Aa), phonopy, no imaginary modes.
- **Shell model**: the model of Farley et al. 1988 (Table 1), fitted to the
  dispersion of 7Li2O at 293 K and to the zone centre modes of Osaka and
  Shindo (see "Shell model" below), at a=4.611 Aa, natural Li.

No own DFT calculation: not allowed for this review (computing limits).

![vdos](results/plots/vdos.svg)

### Shell model

`scripts/shellmodel.py` builds the model of Elcombe and Pryor (as defined
in M. M. Elcombe, J. Phys. C 5 (1972) 2702) with O in place of the cation
of fluorite: short range forces between the shells (A1, B1 O-Li, A2, B2 Li-Li
at a/2, A3, B3 O-O, A4, B4 Li-Li at a/sqrt(2), radial A and tangential B in
units of e^2/v), charges -2z (O) and z (Li), polarisabilities alpha =
Y^2/(k+T) and d = -T Y/(k+T) with T = 8/3 (A1+2 B1) for O and 4/3 (A1+2 B1)
for Li, Ewald sums from `ncdataprep.rocksalt`. The rigid ion part was
checked against the analytic elastic constants of Elcombe (identical).

With the parameters as printed in Table 1 (d(O) = -0.76 e, d(Li) = 0.02 e,
B2 = -0.09 e^2/v) the model is unstable (imaginary modes). The paper states
no sign convention for d (it refers to Elcombe and Pryor). Three printed
signs are changed here: with d(O) = +0.76 and d(Li) = -0.02 e the model is
stable, and with B2 = +0.09 e^2/v it also gives C11 204.9, C12 27.4, C44 62.7 GPa (the paper
states 205(9), 27(6) and 58(4) GPa for its fit) and the zone centre modes
53.6 (TO), 65.1 (Raman) and 91.6 meV (LO) with natural Li (53.4, 64.7 and
91.3 meV with 7Li), against 52.7, 64.8 and 91.4 meV measured. With B2 as
printed it gives C12 34.8 and C44 54.7 GPa and a Raman mode of 60.9 meV
(6% low). The sign of B2 in the printed table is likely a misprint or a
different convention. The model is a fit to the acoustic and lower optic
branches: its highest branches (61.8 and 105.1 meV at X) differ much from
phonondb (74.2 and 90.9 meV), and the paper says that the LO branch was not
observed by neutrons.

### Heat capacity

Cv of the candidates against Johnston and Bauer (1951), after removing the
part of thermal expansion, Cp - Cv = 9 alpha^2 K_T V T at 293 K (alpha and
K_T = (C11+2 C12)/3 of Hull et al. 1988: 4.6% of Cp at 299 K), carried to
lower temperatures as Cp - Cv = A Cp^2 T (Grueneisen relation), 1.2% at 156
K and 0.3% at 97 K:

![heatcapacity](results/plots/heatcapacity.svg)

| Cv / (Cp - (Cp-Cv)) - 1 | 41 K | 46 K | 52 K | 58 K | 74 K | 97 K | 127 K | 156 K | 204 K | 249 K | 299 K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +10.1% | +6.6% | +3.0% | +2.7% | +5.9% | +2.6% | +0.8% | +0.7% | +0.5% | +1.0% | +1.3% |
| phonondb | -11.1% | -11.4% | -12.2% | -10.5% | -3.6% | -3.4% | -3.0% | -2.1% | -1.2% | -0.2% | +0.3% |
| Materials Project | -9.9% | -10.0% | -10.6% | -8.9% | -1.8% | -1.9% | -1.8% | -1.1% | -0.6% | +0.2% | +0.7% |
| shell model | -9.2% | -8.9% | -8.9% | -6.4% | +3.2% | +5.1% | +5.4% | +5.1% | +3.8% | +3.4% | +2.9% |

Johnston and Bauer give their smoothed values as accurate within 0.2%
above 45 K and to 2% at 20 K (p. 1119), and below 30 K the empty
calorimeter took almost 90% of the heat. The same weight is given here to
every candidate in each range:

- From 46 to 58 K (inside the 0.2% range) no candidate agrees. NCrystal
  4.4.6 is 2.7% to 6.6% above the measurement, phonondb 10.5% to 12.2%,
  the Materials Project 8.9% to 10.6% and the shell model 6.4% to 8.9%
  below. NCrystal 4.4.6 is the closest there, but above the measured Cp
  (Cp - Cv is 0.02% of Cp at 52 K), which a harmonic Cv can not be, and
  with a low energy part (the E^2 extension below 24.7 meV) whose Debye
  temperature at 0 K (851 K) is 10% below that of the elastic constants
  measured at 293 K (950 K). The shell model, fitted to the dispersion
  measured by neutrons, is below the calorimetry there as the DFT
  candidates are, whose sound velocities are within 2% of the measured
  ones. So either the calorimetry is high there, beyond its stated
  accuracy, or all phonon calculations lack low energy modes: the data
  held do not tell (another measurement is asked for in `open.json`).
- From 74 to 156 K (inside the 0.2% range, Cp - Cv at most 1.2% of Cp):
  NCrystal 4.4.6 is 0.6% to 5.9% above (up to 5.8% above the measured Cp
  itself, a lower bound of its error), the shell model 3.2% to 5.7% above
  (up to 5.3% above Cp), phonondb 2.1% to 3.6% below and the Materials
  Project 1.1% to 2.1% below. The Materials Project is closer than
  phonondb by 0.9 to 1.7 points at every point of the range.
- From 204 to 299 K: NCrystal 4.4.6 +0.5% to +1.3%, phonondb -1.2% to
  +0.3%, the Materials Project -0.6% to +0.7%, the shell model +2.7% to
  +4.1%. Here the comparison rests on Cp - Cv (2.2% to 4.6% of Cp), which
  is uncertain (below).
- Below 30 K the measured points imply T^3 Debye temperatures of 704 K at
  17 K, 814 K at 23 K and 888 K at 30 K, below the 950 K of the elastic
  constants (phonondb 964 K and the Materials Project 956 K from their
  sound velocities), and they lie up to 50% above the smoothed values of
  the same paper at 25 K. They judge no candidate (shown on request on the
  validation page).

Cp - Cv: Hull et al. give the expansion at 293 K only through their fit
(eq. (5), p. 130) a0 = m0 + m1 (T-293) + m2 (T-293)^3 from 293 to 1603 K,
whose form makes d alpha/dT zero at 293 K. With the expansion
proportional to the harmonic Cv (Grueneisen relation with constant gamma
and K_T), matched to eq. (5) at 773 K (3.19e-5/K), it would be 2.32e-5/K
at 293 K (with the phonondb curves, 2.32e-5 to 2.37e-5 with the others)
instead of 2.782e-5, and Cp - Cv 31% smaller: 3.2% of Cp at 299 K, 1.6% at
204 K, 0.8% at 156 K. The ratios of all candidates then drop by 1.4 to 1.5
points at 299 K, 0.7 at 204 K, 0.3 to 0.4 at 156 K and 0.1 at 97 K: at
299 K NCrystal 4.4.6 -0.2%, phonondb -1.1%, the Materials Project -0.8%,
the shell model +1.4%. The differences between the candidates below 160 K
do not depend on it.

Entropy at 298.16 K (integrated from the Cp of Johnston and Bauer: 37.59(13)
J/(K mol Li2O), see Sources): NCrystal 4.4.6 -0.96%, phonondb -3.79%,
Materials Project -3.01%, shell model +1.51%. Thermal expansion adds 0.81
J/(K mol) (2.1%) to the measured entropy with eq. (5) of Hull et al., 0.56
J/(K mol) (1.5%) with the smaller Cp - Cv above, so a harmonic entropy
1.5% to 2.1% below the measured one is expected: NCrystal 4.4.6 is 0.5 to
1.2 points above that, the Materials Project 0.9 to 1.5 and phonondb 1.6
to 2.3 points below, the shell model 3.0 to 3.7 points above. Against the
printed 37.91 J/(K mol) all are 0.8% lower. Against NIST-JANAF up to 1200 K:

![thermo](results/plots/thermo.svg)

### Displacements

Against Farley et al. (1991), single crystal of 7Li2O (the mass of 7Li
changes the msd of Li at 293 K by -0.2% in the shell model):

| msd [Aa^2] | Li 293 K | O 293 K | Li 873 K | O 873 K |
| --- | --- | --- | --- | --- |
| measured | 0.00937(25) | 0.00507(13) | 0.0308(4) | 0.01811(13) |
| NCrystal 4.4.6 | 0.00984 (+5.0%, +1.8 sigma) | 0.00595 (+17.5%, +7.0 sigma) | 0.02452 (-20%) | 0.01560 (-14%) |
| phonondb | 0.00919 (-2.0%, -0.7 sigma) | 0.00549 (+8.4%, +3.4 sigma) | 0.02259 (-27%) | 0.01423 (-21%) |
| Materials Project | 0.00928 (-1.0%, -0.4 sigma) | 0.00554 (+9.3%, +3.7 sigma) | 0.02286 (-26%) | 0.01436 (-21%) |
| shell model | 0.00988 (+5.4%, +2.0 sigma) | 0.00550 (+8.6%, +3.4 sigma) | 0.02462 (-20%) | 0.01425 (-21%) |

phonopy on the same force constants gives Li 0.00912 and O 0.00543 Aa^2
(phonondb) and 0.00922 and 0.00548 (Materials Project) at 293 K. At 873 K
all harmonic curves are 14% to 27% below the measured values: Li2O expands
strongly (alpha rises with (T-293)^2) and its Li sublattice is strongly
anharmonic towards the fast ion phase. At the higher temperatures of
Farley et al. (model II at 1123 K, model IV above, with up to 17% of the
Li off their sites at 1603 K) the gap grows: the phonondb curves are 31%
(Li) and 25% (O) below the measured msd at 1123 K and 49% and 47% at
1603 K, NCrystal 4.4.6 25% and 18%, and 45% and 42%. None of the files
describes Li2O there (see Review). The msd of O at 293 K is 8% to 9%
above the measured one for all three lattice dynamical candidates,
including the shell model fitted to the measured dispersion: a common
cause (the measurement, or modes that none of the models has) is more
likely than an error of one calculation. That of the file is 17.5% above.

![msd](results/plots/msd.svg)

### Dispersion

![dispersion](results/plots/dispersion.svg)

| | TO | Raman | LO | sound velocities (vs Hull et al., 293 K) |
| --- | --- | --- | --- | --- |
| measured [meV] | 52.69 | 64.84 | 91.38 | 5376 to 9973 m/s |
| phonondb | +7.6% | +3.8% | -3.2% | +0.6% to +1.6% |
| Materials Project | +6.7% | +5.2% | -3.6% | -0.4% to +2.0% |
| shell model | +1.7% | +0.4% | +0.2% | (C11, C12, C44 as fitted) |

phonondb has the zone centre optic modes too stiff (TO +7.6%) at its
relaxed cell 0.7% below the measured one, the acoustic branches within 2% of
the measured sound velocities. The lowest mode at X is an optic mode of Li
at 30.5 meV in phonondb (30.0 meV in the Materials Project, 33.3 meV in the
shell model).

### Comparison of the candidates

All checks, with the same weight for every candidate (docs/process.md
puts the msd first, through the Bragg intensities):

| check (uncertainty) | NCrystal 4.4.6 | phonondb | Materials Project | shell model |
| --- | --- | --- | --- | --- |
| msd of Li at 293 K (2.7%) | +5.0% (+1.8 sigma) | -2.0% (-0.7 sigma) | -1.0% (-0.4 sigma) | +5.4% (+2.0 sigma) |
| msd of O at 293 K (2.6%) | +17.5% (+7.0 sigma) | +8.4% (+3.4 sigma) | +9.3% (+3.7 sigma) | +8.6% (+3.4 sigma) |
| Cv 46 to 58 K (0.2%) | +2.7% to +6.6% | -12.2% to -10.5% | -10.6% to -8.9% | -8.9% to -6.4% |
| Cv 74 to 156 K (0.2%, Cp - Cv up to 1.2%) | +0.6% to +5.9% | -3.6% to -2.1% | -2.1% to -1.1% | +3.2% to +5.7% |
| Cv 204 to 299 K (Cp - Cv 2.2% to 4.6%, up to 31% less) | +0.5% to +1.3% | -1.2% to +0.3% | -0.6% to +0.7% | +2.7% to +4.1% |
| entropy at 298.16 K, against 1.5% to 2.1% below (0.35%) | +0.5 to +1.2 points | -2.3 to -1.6 points | -1.5 to -0.9 points | +3.0 to +3.7 points |
| Debye temperature at 0 K from Cv at 2 K (elastic constants at 293 K: 950 K) | 851 K | 970 K | 963 K | 885 K |
| TO, Raman, LO modes | | +7.6%, +3.8%, -3.2% | +6.7%, +5.2%, -3.6% | +1.7%, +0.4%, +0.2% |
| sound velocities | | +0.6% to +1.6% | -0.4% to +2.0% | fitted |

- NCrystal 4.4.6: the msd of O is 7 sigma high, and Cv is above the
  measured Cp by up to 6.6% from 46 to 97 K, which a harmonic Cv can not
  be. It is the closest from 46 to 58 K, through a low energy part with
  a Debye temperature 10% below that of the elastic constants, and in
  entropy with the smaller Cp - Cv (with eq. (5) of Hull et al. the
  Materials Project is, 0.9 points below against 1.2 above).
- phonondb and the Materials Project are not told apart by the msd: 0.4
  sigma apart for both elements, both within 1 sigma for Li and 3.4 to 3.7
  sigma high for O. The Materials Project is closer in heat capacity from
  46 to 156 K (by 1.4 to 1.6 points from 46 to 58 K and 0.9 to 1.7 points
  from 74 to 156 K, beyond the 0.2% of the measurements and independent
  of Cp - Cv) and in entropy (0.8 points). phonondb is closer in the Raman
  (1.4 points) and LO (0.4 points) modes, the Materials Project in the TO
  mode (0.9 points). Their Bragg cross sections at 293 K differ by 0.13% on
  average (0.8% at most), the cross sections without Bragg scattering by
  less than 0.03%.
- The shell model has the right zone centre modes, but Cv above the
  measured Cp by up to 5.3% from 74 to 156 K, which a harmonic Cv can not
  be.

None passes all checks. `output/Li2O_sg225_LithiumOxide.ncmat`, the data
file of the validation page, has the phonondb curves because they come
from the same force constants as the curves of NCrystal 4.4.6 (the change
is their processing, with phonopy from 2 meV, with Born charges), not
because the measurements favour them: on the measurements the Materials
Project is ahead in heat capacity and entropy, phonondb in two of the
three zone centre modes, and neither in the msd. Whether to replace the
curves, and by which candidate, is left to the maintainer (`open.json`).

Effect on cross sections (`scripts/plots.py`, summary): without Bragg
scattering the phonondb file scatters 0.03% less than NCrystal 4.4.6 at
293 K below 6.4 Aa (0.01% at 20 K). Its Bragg cross sections at 293 K
differ from those of NCrystal 4.4.6 by 1.2% on average (7.0% at most):

![xs](results/plots/xs.svg)

## Validation

`results/datalib/` holds the validation page for the phonondb file
(`output/Li2O_sg225_LithiumOxide.ncmat`) as final: heat capacity against
Johnston and Bauer (Table I, the points below 30 K on request), entropy against Johnston and Bauer and
NIST-JANAF, msd of Li and O against Farley et al. 1991 (293 and 873 K), no
VDOS plot (no tabulated spectra), and the dispersion against Osaka and
Shindo (zone centre) and the sound velocities of Hull et al., with the
branches of phonondb, the Materials Project and the shell model. Extra data
files: the Materials Project and shell model curves.

## Open issues

- The decision on the VDOS curves (`open.json`).
- The msd of O at 293 K: all lattice dynamical candidates are 8% to 9%
  above the single crystal neutron value of Farley et al. 1991. Another
  measurement of the displacements would settle it.
- The heat capacity from 46 to 58 K: every candidate misses the only
  measurement (Johnston and Bauer 1951, given as accurate within 0.2%) by
  2.7% to 12.2%, NCrystal 4.4.6 above it, the others below. Below 30 K it
  is dominated by the empty calorimeter. Another measurement would
  decide.
- The thermal expansion at 293 K is known only from the fit of Hull et al.
  1988 (eq. (5)): Cp - Cv may be up to 31% smaller, which moves the
  heat capacity ratios near 300 K by up to 1.5 points.
- The lattice parameter (`open.json`): 4.619 Aa of Zintl et al. 1934 or
  4.610 Aa of Farley et al. 1991.
- The measured dispersion of Farley et al. 1988 is only in a figure, and
  so are the INS spectra of Gupta et al. 2019 (open access, not digitised)
  and the dispersion of Ishii et al. 1995 (requested, read: no tables). No
  tabulated measurement covers the upper optic branches, where the
  candidates differ most.
- The shell model uses three parameters with signs other than printed (see
  "Shell model").
