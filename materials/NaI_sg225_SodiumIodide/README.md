# NaI_sg225_SodiumIodide

## Summary

- **File unchanged** (`results/NaI_sg225_SodiumIodide.ncmat` is the file
  of NCrystal 4.4.6). The cell, a=6.4728 Aa (Wyckoff 1963, COD 9008681),
  is the NBS value at 26C, in Aa.
- **VDOS too soft at low energies**: the curves (phonondb of 2018 and
  OCLIMAX, by K. Ramic) are the phonondb force constants without the LO-TO
  splitting, with excess weight below 5 meV. Their Debye temperature as
  T -> 0 is 126 K, against 163(1) K measured (Claytor and Marshall 1960),
  and their harmonic Cv is 1.5 to 2.1 times the Cv of Berg and Morrison
  1957 from 3 to 10 K. Their msd at 295 K are 22% (Na, 2.3 sigma) and 41%
  (I, 4.9 sigma) above the X-ray values of Geeta Krishna et al. 1998, and
  the msd of I is on average 23% above the 129I Moessbauer values of
  Kemerink et al. 1986 from 30 to 225 K. With the curves proposed below, Bragg
  intensities at d = 0.8 to 1 Aa are 34 to 82% higher at 293 K. Total
  cross sections of the polycrystal change by at most 0.5% (absorption
  dominates), without Bragg scattering by up to 3.8% (near 1.5 Aa).
- The phonondb calculation itself (PBEsol, with Born charges) is too soft
  in its TA modes: C44 is 19% below the measured value and the TA mode at
  X 13% below the frequency of Woods et al. 1963, so its Cv is still 29 to 33%
  above the measured one at 3 to 10 K.
- No candidate agrees with all the measurements. **Proposed, not
  applied**, an empirical correction (the shell model below, the only
  lattice dynamical candidate, misses the heat capacity at 10 K by 8%):
  the phonondb curves with the LO-TO splitting and their energies below
  6 meV scaled up by 9.1%, tapering to no change at 10 meV, fitted to the
  Cv of Berg and Morrison from 3 to 30 K
  (`output/NaI_sg225_SodiumIodide.ncmat`, the same as
  `output/NaI_sg225_SodiumIodide_scaled.ncmat`): Cv within 1.1% from 3 to
  270 K (within the limits of error from 3 to 25 K except at 20 K, -0.7%
  against 0.5%, and above the measured Cp by up to 0.5% at 30 to 50 K,
  where the limits of error are 0.2%), msd at
  295 K +0.1 and +0.6 sigma from Geeta Krishna et al., msd of I on average
  7.2% below Kemerink et al. from 30 to 225 K (phonondb 6.9% above, both
  within the scatter of the points, but the harmonic scaled curves lack
  the softening by thermal expansion, about 4% in phonon energy at 298 K
  by the entropy). Plus header fixes (title, melting
  point, dead phonondb address, OCLIMAX reference, DOIs, tool name, I at
  1/2,1/2,1/2). Alternatives: the phonondb curves unscaled
  (`output/NaI_sg225_SodiumIodide_phonondb.ncmat`), and the shell model VI
  of Cowley et al. 1963, fitted to the measured dispersion and
  recalculated (`output/NaI_sg225_SodiumIodide_cowley.ncmat`): the
  frequencies of Woods et al. within 1.9% rms, msd of I on average 1.7%
  below Kemerink et al. (chi2 per point 2.9, scaled curves 11.8), msd at
  295 K -0.7 and +1.4 sigma from Geeta Krishna et al., but Cv +2.6 to
  +8.0% from Berg and Morrison from 3 to 20 K (limits of error 0.5 to 2%).
- No measured total cross sections of NaI exist in EXFOR. The I and Na
  element data agree with the total cross sections of Koester et al. at
  1.26 and 5.19 eV within 1 sigma.

## Review of the existing file

The file cites COD 9008681 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD), a=6.4728 Aa. This is the value of the NBS powder pattern at 26C
(Swanson, Fuyat and Ugrinic 1955, NBS Circular 539 vol. IV, p. 31, read
in the original: average of the last five lines 6.4728 Aa, density 3.671
g/cm3), so it is in Aa, not kX. The earlier values listed there (in Aa):

