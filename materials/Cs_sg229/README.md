# Cs_sg229

A new material: caesium in its bcc structure, requested for McStas (its
powder examples), the last alkali metal missing from the library.

## Summary

`results/Cs_sg229.ncmat`, a new file, and a proposal for its VDOS in
`output/Cs_sg229.ncmat`:

- **Structure** bcc (Im-3m), a=6.067 Aa, the X-ray cell at 78K of
  Barrett 1956 (COD 9011011), stated as such in the header. No measured
  cell near room temperature is held: there the cell is about 1.6%
  larger (estimated), so the density at room temperature is about 5%
  too high and Bragg edges 1.6% too short ((110) at 8.58 Aa). Cs melts
  at 301.6K, so the file applies from 0 to 301.6K.
- **VDOS, proposed (not applied):** calculated from the
  seventh-neighbour Born-von Karman force constants that Mizuki and
  Stassis 1986 fitted to the phonons they measured on single crystals at
  280K (`output/Cs_sg229.ncmat`). Its branches are within 4.8% (rms) of
  the 67 measured frequencies (median error 5.7%), its Debye temperature
  at 0K is 41.2K (40.0(10)K from calorimetry), and its msd at 293K,
  0.266 Aa^2, is within 2% of that of the force constants Nuecker and
  Buchenau 1985 fitted to other measurements at 290K. The entropy at
  298K implies energies 3.7% higher. Like every room temperature
  spectrum it is too soft at low temperatures (Cv 19% too high at 10K).
- **VDOS of `results/Cs_sg229.ncmat`** (unchanged): own DFPT (PBE) scaled
  by 0.906 to the entropy at 298.15K. Its branches are 11.9% (rms) from
  the measured frequencies and 4.9% too high on average, and its msd at
  293K is 15% below the proposal (Bragg cross sections at 1 Aa 22%
  higher). The msd of Peng et al. 1996, which it matches within 1.8%,
  rests on the spectrum of Nuecker and Buchenau at 50 and 100K, not at
  room temperature (see Dynamics).
- Table II of Nuecker and Buchenau has two problems: the row 2XY can only
  be 2YY, and 3XY at 50K (+32.5 dyn/cm) makes the model unstable (see
  Dynamics). Their 50K set is not used.
- No uij (cubic site). Total cross sections: absorption dominates (29.0 b
  at 25.3 meV against 3.8 b scattering), and the file is within 3% of
  Hickman 1965 below 0.8 eV.

Candidates on the validation page: the scaled DFPT curve of
`results/Cs_sg229.ncmat`, the force constants of Nuecker and Buchenau at
100 and 290K, the unscaled DFPT curve, the same calculation at the
measured cell at 5K, and harmonic phonons of the machine-learned
potentials SevenNet-omat and MACE-MPA-0. All calculated spectra are too
stiff near room temperature.

## Review of the existing file

None: NCrystal 4.4.6 has no Cs file. phonondb has no entry for Cs, and
the Materials Project phonons of mp-1 are unstable (see Dynamics).

## Sources

- COD 9011011, 9011010, 9008533, 9008532 (CC0): Cs in its bcc structure
  at 78 and 5K, all from Barrett 1956. The other Cs entries of COD are
  phases at high pressure (fcc Cs-II, Cs-IV to Cs-VI).
- C. S. Barrett, "X-ray study of the alkali metals at low temperatures",
  Acta Cryst. 9 (1956) 671, https://doi.org/10.1107/S0365110X56001790:
  a=6.067(2) Aa at 78K (average of six values from 6.054 to 6.079) and
  6.045(2) Aa at 5K, no transformation on cooling.
