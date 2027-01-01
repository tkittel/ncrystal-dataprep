# K_sg229

A quick fix (see `docs/process.md`): the cell, and the header.

## Summary

Changes of `results/K_sg229.ncmat` against K_sg229.ncmat of NCrystal 4.4.6:

- **Cell** a=5.328 Aa (COD 9011970, Liu 1986, the molar volume of K at
  297K, 45.557 cm3/mol, of Anderson and Swenson 1983) instead of 5.247 Aa,
  the X-ray cell at 78K (Barrett 1956, via Wyckoff 1963, COD 9008540).
  Volume +4.7%, density from 0.8989 to 0.8585 g/cm3, so all cross
  sections per volume 4.5% lower. Bragg edges 1.5% longer in wavelength
  ((110) from 7.420 to 7.535 Aa). Cross sections per atom change only at
  the edges.
- **Header**: title with "bcc", melting point 337K (Alcock et al. 1994,
  was 330K), the structure reference with its DOI and the source of the
  cell, the dead tool name dropped, COD 9011970 moved from the compatible
  list to the structure reference and COD 9011007 (Barrett 1956) added,
  the Materials Project address with `www.`, the VDOS reference with a
  DOI address (ISBNs dropped), notes on thermal expansion, on the phonon
  softening at room temperature with the Debye-Waller factor measured by
  Bednarz and Field 1982 and the Bragg cross sections of the curve scaled
  by 0.88, and that the site is isotropic (no uij), with four references.
- Data lines: VDOS curve unchanged (same numbers, reformatted by
  `NCMATComposer`). No uij (cubic site).

Not changed: the VDOS curve (phonons at 9K). The evaluated entropies of
Alcock et al. 1994 show that at room temperature the phonons are about 10%
softer, and the msd at 293.15K (0.130 Aa^2) is 22 to 31% below the 0.167
to 0.189 Aa^2 measured by Bednarz and Field 1982 (0.167(4) Aa^2 from the
harmonic term of their fit, B=13.2(3) Aa^2, 0.177 and 0.189 Aa^2 with the
quartic term of their best model). A curve with energies scaled by 0.88
gives 0.168 Aa^2 and is shown as the alternative on the validation page
(by default), with the trade-off in numbers: it is better above about
200K, the kept curve below (see Dynamics). No candidate meets every check
of the process: the curves from phonons at 9K are 16 to 31% low in msd at
293K, and the scaled curves give a harmonic Cv above the measured one
below 50K (up to +33%). The quick fix keeps the curve, and the choice of a
room temperature curve is a decision for the maintainer (`open.json`).

The curve of the file is the spectrum that Landolt-Boernstein (Table 5 K)
calculated from the force constants of Dolling and Meyer 1977 (Table 3
K), with its frequencies taken 0.0125 THz (half a step of the table, 0.05
meV) too high, and starting at 0.65 meV. These force constants fit the 121
phonons measured at 9K by Cowley et al. 1966 (Table I) with an rms
deviation of 0.023 THz, model A of Cowley et al. (Table II) with 0.029
THz. Below 10K model A (`output/K_sg229_cowley.ncmat`, shown on request)
is closest to the measured heat capacity (within 2.3% from 2 to 20K,
Debye temperature at 0K 90.4K). The spectrum of Dolling and Meyer
(`output/K_sg229_dolling.ncmat`, 94.2K, bulk modulus 10% above the
measured one) is 6 to 13% low from 2 to 5K, and the curve of the file
(106.5K) 10 to 30%. All three are as stiff at room temperature (msd at
293.15K 0.130 to 0.140 Aa^2).

## Review of the existing file

The file cites COD 9008540 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD), which is the 78K cell of Barrett 1956 (the same as COD 9011007,
from the paper). The file claims compatibility with COD 9011970, which is
1.5% larger. As NCrystal has no thermal expansion and files are used at
room temperature by default, the cell should be that at room temperature:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9011005 (Barrett 1956, Acta Cryst. 9, 671) | 5K | 5.225 |
| COD 9011007 (Barrett 1956), 9008540 (Wyckoff 1963, NCrystal 4.4.6) | 78K | 5.247 |
| COD 9011970 (Liu 1986, J. Phys. Chem. Solids 47, 1067), zero pressure | 296K | 5.328 |
| Schouten and Swenson 1974 (dilatometry), molar volume of Table I | 78K, 293.15K, 300K | 5.2503, 5.3269, 5.3298 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.3298 |
| mp-58 (Materials Project, DFT) | | 5.395 |

Liu 1986 (one of a series of COD entries up to 40 GPa, measured at
23(2)C) is used: a COD entry with a DOI. Its zero pressure cell is not
an X-ray measurement: Liu normalised the compression data with V0=45.55
cm3/mol "according to Anderson and Swenson" (p. 1069), and 5.328 Aa is
the cell of that volume. Anderson and Swenson (Phys. Rev. B 28 (1983)
5395, footnote of their table of the K isotherms) give V0(297K, P=0) =
45.557 cm3/mol, from Schouten and Swenson 1974, a density of 0.8583
g/cm3 and a=5.3286 Aa (a=(2V/NA)^(1/3)). Schouten and Swenson measured
the thermal expansion of K from 2 to 320K (Table I, molar volumes scaled
to pycnometric densities at 300K): a=5.3269 Aa at 293.15K, 0.02% below
the file (immaterial, the cell is kept). The 298K value of Pearson's
Handbook adopted by Alcock et al. (5.3298) is their 300K value. From 78
to 298.15K the cell grows by 1.50% (Barrett's 78K X-ray cell is 0.06%
below the dilatometric 5.2503 Aa). The density of the file, 0.8585
g/cm3, is 0.02% above the 297K density of Anderson and Swenson, 0.8583
g/cm3 (p. 5406, from their molar volume of 45.557 cm3/mol). NCrystal
4.4.6 has 0.8989.