| Source | a [Aa] |
| --- | --- |
| COD 9008681 (Wyckoff 1963, file) | 6.4728 |
| NBS Circular 539 vol. IV (Swanson, Fuyat and Ugrinic 1955), 26C | 6.4728 |
| Posnjak and Wyckoff 1922, in NBS | 6.48 |
| Davey 1923, in NBS | 6.479 |
| Mehmel 1948, in NBS | 6.47 |
| mp-23268 (Materials Project, DFT) | 6.4373 |
| phonondb mp-23268 (PBEsol) | 6.4014 |

The density of the file is 3.6713 g/cm3. Other header points, none of
them an error in the data:

- "Under usual conditions this phase exists from 0 to 934K": NIST-JANAF
  (table I-015) gives the melting point as 933 K.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp/ph20180417) no longer
  resolves: replaced by the entry in the NIMS Materials Data Repository.
- "Structure converted with ncrystal_onlinedb2ncmat" names a tool which
  no longer exists.
- The OCLIMAX reference (J. Chem. Theory Comput. 16 (2020) 5212) lists
  A. I. Kolesnikov as an author: Crossref gives Y. Q. Cheng and A. J.
  Ramirez-Cuesta only. Neither reference has a DOI.
- I is at (0,0,1/2), the CIF at (1/2,1/2,1/2): the same 4b orbit.

The VDOS curves: comparison with the phonondb entry at NIMS shows they are
its force constants without the LO-TO splitting, shifted down by half the
grid step (0.1 meV) and with extra weight below 5 meV (+49% for Na and I
at 2 meV, +29% and +30% at 3 meV, against the phonondb curves of
`output/`). That extra weight, not the missing LO-TO splitting, makes them
too soft for the measurements below.

## Sources

- COD 9008681 (CC0), mp-23268 (CC BY 4.0). The other COD entries of NaI
  (1574821, 1574849) are P1 structures of a generative study, not used.
- H. E. Swanson, R. K. Fuyat and G. M. Ugrinic, NBS Circular 539, vol. IV,
  31 (1955), https://doi.org/10.6028/NBS.CIRC.539v4: cell, density and
  earlier values.
- phonondb mp-23268 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/b7d4b9cc-2889-44ae-9d62-bb87943802b4
- NIST-JANAF table I-015 (NaI, crystal), Cp and S per mol of NaI. Below
  270 K it is based on Berg and Morrison 1957 (table text).
- W. T. Berg and J. A. Morrison 1957: Cp and Cp - Cv of NaI from 2.5 to
  270 K (Table 2), in `input/berg1957_table2.csv`.
- R. N. Claytor and B. J. Marshall 1960 (abstract): Debye temperature as
  T -> 0 from Cp (2.4 to 8 K) and from the elastic constants, elastic
  constants at 4.2 K, in `input/claytor1960_text.csv`.
- P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh 1998: B of Na and
  I at 295 K (Table 1, the abstract prints the esd of B(Na) as 0.20
  instead of 0.25 Aa^2), in `input/krishna1998_text.csv`.
- G. J. Kemerink, N. Ravi and H. de Waard 1986: recoilless fraction of
  129I in NaI from 4.2 to 225 K (Tables 3 and 4), in
  `input/kemerink1986_table4.csv`.
- A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran 1963:
  phonon frequencies of NaI at 100 K (Table I) and the optical modes and
  dielectric constants (Table II), in `input/woods1963_table1.csv` and
  `input/woods1963_table2.csv`.
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods 1963: the
  parameters varied in each shell model (Table I), the shell models I to
  IV and VI fitted to the dispersion of NaI at 100 K (Table III), the
  measured and model VI elastic and dielectric constants and the cell
  volume (Table IV) and the heat capacity of the models at 100 K (Table
  VI), in `input/cowley1963_table*.csv`. Their dispersion curves and
  frequency distribution are in figures only.