- Materials Project mp-1 (CC BY 4.0): CIF (PBE, a=6.257 Aa), and force
  constants (pheasy, 3x3x3 supercell of 27 atoms, a=6.011 Aa, stability
  class "gamma_artifact", 21% of its DOS imaginary).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): adopted Cp and entropy
  of Cs from 5 to 298.15K (Table 6.5, from the calorimetry of Lien and
  Phillips 1964, Martin 1970 and Filby and Martin 1965, values typed into
  `scripts/plots.py` from the text of the reprint and checked against the
  page image), electronic heat capacity gamma=3.60(10) mJ/(K^2 mol), Debye
  temperature at 0K 40.0(10)K (Table 6.1) and melting point 301.6(1)K
  (Table 6.3). Its Table 1.1 gives a=6.465 Aa at 298K for bcc Cs: that is
  the cell of fcc Cs-II at 2.3 GPa (Weir et al. 1971, COD 9012722), not of
  bcc Cs (see Open issues).
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: a model of the Debye-Waller
  factor with moments of the VDOS of Nuecker and Buchenau 1985 (Table 1,
  Cs coefficients typed into `scripts/plots.py`, temperature not
  stated). Their spectrum at 50 and 100K (see Dynamics).
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
  factors and absorptive scattering factors of elemental crystals", Acta
  Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X: B of
  Cs from 75 to 295K calculated from the VDOS of Sears and Shelley
  (Table 36, typed into `scripts/plots.py`). Not independent of Sears and
  Shelley, so harmonic displacements of the phonons at 100K.
- J. Mizuki and C. Stassis, "Lattice dynamics of bcc Cs", Phys. Rev. B 34
  (1986) 5890, https://doi.org/10.1103/PhysRevB.34.5890: phonon
  frequencies of single crystals at about 280K (Table I, 67 values with
  errors), force constants of a seventh-neighbour Born-von Karman fit
  (Table II, dyn/cm with errors) with C11, C44, C12 = 1.60, 1.44,
  0.99(5) GPa, and the Debye temperature at 0K of the fit, 42.2K (text,
  p. 5892). No cell is printed. Tables in `input/mizuki1986_table*.csv`.
- N. Nuecker and U. Buchenau, "Phonons in cesium", Phys. Rev. B 31 (1985)
  5479, https://doi.org/10.1103/PhysRevB.31.5479: Born-von Karman constants
  up to the third neighbour fitted to time-of-flight spectra of
  polycrystals at 50, 100 and 290K (Table II, no errors), elastic
  constants (Table I, theirs and the ultrasonic ones of Kollarits and
  Trivisonno 1968 at 4 and 78K), and frequencies of their models at
  symmetry points (Table III). No cell is printed (the positions of the
  (110) and (002) reflections in the text, 1.475 and 2.086 1/Aa, give
  a=6.02 Aa, temperature not stated). Tables in
  `input/nucker1985_table*.csv`.