Other header points: K melts at 336.6K (adopted by Alcock et al. from six
studies, NIST-JANAF 336.35K), the file said 330K. "Structure converted
with ncrystal_onlinedb2ncmat" names a tool which no longer exists. The
Materials Project address is written with `www.` (as fetched). COD
9011007 (Barrett 1956, the paper behind COD 9008540) is listed as
compatible, with the cell at 78K stated in the header.

## Sources

- COD 9011970, 9008540, 9011007, 9011005 (CC0), mp-58 (CC BY 4.0).
- M. S. Anderson and C. A. Swenson, "Experimental compressions for
  sodium, potassium, and rubidium metals to 20 kbar from 4.2 to 300 K",
  Phys. Rev. B 28 (1983) 5395, https://doi.org/10.1103/PhysRevB.28.5395:
  V0(297K) of K (and V0(295K) of Rb), checked against the page, and the
  isothermal bulk modulus of K at 297K and zero pressure, 29.63(4) kbar
  (Table III): with it Cp - Cv at 298.15K would be 2.28 J/(K mol), 4%
  below that of Schouten and Swenson (below), whose B_S of 33.4 kbar at
  300K corresponds to an isothermal 30.8 kbar.
- L.-G. Liu, "Compression and polymorphism of potassium to 400 kbar", J.
  Phys. Chem. Solids 47 (1986) 1067,
  https://doi.org/10.1016/0022-3697(86)90073-9 (COD 9011970).
- D. R. Schouten and C. A. Swenson, "Linear-thermal-expansion
  measurements on potassium metal from 2 to 320 K", Phys. Rev. B 10 (1974)
  2175, https://doi.org/10.1103/PhysRevB.10.2175: Table I (p. 2179, in
  `input/`), smoothed values from 0 to 320K of the linear expansion
  coefficient and molar volume measured there, the adiabatic bulk modulus
  B_S and the lattice heat capacity C_P^lat = C_P - 2.08e-3 T J/(K mol)
  from other work (C_P of Filby and Martin 1965 and Krier et al. 1957),
  and the lattice Grueneisen parameter. Used for Cp - Cv at every
  temperature, as in their eq. 6, Cv = Cp/(1 + beta^2 B_S V T/Cp) with beta
  = 3 alpha and Cp = C_P^lat + 2.08e-3 T (Cp/Cv at 320K 1.0984, printed
  1.0993, p. 2184), for the heat capacity from 2K, and for the molar
  volumes (see Review). The molar volume at 9K, 43.213 cm3/mol, gives
  a=5.2356 Aa, for the elastic constants of the force constant models
  (Table III gives 5.2355(9) Aa at 0K). C_P^lat at 4K, printed 2.06e-1
  J/(K mol), is probably a misprint for about 2.10e-1: the Grueneisen
  parameter of its row, 3 (alpha - A(1) T) B_S V / C_P^lat with A(1) =
  3.370e-9 K^-2 (p. 2180), comes out 1.048 against the printed 1.029, while
  the rows from 5K up agree within 0.002 (2K -0.018, 3K -0.007), and 2.10e-1
  would fit. The harmonic heat capacity of model A is also smooth there
  only with 2.10e-1 (below). Kept as printed. Electronic part: 2.08
  mJ/(K^2 mol) (Filby and Martin), against 1.83(15) adopted by Alcock et
  al.
- R. A. Cowley, A. D. B. Woods and G. Dolling, "Crystal dynamics of
  potassium. I. Pseudopotential analysis of phonon dispersion curves at
  0 K", Phys. Rev. 150 (1966) 487, https://doi.org/10.1103/PhysRev.150.487:
  phonons measured at 9K by neutron scattering (Table I, 121 frequencies
  with errors) and the force constants of model A (Table II, fitted to
  them and to the measured elastic constants), both in `input/`. Its VDOS
  is only in a figure. The caption of Table I gives the reduced wave
  vector "in units of (a/2pi)": it is 2pi/a (as in Fig. 1). In Table II
  beta_4 is printed -4, while the radial and tangential constants give
  -3.4 (rounding). The lattice parameter used is not stated.
- H. R. Schober and P. H. Dederichs, "Phonon dispersion, frequency
  spectra, and related properties of metallic elements", Landolt-Boernstein
  III/13a (Springer, 1981) 1, https://doi.org/10.1007/b19988 (the VDOS
  reference of the file): for K (pp. 68-75) the phonons of Cowley et al.
  1966 (Table 2 K), the axially symmetric force constants at 9K of G.
  Dolling and J. Meyer (J. Phys. F 7 (1977) 775, not read) and of Cowley
  et al. (Table 3 K, p. 70, in N/m, in `input/`), and the spectrum at 9K
  "calculated from the Born-von Karman force constants of Table 3 K
  [77Do1]", those of Dolling and Meyer (Table 5 K, p. 75, in `input/`, and
  Fig. 4 K), the source of the curve of the file (see Dynamics).