- M. E. Manley et al. 2009 (also arXiv:0810.2823): LA mode at L from 300
  to 768 K (text), in `input/manley2009_text.csv`. Their phonon spectra
  are in figures only.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'NAI\b|NA-I\b|SODIUM.?IOD' --process ''` (10 subentries, all sample
  lines read: Gd and Am samples, and resonance parameters of I-127 from
  NaI pellets, Rovira et al. 2024, 23615003 and 23615006),
  `'53-I-CMP' --process ''` (none), `'11-NA-CMP' --process ''` (4, NaCl
  of Koester et al. 1979), `'53-I-127\(|53-I-0\('` (41) and
  `'11-NA-23\('` with `--emax 20` (15). No total cross sections of NaI.
  For the element data: Koester et al. 1986 (22001022, I compounds) and
  1979 (21660017, NaCl), Jones 1947 (14691019) and Wu 1947 (11751006),
  iodine crystals, and Hodgson et al. 1952 (21281003, Na metal).

## Structure

Rock salt (Fm-3m), Na at (0,0,0), I at (1/2,1/2,1/2), a=6.4728 Aa. Bragg
cross sections of the structures compared (COD 9008681 gives the file
exactly, mp-23268 differs by 1.45% on average, its cell being 0.55%
smaller):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The phonondb entry was analysed with phonopy (`scripts/phonons.py`, Born
charges included, 55^3 mesh, DOS on 113^3, no imaginary modes, cell 1.1%
smaller than measured at 26C). Its curves are flat in g/E^2 from 1 to 1.5 meV and
distorted by the smearing below, so the curves start at 1 meV (E^2
below, as in NCrystal). Against the file (msd from NCrystal, and directly
from phonopy):

| | msd at 293K, file | phonondb curve | phonopy | phonopy without LO-TO | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- | --- |
| Na | 0.04033 | 0.03607 | 0.03531 | 0.03566 Aa^2 | 15.09 | 15.25 meV |
| I | 0.03204 | 0.02769 | 0.02686 | 0.02716 Aa^2 | 6.98 | 7.14 meV |

![VDOS](results/plots/vdos.svg)

Measured phonon frequencies (Woods et al. 1963, inelastic neutron
scattering at about 100 K, Table I, read from smoothed curves) against
phonondb (THz, 1 THz = 4.136 meV):

| | measured | phonondb | | shell model VI | |
| --- | --- | --- | --- | --- | --- |
| Gamma TO, LO | 3.60(10), 5.17(10) | 3.580, 5.172 | -0.6%, 0.0% | 3.562, 5.114 | -1.1%, -1.1% |
| X TA, LA | 1.24(3), 1.87(4) | 1.078, 1.685 | -13.0%, -9.9% | 1.231, 1.943 | -0.7%, +3.9% |
| X TO, LO | 3.80(10), 3.91(10) | 3.692, 3.862 | -2.8%, -1.2% | 3.675, 3.890 | -3.3%, -0.5% |
| L TA, LA | 1.58(5), 2.31(5) | 1.554, 2.281 | -1.7%, -1.3% | 1.542, 2.306 | -2.4%, -0.2% |
| L TO, LO | 3.50(10), 5.17(10) | 3.453, 5.175 | -1.4%, +0.1% | 3.517, 5.139 | +0.5%, -0.6% |
| rms, mean | | | 5.3%, -3.2% | | 1.9%, -0.5% |

Manley et al. 2009 give the LA mode at L as 9.7(2) meV at 300 K
(phonondb 9.43 meV, -2.7%). The elastic constants of the force constants
(slopes of the acoustic branches) are C11 36.60, C12 8.96 and C44 6.34
GPa, against 37.61, 7.98 and 7.81 GPa measured at 4.2 K by Claytor and
Marshall 1960 (-2.7%, +12.3%, -18.8%), and give a Debye temperature as
T -> 0 of 155.1 K (167(1.5) K from the measured constants, 163(1) K from
the measured Cp). So the phonondb modes are right within 3% at Gamma, L
and in the optical branches, but the acoustic modes along [100] (TA and LA
at X, governed by C44 and C11 - C12) are 10 to 13% too low. The LO/TO
ratio at Gamma, 1.445, agrees with the measured 1.44(5) (Table II of
Woods et al.), though the high-frequency dielectric constant of phonondb,
3.498, is 19% above the value they list, 2.94(3). The shell model VI of
Cowley et al. (see Own calculation) gives C11, C12, C44 = 35.19, 7.93,
7.64 GPa (-6.4%, -0.7%, -2.1% from Claytor and Marshall at 4.2 K, it was
fitted to the constants of their Table IV, 35.3, 8.25, 7.67 GPa):

![Dispersion](results/plots/dispersion.svg)

These modes dominate the heat capacity below 30 K and much of the msd.
The candidate `output/NaI_sg225_SodiumIodide_scaled.ncmat` keeps the
phonondb curves and scales their energies below e1 by s, tapering
linearly to no change at 10 meV (below the LA mode at L, 9.6 meV, which
phonondb gives within 1.3%). `scripts/phonons.py` fits s to the Cv of
Berg and Morrison (Cp minus their Cp - Cv) from 3 to 30 K, weighted by
their limits of error, for e1 of 4 to 8 meV: e1 = 6 meV and s = 1.091 fit
best, within 0.7% from 3 to 30 K (e1 = 4 meV leaves Cv 5 to 6% low at 3
and 5 K, e1 = 8 meV 3.7% high at 5 K). The scaled curves raise the second
peak of I (LA modes, 8.6 meV in phonondb) by about 3%, the LA mode at X
is 9.9% above phonondb.

Measured displacements: Geeta Krishna et al. 1998 (X-ray powder, Cu Ka,
295(3) K, corrected for thermal diffuse scattering, which raised B by
about 2%) give B(Na) = 2.63(25) and B(I) = 1.81(15) Aa^2 (Table 1, the
abstract prints 2.63(20)), msd 0.0333(32) and 0.0229(19) Aa^2. Kemerink et al. 1986 measured the recoilless fraction of
the 27.77 keV line of 129I in NaI from 4.2 to 225 K, f(4.2 K) =
0.60(4), with the uncertainty relative to 4.2 K at other temperatures:
msd = -ln(f)/k^2 with k = 14.073/Aa. At 295 K:

| | Na | I |
| --- | --- | --- |
| Geeta Krishna et al. 1998 | 0.0333(32) | 0.0229(19) |
| file | 0.04058 (+2.3 sigma) | 0.03224 (+4.9 sigma) |
| phonondb | 0.03629 (+0.9 sigma) | 0.02787 (+2.6 sigma) |
| scaled phonondb | 0.03350 (+0.1 sigma) | 0.02399 (+0.6 sigma) |
| shell model VI | 0.03124 (-0.7 sigma) | 0.02550 (+1.4 sigma) |

The uncertainties of Kemerink et al. away from 4.2 K are relative to the
value at 4.2 K only. As their caption of Fig. 9 says, the total
uncertainty adds the relative uncertainty at 4.2 K (6.7% in f, 13% in the
msd) in quadrature, here in full up to the Debye temperature of their fit
(114 K) and half of it above. The point at 12 K (f = 0.478(12)) is printed
below the one at 30 K (0.481(13)) and far below 4.2 K: kept as printed,
but left out of the averages. The points scatter by more than their
uncertainties (92 K and 105 K: msd 0.00833 and 0.01019 Aa^2). From 30 to
225 K the msd of I is on average +22.8% from the measured one for the file
(chi2 per point 79), +6.9% for phonondb (7.9), -7.2% for the scaled
curves (11.8) and -1.7% for the shell model VI (2.9). At 4.2 K (msd
0.00258(34) Aa^2) the file is 9.7% above, phonondb 4.5% above, the
scaled curves 2.5% below, the shell model 1.2% above:

![msd](results/plots/msd.svg)

The curves are harmonic. The entropy of NIST-JANAF implies phonon
energies 4.0% below those of the scaled curves at 298.15 K (thermal
expansion, see below), so the msd of the real crystal at room temperature
should exceed those of curves fitted at low temperatures by several
percent, as the Moessbauer values do. The X-ray values at 295 K are
nevertheless at or below those of the scaled curves (they and the
Moessbauer values extrapolated to 295 K differ by about 2 sigma). So the
msd do not separate phonondb from the scaled curves, the heat capacity
below 30 K does, by far. The shell model VI of Cowley et al. 1963 is the
only candidate from a lattice dynamical model fitted to the measured
dispersion. It is closest to the Moessbauer values (-1.7%, chi2 per
point 2.9, against -7.2% and 11.8 for the scaled curves), to the
dispersion and to the entropy at 298.15 K (which implies phonon energies
3.3% below its own, 4.0% for the scaled curves), but its Cv is above
the measured Cp from 3 to 50 K beyond the limits of error, by up to 8.0%
at 10 K (limit of error 0.5%). The scaled curves are within the limits
of error from 3 to 25 K, the range they are fitted to, except at 20 K
(-0.7%, limit of error 0.5%), but their Cv is
also above the measured Cp at 30 to 50 K, by 0.3 to 0.5% (limit of error
0.2%, all four candidates are above it at 40 and 50 K). So no candidate
agrees with all the measurements: the scaled curves fit the heat
capacity, the shell model the msd of I near room temperature, where the
file is mostly used. The curves of the file are kept. Proposed, not
applied: the scaled phonondb curves
(`output/NaI_sg225_SodiumIodide.ncmat`), an empirical correction, with
the shell model as the alternative.

## Validation

Heat capacity below 300 K against Berg and Morrison 1957 (Cv = Cp minus
their Cp - Cv, which is 1.9% of Cp at 100 K and 5.9% at 270 K): apparent
Debye temperatures, and Cv/Cv(measured) - 1:

![Heat capacity, low temperatures](results/plots/thermo_low.svg)

| T [K] | 3 | 5 | 10 | 20 | 30 | 50 | 100 | 270 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | +112% | +95% | +54% | +16% | +8.1% | +3.7% | +1.2% | +0.2% |
| phonondb | +29% | +33% | +30% | +11% | +5.8% | +2.7% | +0.9% | +0.2% |
| scaled phonondb | -0.6% | +0.2% | -0.1% | -0.7% | +0.6% | +1.1% | +0.5% | +0.1% |
| shell model VI | +2.6% | +4.6% | +8.0% | +3.8% | +2.2% | +1.0% | +0.3% | +0.1% |

Beyond the limits of error (2% at 3 K, 0.5% from 10 to 20 K, 0.2%
above), the harmonic Cv is above the measured Cp from 3 to 80 K for the
file (by up to 112%), from 3 to 60 K for phonondb (up to 32.8%), from 30
to 50 K for the scaled curves (up to 0.5%) and from 3 to 50 K for the
shell model (up to 8.0%). The Cv of the shell model gives a Debye
temperature of 161.9 K at 2 K (scaled curves 163.6 K, phonondb 149.9 K,
file 125.8 K, measured 163(1) K as T -> 0). At 100 K Cowley et al. give
5.0665 cal/(g atom K) for their
model VI against 5.0465 measured (+0.4%, Table VI), the recalculated
model +0.3% (Cv of Berg and Morrison).

Against NIST-JANAF (Cp and S per mol of atoms): Cv is 0.7 to 1.5% below
Cp at 100 K for all four, 6.2 to 6.3% at 298.15 K (thermal expansion).
The entropy implies phonon energies higher than those of the curves by
6.1%, 3.8% and 1.5% at 100, 200 and 298.15 K (file), 3.7%, 1.5% and -0.6%
(phonondb), -0.1%, -1.9% and -4.0% (scaled phonondb) and +0.8%, -1.2%
and -3.3% (shell model VI). At 298.15 K the
harmonic entropy of the file exceeds the measured one, which includes the
softening by thermal expansion: the file is too soft. The scaled curves
fit the entropy at 100 K within 0.1% and fall below it at higher
temperatures as the expansion softens the crystal (Cp - Cv of Berg and
Morrison):

![Heat capacity and entropy](results/plots/thermo.svg)

No measured total cross sections of NaI (see Sources). The files at
293.15 and 77 K: the total cross sections of the polycrystal differ by at
most 0.6%, without Bragg scattering the scaled phonondb curves are up to
3.8% (293.15 K, near 1.5 Aa) and 4.7% (77 K, near 0.85 Aa) below the
file, the phonondb curves 1.9% and 2.4%, the shell model 3.5% and 4.3%.
The
Bragg intensities (F^2 with the Debye-Waller factors) of the scaled
phonondb curves are 34 to 82% above those of the file at d = 0.79 to 1.02
Aa at 293.15 K (8 to 18% at 77 K), those of the phonondb curves 18 to 32%
(4 to 8%), those of the shell model 12 to 63% (2 to 14%):

![Cross sections](results/plots/xs.svg)

Element data: Koester et al. 1986 measured 4.61(3) b at 1.26 eV and
4.08(10) b at 5.19 eV on iodine compounds, NCrystal (free scattering plus
1/v absorption) gives 4.625 b (+0.5 sigma) and 4.183 b (+1.0 sigma, the
first I-127 resonance at 20.4 eV lowers the measured value by
interference). For Na, Koester et al. 1979 (NaCl) give 3.10(7) and
3.05(4) b, NCrystal 3.081 and 3.043 b.

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against Berg and Morrison
1957 (NIST-JANAF on request) up to 300 K, of the entropy against
NIST-JANAF up to 900 K, of the msd of Na (Geeta Krishna et al.) and of I
(Geeta Krishna et al. and Kemerink et al.), of the phonon dispersion
(Woods et al., Manley et al., sound velocities from the elastic constants
of Claytor and Marshall, against the branches of phonondb), and of the
phonon spectra, and the summary of `results/summary.md`. These files are
written for the proposed `output/NaI_sg225_SodiumIodide.ncmat` (the scaled
phonondb curves) as the data file, with the unscaled phonondb curves and
the shell model VI as extra data files (the branches of the shell model
on request in the dispersion plot). The curves of NCrystal 4.4.6 appear only in the plots of
this README.

## Own calculation

`scripts/shellmodel.py` recalculates the shell models IV and VI of
Cowley et al. 1963 (Table III, NaI at 100 K) with `ncdataprep.rocksalt`.
Their notation: A and B'' are the nearest neighbour short-range forces
(B'' non-central), A' and B' the second neighbour forces between the
negative ions only (text p. 1031), in units of e^2/2v with v = 2 r0^3 =
66.0e-24 cm^3 (Table IV), so a = (4v)^(1/3) = 6.4151 Aa. The tangential
constant B follows from the equilibrium of the lattice, B + 2B' =
-(2/3) alpha_M Z^2, and the equations of motion take B + B''. The
polarisabilities are converted from 1e-24 cm^3 to units of v. Model IV
ties d1 = alpha1 d2/alpha2. Models I to III (and V, not given for NaI)
fix d1 = 0 with a polarisable Na, short-range forces acting on its core,
which `rocksalt` does not take, so they are not recalculated. Checks:
model VI gives C11, C12, C44 = 35.19, 7.93, 7.64 GPa against the printed
35.3, 7.97, 7.67 GPa of the model (Table IV), model IV 35.29, 8.24, 7.67
against the measured 35.3, 8.25, 7.67 GPa it was fitted to, and both give
the frequencies of Woods et al. within 4%. The VDOS per element of model
VI is sampled on a Gamma-centred 100^3 mesh reduced by the cubic symmetry
(Gaussian broadening 0.1 meV), with the E^2 law below 1 meV in
`output/NaI_sg225_SodiumIodide_cowley.ncmat` (model IV on a 48^3 mesh,
`output/vdos_cowleyIV.txt`, not judged further). The script takes about
40 s.

## Open issues

- Keep the curves of the file or take the scaled phonondb curves
  (proposed) or the phonondb curves: a choice for the maintainer, the
  default (keep) was taken (see `open.json`). If one is taken, the
  validation page is to be written for it as the data file.
- The scaled curves are an empirical correction, one parameter fitted to
  the heat capacity, not a lattice dynamical model. The shell model VI of
  Cowley et al. 1963 is the lattice dynamical alternative (closer to the
  Moessbauer msd and the dispersion, 8% above the heat capacity at 10 K):
  see `open.json`.
- The point at 12 K of Kemerink et al. (f below the one at 30 K) looks
  like a misprint or an outlier: kept as printed, flagged.
- All candidates are harmonic. The temperature dependence of the msd of I
  measured by Kemerink et al. includes the softening by thermal expansion.

## References

- H. E. Swanson, R. K. Fuyat and G. M. Ugrinic, NBS Circular 539, vol. IV
  (1955), https://doi.org/10.6028/NBS.CIRC.539v4
- W. T. Berg and J. A. Morrison, Proc. R. Soc. A 242, 467 (1957),
  https://doi.org/10.1098/rspa.1957.0189
- R. N. Claytor and B. J. Marshall, Phys. Rev. 120, 332 (1960),
  https://doi.org/10.1103/PhysRev.120.332
- A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran, Phys.
  Rev. 131, 1025 (1963), https://doi.org/10.1103/PhysRev.131.1025
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131, 1030 (1963), https://doi.org/10.1103/PhysRev.131.1030
- G. J. Kemerink, N. Ravi and H. de Waard, J. Phys. C 19, 4897 (1986),
  https://doi.org/10.1088/0022-3719/19/25/009
- P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta Cryst. A54,
  253 (1998), https://doi.org/10.1107/S0108767397017388
- M. E. Manley et al., Phys. Rev. B 79, 134304 (2009),
  https://doi.org/10.1103/PhysRevB.79.134304
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 323, 359 (1986),
  https://doi.org/10.1007/BF01283794 (EXFOR 22001022)
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 292, 95 (1979),
  https://doi.org/10.1007/BF01434635 (EXFOR 21660017)
- A. Togo, phonondb, mp-23268,
  https://mdr.nims.go.jp/datasets/b7d4b9cc-2889-44ae-9d62-bb87943802b4
- A. Togo and I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