- NIST-JANAF table Cs-002 (Cs, crystal), Cp.
- EXFOR 12004002: J. B. Hickman, total cross section of Cs from 0.016 to
  4.4 eV (parallel slit chopper, 1965). EXFOR 12087002: A. Brazos, total
  cross section from 0.028 to 0.3 eV (crystal spectrometer, 1966). EXFOR
  has no sample description or temperature for either.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'55-CS-(0|133)\('` with `--emax 1` (15 subentries),
  `'55-CS-' --process '' --emax 1` (62: scattering lengths, absorption,
  resonance parameters, transmissions of CsF and of Cs in the resonance
  region), `'CESIUM' --process ''` (16: also CsI and CsCl, Landon 1954).
  Hickman and Brazos are the only total cross sections of Cs metal in the
  thermal range.
- Phonons: phonondb has no entry for Cs (elemental metals are absent).
  Own DFPT (`scripts/dft.py`) and three machine-learned potentials
  (`scripts/mlip.py`), see Own calculation. Landolt-Boernstein III/13a
  (1981, held) has no phonons of Cs.
- Calorimetry of Cs metal at low temperatures: Lien and Phillips 1964
  (Phys. Rev. 133 (1964) A1370), McCollum and Silsbee 1962 (Phys. Rev.
  127 (1962) 119), Filby and Martin 1965 and Martin 1970, all closed
  access (no free copy found), used through the evaluation of Alcock et
  al.
- Not held (closed access, in `open.json`): Anderson and Swenson 1985 (the
  volume of Cs at room temperature).

## Structure

bcc (Im-3m), Cs at (0,0,0). Barrett 1956 measured a=6.067(2) Aa at 78K
(six values from 6.054 to 6.079 Aa) and 6.045(2) Aa at 5K, and found no
transformation of Cs on cooling or cold work (unlike Li and Na). The
78K cell is used: it is measured, and nearer the temperatures of use
than the 5K one. Cells at room temperature are not in COD, nor in any
held source:

- Table 1.1 of Alcock et al. 1994 (from Pearson's handbook) gives 6.465
  Aa at 298K: the cell of fcc Cs-II at 2.3 GPa (Weir et al. 1971, COD
  9012722), checked on the page image. An upstream error, for
  UPSTREAM_ERRORS.md.
- arXiv:1703.03972 quotes 6.178 Aa, citing Takemura et al. 1982 (not
  held).
- A Grueneisen estimate from the heat content between 78 and 293K
  (5826 J/mol from Table 6.5 of Alcock et al., gamma=1.14 from the
  abstract of Anderson and Swenson 1985, bulk modulus 1.6 to 2.0 GPa, a
  range about the 1.95 GPa of the all-electron PBE equation of state below,
  as no measured value was read) gives dV/V=4.9 to 6.2%, a=6.165 to 6.189
  Aa at 293K.

Mizuki and Stassis 1986 estimate the thermal expansion of the lattice
as about 6% (p. 5891, without saying from which temperature, nor whether
in volume): 6% in volume from the 5K cell would be a=6.163 Aa. Their
elastic constants follow from their force constants with a=6.14 Aa (see
Dynamics). Both are 0 to 0.8% below the estimate.

So at room temperature the cell of the file is about 1.6% too small.
Anderson and Swenson 1985 (closed access) would give the volume at 295K,
as for K_sg229 (`papers_wanted`). Bragg cross sections of the structures
compared (mp-1 is the PBE cell, 3% larger than the 78K one):

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

Two sets of measured phonons are held, each with Born-von Karman force
constants fitted to them:

- Mizuki and Stassis 1986: 67 frequencies measured on single crystals at
  about 280K along [xi00], [xixi0] and [xixixi] (Table I, median error
  5.7%), and the force constants of a seventh-neighbour fit (Table II, 19
  constants with errors).
- Nuecker and Buchenau 1985: force constants up to the third neighbour (7
  constants, no errors) fitted to time-of-flight spectra of polycrystals at
  50, 100 and 290K (Table II), with the elastic constants included in the
  fits ("reduced to four" free parameters, p. 5480). Their frequencies are
  only given as those of the fitted models (Table III, error about 5%).

The candidates are judged against the frequencies of Mizuki and Stassis,
the evaluated heat capacity and entropy of Alcock et al. 1994
(gamma=3.60 mJ/(K^2 mol) subtracted) and the Debye temperature at 0K
from calorimetry (40.0(10)K, Alcock et al. Table 6.1). No measured
Debye-Waller factor or msd of Cs was found.

### Force constants from measured phonons

`scripts/candidates.py` (`ncdataprep.bvk`). Neither paper states the
neighbour vectors, the axes of the components or the sign convention.
With the bcc shells 111, 200, 220, 311, 222, 400 and 331 (units a/2), the
components as printed (4XZ standing for 4XY=4XZ of the neighbour at
(3,1,1), 7YZ for 7XZ=7YZ at (3,3,1)) and M w^2 an eigenvalue of
sum Phi (1 - cos q.r), the tables are reproduced:

- Mizuki and Stassis: the branches are within 4.8% (rms) of Table I,
  mean -0.0%, chi^2 per point 0.71 against the printed errors. The
  elastic constants of the force constants are c11, c44, c12 = 1.600,
  1.437, 0.988 GPa at a=6.14 Aa against 1.60, 1.44, 0.99(5) printed. The
  paper gives no cell: the constants scale as 1/a, so it used about 6.14
  Aa (1.620, 1.454, 1.000 GPa at the 78K cell of Barrett, 1.591, 1.429,
  0.982 GPa at 6.177 Aa, the middle of the estimate of the cell at 293K
  in Structure). Debye temperature at 0K from the sound velocities 41.2K
  (independent of the cell), against 42.2K in the text (p. 5892, from
  their spectrum).
- Nuecker and Buchenau at 100 and 290K (2XY read as 2YY): all seven
  frequencies of Table III within 0.005 THz of the printed ones (e.g. at
  290K H 1.011, N 0.222, 0.572, 1.036, Lambda1 0.909, P 0.766 and F1 at
  xi=0.7 0.423 THz against 1.01, 0.22, 0.57, 1.04, 0.91, 0.77, 0.42). At
  the 78K cell the 100K constants give c44=1.476, c'=0.204 and cn=3.729
  GPa, the ultrasonic values of Kollarits and Trivisonno at 78K in their
  Table I (1.48, 0.20, 3.74): the fits were tied to these. The 290K
  constants give c44=1.077 and c'=0.098 GPa at 6.177 Aa (their Table I:
  1.2(3) and 0.10(3)).

Problems in Table II of Nuecker and Buchenau (both transcriptions agree
with the print):

- The row 2XY: XY vanishes by symmetry for a neighbour at (2,0,0), so it
  is 2YY (as for Ba in Buchenau et al. 1984). Read so, Table III is
  reproduced.
- 3XY at 50K is printed +32.5 dyn/cm, at 100 and 290K -38.0 and -45.8.
  With +32.5 the transverse branch along [xixi0] polarised along [1,-1,0]
  is unstable near q=0 (c'=-0.22 GPa against 0.19(5) of Table I), though
  the model reproduces the 50K column of Table III (Lambda1 0.969, F1
  0.488 THz, printed 0.97, 0.49). With -32.5 it gives c44, c' and cn
  equal to those of the 100K set to 0.1% (the Kollarits values it was
  tied to), but Lambda1 0.948 and F1 0.429 THz. A misprint candidate that
  the paper can not settle: the 50K set is not used (its spectrum is
  drawn as one curve with that at 100K in their Fig. 3).

The spectrum that Sears and Shelley 1991 compiled from Nuecker and
Buchenau (temperature not stated there) is that at 50 and 100K: the 100K
force constants reproduce its moments <1/E> within 0.3%, <E^2> within
0.1% and <1/E^2> within 3%, and its largest frequency within 0.7% (1.082
against 1.09 THz), while the 290K constants give +6%, -7.5%, +18.5% and
-5%. So the B of Peng et al. 1996, calculated from it, are harmonic
displacements of the phonons at 100K: right at 100K, too small near room
temperature.

The force constants of Mizuki and Stassis and those of Nuecker and
Buchenau at 290K describe the phonons near room temperature with
different detail (7 against 3 shells): the latter are 15.8% (rms) from
the frequencies of Mizuki and Stassis, 23% for T1 along [xixi0] and for L
along [xixixi] (the dip near xi=2/3), and their Debye temperature at 0K
is 30.8K. Yet their msd at 293K agree within 2% (0.266 and 0.272 Aa^2).

### Own calculation

`scripts/dft.py`: DFPT with Quantum ESPRESSO 7.6 (`ncdataprep.qe`), PBE,
SG15 ONCV pseudopotential (9 valence electrons), 40 Ry, k-points
16x16x16, Marzari-Vanderbilt smearing 0.01 Ry, q-points 4x4x4 (8
irreducible), one atom per primitive cell, at a=6.045 Aa (measured at
5K) and a=6.160 Aa. On four cores about 2 hours per cell. Pressures
at 6.045 and 6.160 Aa: +0.110 and -0.012 GPa. The all-electron PBE
equation of state of ACWF (Bosoni et al. 2024,
`input/acwf_ae_pbe_cs.json`) has its minimum at 116.84 Aa^3 per atom,
a=6.160 Aa, B=1.95 GPa: the pseudopotential reproduces it. PBE thus
overestimates the cell by 1.9% against 5K.

Convergence (tests not kept): the soft transverse branch along [110]
(T1, elastic constant c') depends on the sampling of the Fermi surface.
A direct calculation at q=(1/8,1/8,0)2pi/a (a=6.045 Aa) gives 0.228,
0.331 and 0.454 THz with k-points 10x10x10 and smearing 0.02 Ry, and
0.198, 0.311 and 0.444 THz with 16x16x16 and 0.01 Ry (by 13%, 6% and 2%
lower), hence the settings used. With 10x10x10 and 0.02 Ry the curve at
6.160 Aa has a 2% higher mean energy and a 12% lower msd at 293K
(0.162 against 0.184 Aa^2), its Cv at 5K is 10% lower, and it needs a
scaling of 0.881 to match the entropy at 298.15K. At H the denser
settings change the frequency by 0.3% (1.0571 against 1.0539 THz at
6.045 Aa), and 50 Ry changes the pressure by 0.009 GPa against 40 Ry.
The q-grid: the Fourier interpolation of the 4x4x4 grid gives 0.142,
0.276 and 0.425 THz at q=(1/8,1/8,0) (a=6.045 Aa), 28%, 11% and 4% below
the direct calculation, so near Gamma the interpolated soft branch is
too soft rather than too stiff. A 6x6x6 grid (16 irreducible q-points,
about 4 hours per cell on four cores) would show how much this changes
the curve (`open.json`).

`scripts/mlip.py` (outside the repository environment, in the Python
environments of materials/LiFePO4_sg62_LithiumIronPhosphate, versions in
`output/mlip_<model>/result.json`): harmonic phonons of universal
machine-learned potentials by finite displacements (0.01 Aa, plus and
minus) in a 4x4x4 supercell of the cubic cell (128 atoms), at the same
two cells, 15 to 20 CPU seconds per potential. Pressures at 6.045 and
6.160 Aa: SevenNet-omat (7net-mf-ompa, omat24 modality) +0.087 and
-0.083 GPa, MACE-MPA-0 +0.17 and +0.13 GPa, MACE-OMAT-0 +0.47 and +0.40
GPa. MACE-OMAT-0 is unstable at both cells (6.4% of the modes imaginary,
the transverse branch near N), MACE-MPA-0 at 6.160 Aa (0.01%). MatterSim
v1 (5M) gives no forces at all: its cutoff of 5 Aa is below the distance
of nearest neighbours (5.24 Aa).

Materials Project mp-1 (`input/mp-1_force_constants.json.xz`): pheasy
force constants in a 3x3x3 supercell of 27 atoms at a=6.011 Aa, 24% of
the modes imaginary on our mesh (21% of the DOS by the Materials Project,
stability class "gamma_artifact"). Not usable.

Mesh: energies on a jittered 48^3 mesh of the Brillouin zone with the
region near q=0 four times finer and finer again at the lowest energies
(`scripts/candidates.py`, as `ncdataprep.bvk.mesh_energies`, the same
points at both cells), 96^3 for the Born-von Karman models,
binned to 200 points for the data files.

### Candidates

| Candidate | branches against Mizuki and Stassis, rms (mean) | Debye T at 0K | msd 293K [Aa^2] | energies from entropy, 298K | 100K | Cv at 10K |
| --- | --- | --- | --- | --- | --- | --- |
| **Mizuki and Stassis 1986, 280K (proposed)** | 4.8% (-0.0%) | 41.2K | 0.266 | +3.7% | +14.0% | +19.0% |
| Nuecker and Buchenau 1985, 290K | 15.8% (+3.2%) | 30.8K | 0.272 | -2.1% | +7.6% | +11.8% |
| Nuecker and Buchenau 1985, 100K | 16.4% (+9.9%) | 38.7K | 0.222 | -6.8% | +2.4% | +6.2% |
| DFPT a=6.160, x0.906 (results/) | 11.9% (+4.9%) | 43.8K | 0.226 | 0.0% | +9.9% | +16.2% |
| DFPT a=6.160 | 19.8% (+15.8%) | 48.3K | 0.185 | -9.4% | -0.5% | +3.6% |
| DFPT a=6.045 (5K cell) | 27.0% (+23.9%) | 50.8K | 0.162 | -15.5% | -7.1% | -5.0% |
| SevenNet-omat a=6.160 | 36.6% (+30.7%) | 43.0K | 0.153 | -21.3% | -13.5% | -14.8% |
| MACE-MPA-0 a=6.045 | 30.1% (+22.7%) | 28.3K | 0.198 | -18.2% | -10.1% | -10.1% |

Branches by polarisation, followed through crossings (along [xixixi] L
falls below T beyond xi=0.55), at the same reduced q for all. Debye
temperature at 0K from the sound velocities (`candidates.theta0`, energies
at |q|=0.01 2pi/a), against 40.0(10)K from calorimetry (Alcock et al.
Table 6.1). For the calculations these come from the Fourier interpolation
of a 4x4x4 grid (DFPT) or supercell (potentials), so they are rough
(DFPT a=6.160 Aa: 46.5K from the modes below 0.15 of the largest
energy). msd from the curves of the data files. Energies from entropy:
the relative change of the phonon energies that the entropy of Alcock et
al. implies against the curve (positive: the curve is too soft). Cv against Cp - gamma T.

![VDOS](results/plots/vdos.svg)

Phonon branches against the frequencies measured by Mizuki and Stassis:

![Dispersion](results/plots/dispersion.svg)

The calculated spectra are stiffer than the measured branches
everywhere, most for the soft modes: T1 along [xixi0] and the dip of L
along [xixixi] near xi=2/3 (0.30(3) THz measured at xi=0.667, 0.27 THz from
the force constants of Mizuki and Stassis, 0.41 THz for the scaled DFPT
and the 290K constants of Nuecker and Buchenau, 0.58 THz for
SevenNet-omat). Zone boundary frequencies
[THz]: Mizuki and Stassis H 0.897 (measured 0.895(50)), N 0.231, 0.583,
1.075, Nuecker and Buchenau 290K H 1.011, N 0.222, 0.572, 1.036, scaled
DFPT H 0.903, N 0.227, 0.602, 0.972, unscaled DFPT H 0.997, N 0.251,
0.665, 1.073, SevenNet-omat H 1.184, N 0.331, 0.869, 1.147, MACE-MPA-0 H
1.157, N 0.320, 0.752, 1.196.

Cv against Cp minus gamma T, and the mean shift of the phonon energies
the entropy implies at each temperature (bottom):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 5 | 10 | 20 | 50 | 100 | 150 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, Mizuki and Stassis | +44.8% | +19.0% | +5.3% | -0.4% | -2.9% | -5.7% | -8.1% | -19.9% |
| Nuecker and Buchenau 290K | +23.5% | +11.8% | +3.5% | -0.7% | -2.9% | -5.7% | -8.1% | -19.9% |
| Nuecker and Buchenau 100K | +10.0% | +6.2% | +1.8% | -1.0% | -3.0% | -5.7% | -8.1% | -20.0% |
| DFPT x0.906 | +22.8% | +16.2% | +5.4% | -0.4% | -2.8% | -5.7% | -8.1% | -19.9% |
| DFPT unscaled | -0.5% | +3.6% | +1.2% | -1.1% | -3.0% | -5.8% | -8.1% | -20.0% |
| energies from entropy: Mizuki and Stassis | +19.9% | +19.2% | +17.5% | +15.9% | +14.0% | +12.0% | +9.7% | +3.7% |
| Nuecker and Buchenau 290K | +14.3% | +11.3% | +10.4% | +9.3% | +7.6% | +5.7% | +3.6% | -2.1% |
| Nuecker and Buchenau 100K | +5.6% | +4.8% | +4.7% | +3.9% | +2.4% | +0.6% | -1.5% | -6.8% |
| DFPT x0.906 | +7.9% | +10.5% | +11.8% | +11.4% | +9.9% | +8.0% | +5.7% | 0.0% |
| DFPT unscaled | -2.3% | +0.1% | +1.3% | +0.9% | -0.5% | -2.2% | -4.2% | -9.4% |

The entropy at 298.15K (84.02 J/(K mol) without gamma T) implies a
geometric mean phonon energy of 2.405 meV, against 2.631 meV at 100K: the
phonons soften by 9% from 100 to 298K. The measured phonons show the same
trend: from 100 to 290K the geometric mean energy of the force constants
of Nuecker and Buchenau falls by 4.8% (2.583 to 2.458 meV), and at the
temperatures of their measurements the entropy implies energies within
2.4% of both sets (+2.4% at 100K, -2.1% at 298K). The force constants of
Mizuki and Stassis are softer than the entropy implies at 280K, by 5.1%
(3.7% at 298K), within the errors of the measured frequencies (median
5.7%). The quasi-harmonic part from the calculations (mean ln E of DFPT
-6.6% from a=6.045 to 6.160 Aa, a Grueneisen parameter of 1.22) and the
thermal expansion (about 5% in volume from 78 to 293K) explain about 6%
of the softening, the rest is intrinsic anharmonicity near the melting
point.

![msd](results/plots/msd.svg)

msd against Peng et al. 1996 (B/8pi^2 from the spectrum of Sears and
Shelley, that of Nuecker and Buchenau at 50 and 100K):

| T [K] | 77 | 150 | 200 | 250 | 293 |
| --- | --- | --- | --- | --- | --- |
| Peng et al. 1996 [Aa^2] | 0.0606 | 0.1171 | 0.1547 | 0.1912 | 0.2214 |
| Mizuki and Stassis [Aa^2] | 0.0704 | 0.1365 | 0.1819 | 0.2273 | 0.2664 |
| Nuecker and Buchenau 290K | +2.0% | +2.0% | +2.0% | +2.0% | +2.0% |
| Nuecker and Buchenau 100K | -16.5% | -16.6% | -16.6% | -16.6% | -16.6% |
| DFPT x0.906 | -15.3% | -15.3% | -15.3% | -15.4% | -15.4% |
| DFPT unscaled | -30.4% | -30.5% | -30.5% | -30.5% | -30.5% |
| MACE-MPA-0 | -25.5% | -25.7% | -25.7% | -25.7% | -25.7% |

(percentages against Mizuki and Stassis). The msd weighs soft modes most,
which the calculated spectra lack: so the DFPT curve, scaled to fit the
entropy at 298K, gives 15% less than the measured phonons near room
temperature. It matched Peng et al. only because both are stiffer than
the phonons at room temperature (the DFPT shape, the phonons at 100K).
The msd at 293K from measured phonons is 0.266 (Mizuki and Stassis) and
0.272 Aa^2 (Nuecker and Buchenau 290K). With the energies of Mizuki and
Stassis scaled by 1.037 to fit the entropy at 298K it would be 7% lower
(0.252 against 0.271 Aa^2 at 298K).

Bragg cross sections at 1 Aa against the proposal (2 Aa in brackets):

| T [K] | 20 | 80 | 293 |
| --- | --- | --- | --- |
| DFPT x0.906 (results/) | +13.8% (+5.1%) | +19.1% (+15.0%) | +22.5% (+22.5%) |
| DFPT unscaled | +30.9% (+10.4%) | +46.2% (+33.5%) | +54.6% (+54.5%) |
| Nuecker and Buchenau 290K | -1.6% (-0.6%) | -2.1% (-1.7%) | -2.4% (-2.4%) |
| Nuecker and Buchenau 100K | +15.1% (+5.5%) | +20.9% (+16.3%) | +24.7% (+24.7%) |

Trade-off by temperature (`tradeoff` in `scripts/plots.py`): with the
proposed curve scaled at each temperature to the entropy, as an estimate
of the phonons there, the proposal gives msd 34%, 32% and 25% too high
at 20, 80 and 150K (0.0196 against 0.0146, 0.0731 against 0.0556, 0.1365
against 0.1088 Aa^2), 20% at 200K and 8% at 298K (Bragg cross sections
at 1 Aa 21%, 25%, 22%, 19% and 9% too low). The force constants of
Nuecker and Buchenau at 100K are within 10% in msd from 80 to 200K (14%
at 20K).

Not proposed:

- The scaled DFPT (`results/Cs_sg229.ncmat`): it fits the entropy at 298K
  by construction, but its branches are 11.9% (rms) from the measured
  ones, 4.9% too high on average, and too stiff for the soft modes, so
  its msd at 293K is 15% below both sets of measured phonons. An
  empirical correction of a calculation, where measured phonons at the
  temperature of use are held.
- The force constants of Nuecker and Buchenau at 290K: msd within 2% of
  the proposal and closer to the entropy at 298K (-2.1%), but 15.8% from
  the measured branches, and a Debye temperature at 0K of 30.8K.
- Low temperature curves (Nuecker and Buchenau at 100K, the unscaled
  DFPT): better below 150K, but 7 to 9% too stiff at 298K, with msd 17
  to 31% below the measured phonons at 293K. Cs is used mostly near room
  temperature (McStas powder examples).

## Validation

On the validation page (`results/datalib/`, written for the proposed
`output/Cs_sg229.ncmat`):

- total cross sections of Hickman 1965 (EXFOR 12004002, 0.016 to 4.4 eV)
  and Brazos 1966 (12087002, 0.028 to 0.3 eV). Absorption is 88% of the
  total at 25.3 meV, so the VDOS changes the total by less than 0.1%
  above 1 meV. Hickman is 2.6% above the file up to 0.73 eV (scatter
  4.5%, 55 points), Brazos 2% below from 28 to 90 meV, then 0.2% and 7%
  above at 0.16 and 0.3 eV. From 0.9 eV Hickman is 12 to 30% above, and
  2.4 times the file at 4.4 eV: the tail of the resonance of Cs-133 at
  5.9 eV, outside the 1/v absorption of NCrystal (energy dependent
  absorption is being added to NCrystal).
- heat capacity (Cp) and entropy adopted by Alcock et al. 1994 (Table
  6.5, 5 to 298.15K, an evaluation, shown as calculated, S at 250K left
  out), with gamma=3.60(10) mJ/(K^2 mol) subtracted. No open access
  calorimetry of Cs metal was found (Lien and Phillips 1964, McCollum and
  Silsbee 1962, Filby and Martin 1965 and Martin 1970 are behind the
  evaluation).
- msd: B of Peng et al. 1996 (Table 36), described in its origin as
  harmonic displacements of the phonons at 100K (spectrum of Sears and
  Shelley).
- phonon dispersion: the frequencies of Mizuki and Stassis 1986 (Table
  I) against the branches of their force constants (behind the proposal)
  and of those of Nuecker and Buchenau at 100K and, on request, 290K.
- the VDOS (no measured spectrum: both papers show spectra calculated
  from their force constants in figures only).
- as data files: the scaled DFPT curve of `results/Cs_sg229.ncmat`
  (`Cs_sg229_dfpt_scaled.ncmat`), the force constants of Nuecker and
  Buchenau at 100K and the unscaled DFPT curve, and on request those at
  290K, the DFPT at the 5K cell, SevenNet-omat and MACE-MPA-0, with their
  reasons.

Missing: a measured Debye-Waller factor, total cross sections of a
described sample, and any diffraction data at room temperature to test
the cell.

![EXFOR](results/plots/xs_exfor.svg)

Heat capacity against NIST-JANAF (Cs-002, 100 to 300K): -4.2%, -10.5%,
-14.7% and -22.6% at 100, 200, 250 and 298.15K for the proposed file
(all candidates within 0.5% of it). Mostly Cp-Cv (thermal expansion and
anharmonicity near the melting point), which the entropy tests instead:

![Heat capacity](results/plots/heatcapacity.svg)

The proposed file and the scaled DFPT curve of `results/Cs_sg229.ncmat`
at 293.15 and 20K, with and without Bragg scattering:

![Cross sections](results/plots/xs.svg)

## Open issues

- VDOS: the force constants of Mizuki and Stassis 1986 at 280K
  (proposed), the scaled DFPT of `results/Cs_sg229.ncmat`, or a low
  temperature curve (`open.json`). Every candidate fits only one end:
  the proposal is too soft below 200K (energies 10 to 19% below those the
  entropy implies, Cv 19% too high at 10K), the low temperature curves
  are 7 to 9% too stiff at 298K.
- Table II of Nuecker and Buchenau 1985: the row 2XY is 2YY, and 3XY at
  50K is printed +32.5 dyn/cm, which makes the model unstable, while
  Table III follows from it (see Dynamics). For UPSTREAM_ERRORS.md.
- The cell is that at 78K: Anderson and Swenson 1985 would give the
  room temperature volume (`papers_wanted`, `open.json`).
- The DFPT uses a 4x4x4 q-grid: its interpolation puts the soft
  transverse branch along [110] 28% below a direct calculation at
  q=(1/8,1/8,0). With the proposal from measured phonons it only
  concerns the DFPT alternatives (`open.json`).
- Upstream errors in Alcock et al. 1994, for UPSTREAM_ERRORS.md: the bcc
  Cs cell of Table 1.1, and S(250K) in Table 6.5 (79.552 J/(K mol), where
  S(240K) plus the integral of Cp/T gives 79.73).
- The Materials Project entry mp-1 has unstable phonons (pheasy, 27 atom
  supercell, 21% of the DOS imaginary).