- W. J. L. Buyers and R. A. Cowley, "Crystal dynamics of potassium. II.
  The anharmonic effects", Phys. Rev. 180 (1969) 755,
  https://doi.org/10.1103/PhysRev.180.755: phonons measured at 9, 92,
  215 and 299K, as shifts from 9K (Table II, the 299K values typed into
  `scripts/produce.py`). No VDOS or force constants above 9K. They write
  that "typical phonon frequencies are reduced by 16% at room
  temperature" and that the shifts "have at best been measured to an
  accuracy of 20%" (p. 758).
- B. Bednarz and D. W. Field, "An X-ray diffraction study of potassium",
  Acta Cryst. A38 (1982) 3, https://doi.org/10.1107/S0567739482000023:
  single crystal X-ray diffraction (Mo Ka) of two crystals of 99.97% K,
  207 to 308K and 297 to 337K, the second with a measured absolute scale,
  corrected for thermal diffuse scattering, fitted with a one-particle
  potential with anharmonic terms (four models, Tables 2 and 3, p. 7, in
  `input/`). The mean harmonic force constant at 293K of the two crystals,
  alpha=15.1(3) eV/nm^2, gives B=13.2(3) Aa^2 (p. 9), msd=kT/alpha=0.167(4)
  Aa^2. The u_rms of the abstract, 0.0741(12) nm, does not fit this B (it
  would give 14.5 Aa^2): it is the mean of the anharmonic model 2 values
  (0.0729 and 0.0753 nm, msd 0.177 and 0.189 Aa^2), while B and the X-ray
  Debye temperature of 81(1)K follow the harmonic alpha. The fits without
  a quartic term (models 1 and 3) give 0.166 to 0.169 Aa^2 (model 4, with
  gamma refined, 0.166 and 0.175 Aa^2). That NCrystal is harmonic does not make B the value to
  compare with: the Bragg intensities measured fix the displacements of
  the atoms, which in model 2 include the quartic term (its term in gamma
  in eq. 2 adds 0.014 and 0.020 Aa^2 to kT/alpha at 293K). So the measured
  msd at 293K lies between 0.167 and 0.189 Aa^2, and the harmonic value
  0.167(4) Aa^2 is its lower end. The results rest on an assumed Grueneisen
  parameter of 1.34 for the temperature dependence of alpha (refined
  values of 1.8 to 1.9 are judged unrealistic, but give alpha at 293K
  within 2% of the other models).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation of
  temperature factors of cubic elements", Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: recommended B of K at 293K,
  12(2) Aa^2, the mean of Bednarz and Field 1982 and of Krishna Kumar and
  Viswamitra (Phys. Lett. A 37 (1971) 143, not read: quoted by Bednarz
  and Field as alpha=20.9(4) eV/nm^2 at 293K, B about 9.5 Aa^2). Bednarz
  and Field (p. 9) judge that only two of the six reflections of Krishna
  Kumar and Viswamitra "could be considered to be reasonably free from
  extinction", and that their high alpha "probably reflects inadequate
  extinction estimates". So the mean is not used, and is shown in the msd
  plot only for reference.
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B fitted to the VDOS
  of Cowley et al. 1966 (Table 1, K coefficients in `scripts/plots.py`).
  Not a measurement.
- C. S. Barrett, Acta Cryst. 9 (1956) 671,
  https://doi.org/10.1107/S0365110X56001790: cells at 5, 66 and 78K only
  (COD 9011005, 9011007).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): lattice parameters
  (Table 1.1), adopted Cp and entropy of K from 5 to 298.15K (Table 4.5,
  values typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity gamma=1.83 mJ/(K^2 mol) and melting point
  (Tables 4.1 and 4.3).
- NIST-JANAF table K-002 (K, crystal), Cp.
- EXFOR 11443003: E. G. Joki, L. G. Miller and J. E. Evans, total cross
  sections of Na, K and Rb from 0.03 to 10 eV (report IDO-16276 and Phys.
  Rev. 99, 610 (1955), an abstract). EXFOR has no sample description or
  temperature.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'19-K-(0|39|40|41)\('` with `--emax 1` (6 subentries: Joki 1955,
  Dunning et al. 1935 with one Maxwellian average of 8.2 b, not usable,
  and resonance parameters), `'19-K-' --process '' --emax 1` (36:
  scattering lengths, absorption, single points, resonances),
  `'POTASSIUM' --process ''` (11, nothing more). Joki et al. is the only
  set of K total cross sections in the thermal range.
- Phonons: phonondb has no entry for K (the NIMS Materials Data
  Repository and the archived listing of the Kyoto phonondb were searched,
  elemental metals such as Al are absent too). The Materials Project has
  force constants for mp-58 (pheasy, 3x3x3 primitive supercell, a
  5.216 Aa, no imaginary modes): msd 0.174 Aa^2 at 293.15K, but with 2 to
  4 times the file's weight below 2 meV, likely from the small supercell,
  so not evidence for a softer curve. Own DFT was not done (see Open
  issues).

## Structure

bcc (Im-3m), K at (0,0,0), a=5.328 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is from Landolt-Boernstein III/13a (1981): the spectrum of
K at 9K (Table 5 K, p. 75, in `input/`, 96 values in steps of 0.025 THz)
calculated there from the axially symmetric force constants of Dolling and
Meyer 1977 (Table 3 K, p. 70, in `input/`). The curve of the file is on
another grid (131 points from 0.646 to 9.98 meV). Against Table 5 K
interpolated linearly at its energies and scaled by least squares
(`table5k_check` in `scripts/plots.py`):

| Table 5 K at | rms deviation | largest deviation |
| --- | --- | --- |
| the frequencies of the file | 3.0% | +18% (2.240 THz) |
| the frequencies of the file less 0.0125 THz | 0.9% | -6.6% (2.397 THz) |

(relative to the largest value of the table, 1.557/THz). So the curve is
Table 5 K with its frequencies taken 0.0125 THz (half a step, 0.052 meV)
too high, as if the tabulated frequencies were the lower edges of the
bins. The force constants of Dolling and Meyer on a 192^3 mesh with
`ncdataprep.bvk` (`output/K_sg229_dolling.ncmat`), in bins of 0.025 THz
centred on the frequencies of the table, reproduce it within 0.0023/THz
rms below 2.1 THz (largest 0.015/THz), and within 7% at the sharp peak at
2.225 THz (1.446 against 1.557/THz): the table gives the spectrum at its
frequencies, not at the edges. The shift makes the mean frequency of the
file 0.3% higher (1.5625 against 1.5573 THz) and its msd at 293.15K 1.8%
lower (0.1298 against 0.1322 Aa^2 for the table interpolated linearly from
0). The file starts at 0.646 meV (0.156 THz), where the table goes down to
0.025 THz, and its first points lie 34% and 31% below the table at the
same frequencies (20% with the shift). NCrystal extends the curve as E^2
below its first point: Debye temperature at 0K 107.2K by the E^2 law,
where Table 5 K at that frequency gives 93.2K (99.4K with the shift) and
the force constants 94.8K (their elastic limit, below). Neither error
matters much at room temperature (the curve is too stiff there anyway, see
below). The data file is not changed (quick fix): noted in Open issues.

Sum rules: Table 5 K integrates to 1.0018 (sum of g times 0.025 THz). The
column 66Co1 of Table 3 K is model A of Cowley et al. (their Table II,
dyn/cm) in N/m, within 0.0006 N/m (rounding). The values of 311 xx,
0.0213 N/m (77Do1) and 0.002 N/m (66Co1), are both as printed: each fits
the axial symmetry of its column (xx = t + 9(r-t)/11 with t and r-t from
yy, yz and xz).

Candidates compared:

- the Landolt-Boernstein curve of NCrystal 4.4.6 (kept).
- that curve with its energies scaled by 0.88 (the mean shift measured at
  299K by Buyers and Cowley 1969, rounded), `output/K_sg229_scaled.ncmat`,
  shown as an extra data file on the validation page.
- that curve scaled by 0.898, to match the entropy at 298.15K (an
  empirical fix).
- model A of Cowley et al. 1966 (force constants fitted to the phonons
  measured at 9K and to the ultrasonic elastic constants, their Table II,
  192^3 mesh), `output/K_sg229_cowley.ncmat`, an extra data file shown on
  request.
- the force constants of Dolling and Meyer 1977 behind the curve of the
  file (Landolt-Boernstein Table 3 K, 192^3 mesh),
  `output/K_sg229_dolling.ncmat`.

Mean phonon energies 6.462 (file), 6.433 (model A) and 6.426 meV (Dolling
and Meyer), cut-off 9.9 to 10.0 meV.

![VDOS](results/plots/vdos.svg)

### Phonons at 9K

Both force constant models against the 121 phonons of Table I of Cowley et
al. (calculated minus measured, branches by polarisation, see
`produce.branch_energies`):

![Dispersion](results/plots/dispersion.svg)

| Branch | n | model A rms [THz] | mean | chi^2/n | Dolling and Meyer rms [THz] | mean | chi^2/n |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [00z] Delta1 | 18 | 0.051 (4.7%) | -0.023 | 2.43 | 0.035 (2.9%) | -0.019 | 1.10 |
| [00z] Delta5 | 17 | 0.016 (1.1%) | -0.010 | 0.29 | 0.014 (1.0%) | -0.008 | 0.24 |
| [zzz] Lambda3, F3 | 15 | 0.022 (1.4%) | +0.006 | 0.40 | 0.016 (1.1%) | +0.002 | 0.20 |
| [zzz] Lambda1 | 9 | 0.033 (4.1%) | -0.030 | 1.39 | 0.028 (3.1%) | -0.023 | 0.74 |
| [zzz] F1 | 14 | 0.015 (1.0%) | +0.001 | 0.21 | 0.014 (1.0%) | +0.002 | 0.20 |
| [1/2 1/2 z] D1 | 4 | 0.030 (1.7%) | +0.020 | 0.55 | 0.028 (1.7%) | +0.020 | 0.50 |
| [1/2 1/2 z] D3 | 4 | 0.024 (1.1%) | +0.017 | 0.22 | 0.016 (0.7%) | -0.005 | 0.10 |
| [1/2 1/2 z] D4 | 4 | 0.030 (3.5%) | -0.028 | 0.97 | 0.015 (1.8%) | -0.014 | 0.25 |
| [zz0] Sigma1 | 9 | 0.033 (1.8%) | +0.011 | 0.72 | 0.023 (1.1%) | +0.013 | 0.24 |
| [zz0] Sigma3 | 8 | 0.021 (2.2%) | -0.009 | 0.47 | 0.020 (2.1%) | -0.006 | 0.44 |
| [zz1] G1 | 10 | 0.026 (1.4%) | -0.007 | 0.31 | 0.028 (2.2%) | -0.011 | 0.49 |
| [zz1] G3 | 9 | 0.016 (0.8%) | +0.006 | 0.21 | 0.017 (0.9%) | +0.009 | 0.26 |
| all | 121 | 0.029 (2.5%) | | 0.76 | 0.023 (1.9%) | | 0.43 |

Largest deviations: model A -0.106 THz (Delta1 at z=0.25), Dolling and
Meyer -0.068 THz (the same phonon). Zone boundary frequencies: model A H
2.208, N 0.531, 1.506 and 2.418, P 1.801 THz, Dolling and Meyer H 2.213, N
0.553, 1.510 and 2.389, P 1.797 THz, measured H 2.21, N 0.53, 1.50 and
2.40, P 1.785 THz (Table I, P from Lambda3 at z=0.5). Both fit within the printed errors,
Dolling and Meyer better (chi^2 per point 0.43 against 0.76), mostly by the
longitudinal branches near Gamma, which model A puts up to 0.11 THz low:
model A was fitted to the ultrasonic elastic constants too, which differ
from the initial slopes of the neutron data (8% for c11, p. 490).

Elastic constants at the cell of 9K (a=5.2356 Aa, from the molar volume of
Schouten and Swenson 1974, Table I), from the slopes of the branches:

| Model | c11 [GPa] | c44 | c'=(c11-c12)/2 | c12 | bulk modulus [kbar] |
| --- | --- | --- | --- | --- | --- |
| model A | 4.149 | 2.863 | 0.383 | 3.382 | 36.4 |
| Dolling and Meyer | 4.691 | 2.869 | 0.450 | 3.792 | 40.9 |

Schouten and Swenson adopt B_S = 37.3(5) kbar from 0 to 20K (Table I, "a
mean of other determinations", p. 2184, from ultrasonic and piston
displacement data). Model A is 2.4% below, Dolling and Meyer 10% above:
their constants are stiffer for long waves (c11 +13%, c' +17%), so they
give fewer phonons of low energy. The ultrasonic constants of Marquardt and
Trivisonno 1965 were not read.

Debye temperature at 0K, from the E^2 law at the first point of the curve
of the data file, from Cv/T^3 at 1K (E^2 below the first point), and for
the force constants from their sound velocities (the elastic limit, which
does not depend on the cell):

| Curve | first point [meV] | E^2 at first point | Cv/T^3 at 1K | sound velocities |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (Landolt-Boernstein) | 0.646 | 107.2K | 106.5K | |
| x0.88 | 0.569 | 94.3K | 93.2K | |
| model A, 192^3 mesh | 0.075 | 91.0K | 90.4K | 91.0K |
| Dolling and Meyer, 192^3 mesh | 0.074 | 94.9K | 94.2K | 94.8K |

For both force constant models the E^2 law at the first point (the value
of E^2 at the centre of its bin, on a mesh refined near q=0) is within
0.1% of the elastic limit, and Cv/T^3 at 1K within 0.7%. The curve of NCrystal 4.4.6 gives a Debye
temperature at 0K 12% above the elastic limit of the force constants it
was calculated from (see above).

Heat capacity at low temperatures as Debye temperatures, against the
lattice heat capacity of Schouten and Swenson 1974 (Table I, C_P less
2.08e-3 T J/(K mol), from the calorimetry of Filby and Martin 1965 below
20K) and Cp - gamma T of Alcock et al. 1994 (Table 4.5, from the same
calorimetry, gamma 1.83 mJ/(K^2 mol)). Cp - Cv is below 0.2% of Cp up to
20K:

| T [K] | 2 | 3 | 4 | 5 | 10 | 15 |
| --- | --- | --- | --- | --- | --- | --- |
| Schouten and Swenson 1974 | 88.5K | 86.1K | 84.5K | 82.7K | 87.0K | 93.2K |
| Alcock et al. 1994 | | | | 82.2K | 87.2K | 92.9K |
| NCrystal 4.4.6 | 99.5K | 92.7K | 88.1K | 85.6K | 88.2K | 93.6K |
| model A | 89.2K | 86.5K | 83.9K | 82.6K | 87.0K | 92.8K |
| Dolling and Meyer | 92.8K | 89.7K | 86.5K | 84.6K | 87.6K | 93.1K |
| x0.88 | 85.8K | 79.7K | 76.1K | 74.7K | 79.1K | 83.7K |

The two tables agree within 0.6% from 10 to 290K, but the 5K row of Alcock
et al. is 1.9% above that of Schouten and Swenson (smoothing). Schouten
and Swenson subtract a larger electronic part (2.08 against 1.83
mJ/(K^2 mol), 2% of the lattice heat capacity at 2K, 0.6% at 5K).

Mean of Cv/(Cp - gamma T - (Cp - Cv)) - 1 by range (rows from the lower
limit to below the upper one, the last row included in the last range),
with Cp - Cv from Table I of Schouten and Swenson at each row (see
Validation), against Alcock et al. and then against Schouten and Swenson:

| Curve | 5K | 10-20K | 20-50K | 50-100K | 100-200K | 200-298.15K | 298.15K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | -11.5% | -2.1% | -0.7% | -0.9% | -1.9% | -4.4% | -6.7% |
| model A | -1.4% | +0.4% | -0.3% | -0.8% | -1.9% | -4.4% | -6.7% |
| Dolling and Meyer | -8.1% | -0.7% | -0.2% | -0.7% | -1.9% | -4.4% | -6.7% |
| x0.88 | +33.0% | +25.8% | +9.6% | +1.7% | -1.3% | -4.2% | -6.6% |
| x0.898 | +24.8% | +21.1% | +8.0% | +1.3% | -1.4% | -4.3% | -6.6% |

| Curve | 2K | 3K | 4K | 5-10K | 10-20K | 20-50K | 50-100K | 100-200K | 200-320K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | -29.6% | -19.8% | -11.7% | -6.5% | -2.2% | -0.8% | -0.8% | -1.7% | -5.4% |
| model A | -2.1% | -1.1% | +2.2% | +0.2% | +0.4% | -0.4% | -0.8% | -1.7% | -5.4% |
| Dolling and Meyer | -13.1% | -11.4% | -6.6% | -4.0% | -0.8% | -0.3% | -0.7% | -1.7% | -5.4% |
| x0.88 | +10.0% | +26.3% | +36.8% | +32.8% | +25.9% | +10.4% | +2.0% | -1.1% | -5.3% |
| x0.898 | +2.4% | +17.5% | +27.7% | +25.7% | +21.1% | +8.7% | +1.6% | -1.2% | -5.3% |

Without Cp - Cv the curve of the file would be 1.1%, 2.2%, 5.0% and 10.5%
low from 20 to 298.15K (the single value of Cp - Cv at 298.15K used
before gave -7.0% there). Model A fits the lattice heat capacity of
Schouten and Swenson from 2 to 20K within 2.3% (0.9% from 5K up), Dolling
and Meyer are 6 to 13% low from 2 to 5K, the curve of the file 10 to 30%. The 4K row of Schouten and
Swenson stands out for model A (+2.2%, the neighbours -1.1% and +0.4%):
with 2.10e-1 instead of the printed 2.06e-1 J/(K mol), which its
expansion and Grueneisen parameter would fit (see Sources), it is +0.3%.
From 50K up all curves from phonons at 9K agree, and all are below the
measured Cv from 100K up (1 to 7% low): the phonons soften (below).

At room temperature the phonons of K are softer (anharmonicity and
thermal expansion). Buyers and Cowley 1969 measured 29 phonons at 299K:
on average 12.4% below their energies at 9K (median 12.5%, from 1.9% for
the lowest N phonon to 23.5%, most 8 to 20%). This is an unweighted mean
of the phonons they chose to measure (10 of the 29 on the Delta5 branch),
with a standard error of 0.9%. They write that typical frequencies are
reduced by 16% (p. 758).

The curves against the thermodynamic tables of Alcock et al. 1994 and
Schouten and Swenson 1974: Cv against Cp minus the electronic part gamma T
and Cp - Cv (squares: Schouten and Swenson), and the entropy against the
measured one (bottom panel: the factor by which all phonon energies of a
curve must be scaled for its harmonic entropy to equal the measured one,
`compare.softening`, the mean shift the measurements imply at each
temperature):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 30 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T-(Cp-Cv))-1, NCrystal 4.4.6 | -2.8% | -0.6% | -0.7% | -1.2% | -2.8% | -6.7% |
| energies from entropy, NCrystal 4.4.6 | -2.4% | -1.2% | -1.4% | -2.7% | -6.1% | -10.2% |
| energies from entropy, x0.88 | +10.9% | +12.3% | +12.0% | +10.6% | +6.7% | +2.1% |
| energies from entropy, x0.898 | +8.7% | +10.0% | +9.8% | +8.3% | +4.6% | 0.0% |
| energies from entropy, model A | +0.1% | -0.1% | -0.5% | -1.9% | -5.3% | -9.5% |
| energies from entropy, Dolling and Meyer | -1.4% | -0.5% | -0.8% | -2.1% | -5.5% | -9.6% |

The curve of NCrystal 4.4.6 and both force constant models fit the
measurements from 10 to 100K within 3% in energy (as expected for 9K
phonons), model A within 2% (the curve of the file is 2.4% too stiff at
10K by the entropy, where it lacks low energy phonons). At room
temperature they are 10% too stiff. The x0.88 curve is 2% too soft at
298K by the entropy (the shift of Buyers and Cowley is an unweighted mean
of selected phonons), and 7-12% too soft from 10 to 200K.

msd against the Debye-Waller factor measured by Bednarz and Field 1982
(B=13.2(3) Aa^2 at 293K), the mean of Butt et al. 1988 (B=12(2) Aa^2,
which includes a value probably affected by extinction, see Sources), and
the model
of Sears and Shelley 1991 (fitted to the 9K VDOS of Cowley et al., not
independent of the curve of the file):

![msd](results/plots/msd.svg)

| msd at 293.15K [Aa^2] | |
| --- | --- |
| NCrystal 4.4.6 (kept) | 0.1298 |
| x0.88 | 0.1676 |
| x0.898 (entropy at 298.15K) | 0.1609 |
| model A of Cowley et al. | 0.1398 |
| model A, x0.898 / x0.88 | 0.1733 / 0.1805 |
| force constants of Dolling and Meyer | 0.1353 |
| Dolling and Meyer, x0.898 / x0.88 | 0.1678 / 0.1747 |
| model of Sears and Shelley (293K) | 0.1349 |
| measured, Bednarz and Field 1982 (B/8pi^2, harmonic term) | 0.167(4) |
| measured, Bednarz and Field 1982, fits without quartic term (models 1, 3) | 0.166 to 0.169 |
| measured, Bednarz and Field 1982, anharmonic model 2 (crystals 1, 2) | 0.177, 0.189 |
| mean of Butt et al. 1988 (not used) | 0.152(25) |

At 293K the measured msd lies between 0.167 (harmonic term) and 0.189
Aa^2 (model 2 of crystal 2, see Sources). The kept curve is 22 to 31%
below (10 standard deviations of the harmonic value), model A of Cowley
et al. 16 to 26%, the force constants of Dolling and Meyer 19 to 28%. The
scaled variants give 0.161 to 0.181 Aa^2 (`room_temperature_variants` in
`scripts/plots.py`): the x0.88 curve agrees with the harmonic value within
0.3% and is 5 and 11% below model 2, model A x0.88 (0.181 Aa^2) is
closest to the 0.183 Aa^2 mean of model 2, and the curve scaled to the
entropy at 298.15K is 4% below the harmonic value. So the measurement
puts the room temperature phonons about 12 to 17% below those at 9K (the
kept curve reaches 0.167 Aa^2 when scaled by 0.881, 0.189 Aa^2 by 0.829),
but does not decide between these variants. Against the kept curve scaled
to the measured msd, the kept curve gives Bragg cross sections at 1 and 2
Aa wavelength 34% (0.167 Aa^2), 43 to 44% (0.177 Aa^2) and 55 to 56%
(0.189 Aa^2) too high at 293.15K, the x0.88 curve 0%, 7% and 16% too
high. Against a softer curve: a single scaled curve is too soft at low
temperatures (the kept one fits from 10 to 100K), and the shape of the
299K spectrum is not known (the shifts vary from 2 to 24% between
phonons). Bednarz and Field tabulate their results at 293K only.
Re-evaluating the dynamics is outside a quick fix: the curve is kept (see
Open issues).

Trade-off by temperature (`tradeoff` in `scripts/plots.py`): the kept
curve scaled at each temperature to the entropy of Alcock et al. serves
as an estimate of the phonons there, and the Bragg cross sections of the
two curves at 1 and 2 Aa wavelength are compared with it. Between the two
curves the total cross section of a polycrystal changes by up to 0.7%
below the last Bragg edge (7.535 Aa) at 293.15K (0.6% at 4.34 Aa, 0.4% at
77K), where Bragg and inelastic scattering largely compensate, and by 0.6
to 0.8% beyond it, where absorption dominates and the scattering cross
section changes by 8 to 9% (`total_xs_change` in `scripts/plots.py`). So
the Bragg cross section of a single crystal or of a diffraction peak is
what matters most.

| T [K] | 20 | 80 | 150 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| energies from the entropy | x0.987 | x0.979 | x0.957 | x0.939 | x0.920 | x0.898 |
| msd, kept / x0.88 / from entropy [Aa^2] | 0.0131 / 0.0158 / 0.0133 | 0.0366 / 0.0469 / 0.0382 | 0.0670 / 0.0863 / 0.0730 | 0.0889 / 0.1146 / 0.1006 | 0.1109 / 0.1430 / 0.1309 | 0.1321 / 0.1704 / 0.1637 |
| Bragg at 1 Aa, kept | +1.3% | +4.4% | +9.8% | +14.7% | +20.7% | +28.4% |
| Bragg at 1 Aa, x0.88 | -12.0% | -19.2% | -16.5% | -13.5% | -9.7% | -4.7% |
| Bragg at 2 Aa, kept | +0.5% | +2.5% | +8.0% | +13.3% | +19.8% | +27.8% |
| Bragg at 2 Aa, x0.88 | -4.5% | -12.5% | -14.4% | -12.8% | -9.5% | -4.7% |

The kept curve is better below about 200K, the x0.88 curve above, and
NCrystal uses 293.15K by default. The estimate weighs the phonons by
the entropy (mean ln E), the msd by 1/E^2, so it is rough: at 293K the
measured msd (0.167 to 0.189 Aa^2) is 5 to 18% above that of the
estimate.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Joki et al. 1955 (EXFOR 11443003, 0.02 to 10
  eV), 9% above the file (mean 1.089, scatter 0.016 below 1 eV), with
  steps between parts of the data. In this range the cross section hardly
  depends on the VDOS (the x0.88 curve changes it by less than 0.1%), and
  the offset is the same where absorption is 45% and 7% of the total, so
  it is probably from the sample (not described in EXFOR, the report
  IDO-16276 was not found). Na and Rb of the same work are 7.5% above and
  13% below. Shown with this comment, as the only measurement. The Bragg
  edges are below the energies measured.
- heat capacity (Cp) and entropy adopted by Alcock et al. 1994 (Table
  4.5, 5 to 298.15K, an evaluation, shown as calculated, and named
  "evaluated" in the texts), with the
  electronic part gamma=1.83(15) mJ/(K^2 mol) subtracted, and the lattice
  heat capacity of Schouten and Swenson 1974 (Table I, 2 to 300K, also
  shown as calculated, the 4K row with a note). The plot can not subtract
  Cp - Cv: the comment gives it.
- the Debye-Waller factor of Bednarz and Field 1982 at 293K (the mean
  of Butt et al. 1988 is left out, see Sources).
- the VDOS against its source, Table 5 K of Landolt-Boernstein (shown as
  calculated, no measured spectrum found), with the shift of the curve
  of the file in the comment.
- the x0.88 curve as a data file shown by default, with the trade-off
  in numbers in its reason and the comments.
- the phonons measured at 9K by Cowley et al. 1966 (Table I, 121
  frequencies) with the branches of their force constants (model A),
  tied to `output/K_sg229_cowley.ncmat`, which is a data file shown on
  request (closer to the heat capacity below 10K, as stiff at room
  temperature), and the branches of the force constants of Dolling and
  Meyer 1977, tied to the curve of the file (their spectrum). The heat
  capacity comment gives the Debye temperatures at 0K of all three, the
  dispersion comment the bulk moduli. `output/K_sg229_dolling.ncmat` is
  not a data file on the page: it differs from the curve of the file only
  by the shift and the low energy part, which the heat capacity plot and
  its comment show.

Missing: Bragg edge or diffraction data that test the cell (none found),
total cross sections of a described sample, measured Debye-Waller
factors below room temperature (Bednarz and Field tabulate 293K only), the
phonons measured at 299K (Buyers and Cowley 1969, no force constants),
and heat capacities below 2K (none found).

![EXFOR](results/plots/xs_exfor.svg)

Heat capacity against NIST-JANAF (K-002, 100 to 300K): -3.8%, -8.8%,
-11.7% and -15.9% at 100, 200, 250 and 298.15K (x0.88: -2.7%, -8.6%,
-11.5% and -15.8%). Cp - Cv of K is large, from Table I of Schouten and
Swenson 1974 (eq. 6 there, see Sources): 0.17, 0.50, 1.24 and 2.37 J/(K
mol) at 50, 100, 200 and 298.15K (8.0% of Cp at 298.15K), so Cv alone can
not test the curves near room temperature (the entropy does). With Cp -
Cv subtracted at every temperature the curves from phonons at 9K are 1 to
7% below the measured Cv from 100 to 298.15K (Dynamics):

![Heat capacity](results/plots/heatcapacity.svg)

The files of NCrystal 4.4.6 and of `results/` at 293.15 and 77K: the
Bragg edges move by 1.5%, the cross sections per atom are otherwise the
same (same VDOS):

![Cross sections](results/plots/xs.svg)

## Open issues

- The VDOS curve is too stiff for room temperature (phonon energies 10%
  too high by the entropy, 12% by the phonons measured at 299K, msd at
  293K 22 to 31% below that measured by Bednarz and Field 1982). Options:
  keep it (done, with a note in the header), the curve scaled by 0.88
  (`output/K_sg229_scaled.ncmat`), the curve scaled to the entropy at
  298.15K (0.898), model A of Cowley et al. scaled by 0.88 (msd 0.181
  Aa^2), or own DFT at the room temperature cell (which would miss the
  intrinsic anharmonicity). No candidate meets every check: the scaled
  curves give a harmonic Cv above the measured one below 50K (x0.88: 29%,
  10% and 4% at 10, 30 and 50K), the curves from phonons at 9K miss the
  msd at 293K. The quick fix keeps the curve, and the room temperature
  VDOS of K, Rb and Na can be settled together in a full pass. The
  trade-off by temperature, and the choice between the x0.88 curve and
  keeping the curve, are in the question in `open.json`.
- The curve of the file is Table 5 K of Landolt-Boernstein with its
  frequencies 0.0125 THz (half a step, 0.05 meV) too high, and starts at
  0.65 meV with its first points 20% or more below the table: mean
  frequency +0.3%, msd at 293.15K -1.8%, Debye temperature at 0K 107.2K by
  the E^2 law where the force constants behind it give 94.8K. Not
  corrected in this quick fix (it is well below the room temperature
  error). Any replacement of the curve removes it.
- Below 10K the curve of the file has too few low energy phonons (Cv 30%,
  20% and 12% below the lattice heat capacity of Schouten and Swenson 1974
  at 2, 3 and 4K). Model A of Cowley et al. (`output/K_sg229_cowley.ncmat`,
  90.4K) fits from 2 to 20K within 2.3% and their phonons at 9K within
  0.029 THz rms. The force constants of Dolling and Meyer 1977 behind the
  curve of the file fit the phonons better (0.023 THz rms) but are 6 to
  13% low from 2 to 5K (their elastic constants give a bulk modulus 10%
  above the measured one). Neither is proposed in this quick fix: both are
  as stiff as the curve of the file at room temperature, where the file is
  mostly used. Model A is the better base at 9K for a room temperature
  curve in the full pass (question in `open.json`).
- Possible misprint in Table I of Schouten and Swenson 1974: C_P^lat at 4K
  printed 2.06e-1 J/(K mol), about 2.10e-1 by the expansion and
  Grueneisen parameter of its row and by model A (see Sources). Used as
  printed (0.5K of Debye temperature at 4K).
