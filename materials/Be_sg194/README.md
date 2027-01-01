# Be_sg194

## Summary

- No error in the data of the file: `results/` holds the file of NCrystal
  4.4.6 as it is.
- **Measured uij shape proposed** (`output/Be_sg194.ncmat`, the data file
  of the validation page): the single site is anisotropic, U11 0.00597(3)
  and U33 0.00540(3) Aa^2 at 295K from neutron diffraction on a single
  crystal (Larsen, Lehmann and Merisalo 1980), anisotropy 0.099, above
  `matutils.ANISO_THRESHOLD`. X-ray diffraction and the DFT phonons of
  mp-87 give nearly the same shape. The effect on the cross sections is
  tiny (Bragg 0.07% rms at 293K). Same cell and VDOS curve.
- Header updated in the proposed file (and in `output/Be_sg194_nouij.ncmat`,
  the data lines of NCrystal 4.4.6 with the header alone, if the uij are
  not taken): title, phase range 0 to 1543K, structure reference in the
  list style, two COD entries added as compatible, the VDOS credited to
  its evaluators and publications, checks of the VDOS.
- VDOS of ENDF/B-VIII.0 kept: it is the closer of the two candidates to
  every measurement (heat capacity of Ahlers below 30K, Cp and entropy of
  NIST-JANAF, measured displacements). The Materials Project phonons of
  mp-87 are stiffer, and are an extra data file of the page. Neither
  agrees with the measurements within their uncertainties: both DFT
  calculations are slightly too stiff at room temperature (msd 5 to 7% low)
  and have too soft acoustic branches (heat capacity 19 and 32% high at
  5K).
- Total cross sections can not decide between the candidates: they differ
  by 3% below the Bragg cut-off at 293K, where the measured samples differ
  among themselves by a factor of 2 (small angle scattering, impurities).
  Above 0.1 eV the file agrees within 0.3% with Harvey et al. 1982 and
  Koester and Waschkowski 1973 (scattering length of NCrystal's element
  data confirmed), and lies from 8% below (Kanda et al. 1980, 300K) to 4% above the other
  sets.

## Review of the existing file

The file of NCrystal 4.4.6 has the cell of Wyckoff (Crystal Structures,
vol. 1, 1963), COD 9008488 (AMCSD 0011165): a=2.2866, c=3.5833 Aa, SG 194,
Be at (1/3,2/3,1/4). Cell, space group and position agree with the COD
entry. Density 1.8447 g/cm3 (COD 1.845). Isotropic displacements. The VDOS
is the curve of the LEAPR input file of the thermal scattering law of Be
metal of ENDF/B-VIII.0 (tsl-Be-metal.leapr), 125 points from 0.70 to
87.6 meV.

Header:

1. Title "Beryllium" only (already in
   `ncrystal/patches/080600-stdlib-titles.patch`).
2. No phase range. alpha-Be (hcp) exists from 0 to 1543K, then beta-Be
   (bcc) to the melting point at 1563K (Alcock, Chase and Itkin 1993, J.
   Phys. Chem. Ref. Data 22, 1, Table 1-1, the newer evaluation). NIST-JANAF
   Be-001 has the transition at 1527K.
3. The structure reference is not in the list style (no title, AMCSD entry
   number without address).
4. The VDOS is credited only to the file of ENDF/B-VIII, not to its
   evaluators or a publication. The ENDF file (MAT 26, EVAL-SEP17) names J.
   L. Wormald, Y. Zhu and A. I. Hawari (LEIP group, North Carolina State
   University), ab initio lattice dynamics, and cites Hawari, Nucl. Data
   Sheets 118 (2014) 172 (https://doi.org/10.1016/j.nds.2014.04.029),
   Wormald and Hawari, EPJ Web Conf. 146 (2017) 13002
   (https://doi.org/10.1051/epjconf/201714613002), and Zhu and Hawari,
   ICNC 2015. ENDF/B-VIII.0 is Brown et al., Nucl. Data Sheets 148 (2018) 1
   (https://doi.org/10.1016/j.nds.2018.02.001). Simeonov, Gil, Fleming and
   Hawari (2025, OSTI 3007776, open) state that the ENDF/B-VIII.0 phonons
   are DFT at 0K, and that ENDF/B-VIII.1 kept the same phonons with a
   refined lattice and added cryogenic temperatures.

NCrystal element data of Be: b = 7.79 fm, sigma_inc 0.0018 b, absorption
7.6 mb in NCrystal 4.4.7 (8.3 mb with `elements/Be/`, patch
080500-atomdb-beryllium-absorption.patch). The total cross sections above
0.1 eV confirm the scattering length (below).

## Sources

`scripts/fetch.py` gets: the file of NCrystal 4.4.6, COD 9008488 (used),
9012007, 9012010, 9012011 (Gordon 1949, J. Appl. Phys. 20, 908,
https://doi.org/10.1063/1.1698252, at 24, 74 and 95C), 9012032 (Yang and
Coppens 1978) and 9017314 (Larsen and Hansen 1984), the Materials Project
entry mp-87 (structure and pheasy force constants), NIST-JANAF Be-001, 21
EXFOR subentries of total cross sections and, transcribed into CSV files
with their provenance, the displacements of the abstract of Larsen and
Hansen 1984 and the heat capacity equations 2-1 to 2-4 of Alcock et al.
1993 (text of the publication).

phonondb has no entry for Be. EXFOR (`ncdataprep exfor`, 4-BE-9 and
4-BE-0, N,TOT below 100 eV) has 35 subentries, of which those with data
below 10 eV are fetched. The double differential cross section of Glazkov
et al. 1989 (EXFOR 41021002, 105 meV, 95K) was not used: the validation
pages have no such plot, and the incoherent approximation of NCrystal makes
it weak evidence for a coherent scatterer.

Papers read: Larsen and Hansen 1984 (Acta Cryst. B40, 169,
https://doi.org/10.1107/S0108768184001932), Stedman, Amilius, Pauli and
Sundin 1976 (J. Phys. F 6, 157, https://doi.org/10.1088/0305-4608/6/2/012),
Alcock, Chase and Itkin 1993 (https://doi.org/10.1063/1.555935, free NIST
reprint), Landolt-Bornstein III/13a (phonon states of Be), Simeonov et al.
2025 (OSTI 3007776), the NRL tight-binding study of Be (Shi et al. 2020,
open manuscript OSTI 1851895, quoted for the bulk modulus only).

Used only as quoted by others: Larsen, Lehmann and Merisalo 1980 (Acta
Cryst. A36, 159, https://doi.org/10.1107/S0567739480000356, neutron uij,
quoted by Larsen and Hansen 1984), Ahlers 1966 (Phys. Rev. 145, 419,
https://doi.org/10.1103/PhysRev.145.419, quoted by Alcock et al.), Hill
and Smith 1953 (Phil. Mag. 44, 636,
https://doi.org/10.1080/14786440608521042, quoted by Alcock et al.),
Silversmith and Averbach 1970 (Phys. Rev. B 1, 567,
https://doi.org/10.1103/PhysRevB.1.567, bulk modulus, quoted by Shi et
al.). Schmunk, Brugger, Randolph and Strong 1962 (Phys. Rev. 128, 562,
https://doi.org/10.1103/PhysRev.128.562, dispersion at room temperature)
was not obtained: Stedman et al. 1976 measured with better resolution and give the
room temperature shifts.

## Structure

The cell of Wyckoff 1963 is kept: it agrees with the room temperature
measurements within 0.06%. Bragg cross sections at 293.15K (with the
dynamics of the proposed file), mean difference to the data file: Gordon
1949 at 24C (a=2.2858, c=3.5842) 0.14%, Larsen and Hansen 1984 (2.2853,
3.5842) 0.18%, mp-87 (DFT, 2.2648, 3.5741, density 1.8852 g/cm3) 3.1%.
Bragg cut-off 3.96 Aa (5.2 meV).

![structures](results/plots/structures.svg)

Displacements: one site (2c, -6m2), U22 = U11 = 2 U12, U13 = U23 = 0.
Measured at 295K (Larsen and Hansen 1984, abstract, all corrected for
thermal diffuse scattering):

| source | U11 [Aa^2] | U33 [Aa^2] | Ueq [Aa^2] | U33/U11 |
|---|---|---|---|---|
| neutron (Larsen, Lehmann and Merisalo 1980) | 0.00597(3) | 0.00540(3) | 0.00578(2) | 0.905 |
| X-ray, Mo and Ag joint high order (Larsen and Hansen 1984) | 0.00619(2) | 0.00543(3) | 0.00594(2) | 0.877 |
| X-ray, Manninen and Suortti 1979 (quoted) | 0.00583(13) | 0.00526(13) | 0.00564 | 0.902 |
| phonopy, mp-87, 293.15K | 0.00553 | 0.00489 | 0.00532 | 0.885 |

COD 9012032 (Yang and Coppens 1978) has U11 0.0072, U33 0.0066 Aa^2 from
the X-ray data of Brown 1972, which Larsen and Hansen show to be too large
(U33/U11 0.917). The neutron values are the most direct measurement, and
are used: anisotropy 0.099 (`matutils.anisotropy`), above the threshold of
0.05. The proposed file lists `uij 0.00597 0.00597 0.0054 0.002985 0 0`
(symmetrised with `review.symmetrised_uij`). The structure factor check
(`review.check_uij`) agrees to 1e-14, and to 0.73 with U12 of opposite
sign. Bragg cross sections with the uij against the isotropic file:
0.06% rms (0.13% at most) at 20K, 0.07% (0.18%) at 293.15K, 0.12%
(0.30%) at 600K, from 0.5 to 3.9 Aa.

## Dynamics

Candidates: the VDOS of NCrystal 4.4.6 (ENDF/B-VIII.0, DFT lattice
dynamics at 0K) and the phonons of the Materials Project mp-87 (VASP,
pheasy, relaxed cell a=2.2590, c=3.5597 Aa, no imaginary modes on a
61x61x35 mesh), by `scripts/phonons.py` with phonopy (VDOS on a 139x139x77
mesh, msd per axis, uij at 20 to 1000K). The phonopy cell has the atoms at
(1/6,1/3,1/4) and (5/6,2/3,3/4) with c along -y: the sites of the data file
inverted and shifted by (1/2,0,1/2), so the rotation is -1 (the msd per
axis reproduces the uij of phonopy to 1e-8). No own calculation: the
material has published DFT phonons from two sources already, and a DFT run
was not possible within the compute limits of this review.

| | largest energy | <E^-2>^-1/2 | <E^-1>^-1 | <E> |
|---|---|---|---|---|
| ENDF/B-VIII.0 (NCrystal 4.4.6) | 86.9 meV | 53.69 | 57.71 | 61.97 meV |
| mp-87 | 87.5 meV | 54.30 | 58.69 | 63.10 meV |

![vdos](results/plots/vdos.svg)

**Heat capacity.** The electronic part gamma T is removed with gamma =
0.1714(8) mJ/(K^2 mol) (Ahlers 1966). Below 30K the most reliable
measurements are those of Ahlers (zone refined Be, residual resistance
ratio 1100), given only as a fit (Alcock et al., Eq. 2-1), Debye
temperature 1481(16)K, uncertainty of the lattice part 3.3% at 5K and
3.8% at 20K. From 40 to 298K the only measurements are those of Hill and
Smith 1953 (commercial sample, 0.15% Cl, 0.1% O), as fitted by Alcock et
al. (Eqs. 2-3, 2-4): their own low temperature fit (gamma 0.226, Debye
temperature 1160K) is about twice the measurements of Ahlers, and Alcock
et al. consider their values above 20K too high as well. NIST-JANAF Be-001
from 100K. Cp - Cv at 298.15K: 0.149 J/(K mol) (0.9% of Cp), from the
expansion of Gordon 1949 from 24 to 95C (alpha_a 10.6e-6, alpha_c 9.2e-6
1/K) and K_T of about 110 GPa.

Cv against Cp - gamma T (Ahlers to 30K, Alcock et al. to 298.15K, then
NIST-JANAF):

| T [K] | 3 | 5 | 10 | 20 | 30 | 40 | 60 | 80 | 100 | 200 | 298.15 | 500 | 1000 | 1500 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ENDF/B-VIII.0 | +26.5% | +19.3% | +9.0% | +4.7% | -2.7% | -36.4% | -18.8% | -4.6% | -3.0% | -2.2% | -4.3% | -4.2% | -12.0% | -22.1% |
| mp-87 | +34.6% | +31.5% | +25.5% | +13.4% | +2.2% | -34.8% | -21.0% | -9.9% | -8.6% | -5.1% | -5.9% | -4.8% | -12.1% | -22.2% |

Against NIST-JANAF alone: ENDF/B-VIII.0 -3.3%, -2.0%, -4.0% at 100, 200,
298.15K, mp-87 -8.9%, -4.9%, -5.5%. At 298.15K, after Cp - Cv: -3.1%
and -4.6%. Debye temperatures of Cv at 3 and 5K: ENDF/B-VIII.0 1369 and 1393K,
mp-87 1340 and 1348K (elastic Debye temperature of mp-87 from its sound
velocities 1359K), against 1481(16)K of Ahlers. Both curves have too much
weight at the lowest energies (too soft acoustic branches, mp-87 much
more: its slowest TA velocity along [100], polarised in the basal plane,
is 6904 m/s, against 9259 m/s for the other TA branch). Note that
NCrystal extends the curve below its first point (0.70 meV) as E^2, so the
Cv below 10K of the ENDF/B-VIII.0 curve follows from its first few points.
Both are too stiff from 100 to 300K (Cv 2 to 4% low). The dip near 40 to
60K is in the evaluation of Hill and Smith, not in the candidates.

![heat capacity](results/plots/heatcapacity.svg)

**Entropy.** Against NIST-JANAF (gamma T removed): ENDF/B-VIII.0 -4.4%,
-2.4%, -2.6%, -3.4%, -5.2%, -8.0% at 100, 200, 298.15, 500, 1000, 1500K,
mp-87 -8.7%, -6.4%, -5.5%, -5.3%, -6.3%, -8.9%. The phonon energies this
implies (`compare.softening`): ENDF/B-VIII.0 -1.2%, -1.0%, -1.5%, -3.1%,
-7.5%, -14.6%, mp-87 -2.4%, -2.7%, -3.3%, -4.8%, -9.2%, -16.1%. Debye
temperatures from the entropy of NIST-JANAF: 1099, 994, 971, 948, 901,
832K. Scaling the phonon energies of ENDF/B-VIII.0 by these factors gives
an msd of 0.00564, 0.00972 and 0.01668 Aa^2 at 298.15, 600 and 1000K
(harmonic 0.00551, 0.00906, 0.01432).

![debye](results/plots/debye.svg)

**Displacements.** msd at 295K: ENDF/B-VIII.0 0.00548 Aa^2, 5.2% below the
neutron Ueq and 7.7% below the X-ray Ueq of Larsen et al., mp-87 0.00538
Aa^2, 6.9% and 9.4% below. With the softening implied by the entropy the
ENDF/B-VIII.0 curve would be 2.4% higher. The proposed file at 295K: U11
0.00566, U33 0.00512 Aa^2 (both 5.2% below the neutron values). phonopy
with mp-87: U33/U11 0.925 at 20K, 0.885 at 293.15K, 0.863 at 600K, so the
shape of the neutron study (0.905) lies within the range the phonons give.

![msd](results/plots/msd.svg)

**Phonon dispersion.** mp-87 at the symmetry points (THz, degenerate
values once):

| point | mp-87 [THz] |
|---|---|
| Gamma | 13.83, 14.01, 20.98 |
| M | 12.37, 12.96, 17.48, 17.74, 18.37, 18.54 |
| K | 15.34, 15.37, 15.46, 16.53, 16.58, 19.94 |
| A | 10.91, 10.93, 15.53 |
| L | 14.95, 15.64, 19.78 |
| H | 13.20, 18.20, 19.98 |

Stedman et al. 1976 measured the frequencies at these points at 80K by
inelastic neutron scattering (their Table 1, errors 0.03 to 0.05 THz, in
`input/stedman1976_table1.csv`). The labels H1 and H3+ of the table appear
swapped against their figures 4 and 5, and the calculated K3 and K5 carry a
footnote on their assignment, so `scripts/plots.py` compares by value: at
each point the measured levels and the mp-87 levels of the same degeneracy
are matched in order of frequency (the mp-87 force constants split
degenerate levels by up to 0.18 THz, the mean is used).

| point | measured, 80K [THz] | mp-87 [THz] | mp-87 above |
|---|---|---|---|
| Gamma | 13.73, 20.28 | 13.92, 20.98 | 1.4, 3.4% |
| M | 11.86, 12.41, 16.73, 16.90, 17.45, 17.79 | 12.37, 12.96, 17.48, 17.74, 18.37, 18.54 | 4.2 to 5.3% |
| K | singlets 15.97, 18.80, doublets 14.59, 14.65 | 15.46, 19.94, 15.35, 16.55 | -3.2, 6.1, 5.2, 13.0% |
| A | 10.72, 14.90 | 10.92, 15.53 | 1.8, 4.2% |
| L | 14.23, 15.07, 19.04 | 14.95, 15.64, 19.78 | 3.8 to 5.0% |
| H | 12.30, 17.30, 19.10 | 13.20, 18.20, 19.98 | 4.6 to 7.3% |

On average mp-87 is 4.5% above the 20 measured levels, 1.4 to 7.3% outside
K. At K the two measured doublets are 0.06 THz apart and those of mp-87 1.2
THz, so one of them is 13% high whichever way they are paired (the
measured levels at K do not follow the pair-force relation 2 nu(K5)^2 =
nu(K1)^2 + nu(K3)^2 either, as Stedman et al. note). From 80 to 300K the
measured frequencies fall by 0.06 to 0.13 THz (Stedman et al.), below 1%,
so the deviation is not a temperature effect. Gamma5+ (the Raman active
E2g mode) is 13.64(3) THz at 300K: mp-87 has 13.92 THz, 2.1% higher.
Frequencies that are too high go the same way as the msd of mp-87, 6.9%
below the neutron value.
Its sound velocities: along [100] 6904, 9259, 11603 m/s, along [001] 9185,
9483, 13762 m/s. The ENDF/B-VIII.0 force constants are not published.

![dispersion](results/plots/dispersion.svg)

**Choice.** The ENDF/B-VIII.0 curve is closer than mp-87 to every
measurement: msd at 295K (5.2% against 6.9% low), Cv at 5K (19% against
32% high), Cv and entropy at 100 to 300K (2 to 4% against 5 to 9% low).
Neither agrees within the uncertainties of the measurements, so this is
said in the header and summary. A curve with energies scaled by hand is
not proposed.

## Validation

Total cross sections (medians of ln(calculated/measured), proposed file,
NCrystal 4.4.6 gives the same within 0.001, mp-87 differs only below the
Bragg cut-off, by 0.02 to 0.03):

| EXFOR | data | below 5.2 meV | 5.2 meV to 0.1 eV | above 0.1 eV |
|---|---|---|---|---|
| 13733002 | Harvey et al. 1982, sintered, 293K | -0.640 | +0.036 (rms 0.115) | +0.003 (rms 0.007) |
| 40207005 | Gerasimov et al. 1972, hot pressed, 60 um | -0.927 | +0.080 (rms 0.180) | +0.015 |
| 40207004 | Gerasimov et al. 1972, 200-300 um | -0.758 | +0.100 (rms 0.212) | +0.028 |
| 40207002 | Gerasimov et al. 1972, 600 um, normal to axis | -0.085 | +0.166 (rms 0.443) | +0.040 |
| 40207003 | Gerasimov et al. 1972, 600 um, along axis | -0.478 | +0.229 (rms 0.596) | +0.029 |
| 32767002 | Liu et al. 2017 | -0.537 | +0.060 (rms 0.181) | +0.037 |
| 30776002 | Adib et al. 1979, powder | -0.849 | +0.025 | +0.030 |
| 11204003 | Palevsky and Smith 1952, 300K | +0.061 | | |
| 11258002 | Rainwater and Havens 1944, 4.15 g/cm2 | | +0.146 | +0.020 |
| 22620002 | Koester and Waschkowski 1973, 1.25 and 5.2 eV | | | +0.003 |
| 11204005 | Palevsky and Smith 1952, 100K | -0.336 | | |
| 11204004 | Palevsky and Smith 1952, 440K | +0.126 | | |
| 21657002-5 | Kanda et al. 1980, 300, 573, 773, 973K | -0.085, -0.117, -0.091, -0.049 | +0.014, +0.097, +0.106, +0.136 | -0.080, -0.035, -0.005, +0.023 |
| 30776014 | Adib et al. 1979, powder, 103K | -2.054 | | |

Left out: 13874002 (Harvey et al. 1982, thin sample, -0.392 above 0.1
eV), 11258003 and 11258004 (Rainwater and Havens 1944, thick samples,
+0.41 and +0.76 between 5.2 meV and 0.1 eV, against +0.15 for their thin
sample), 31178002 (Duggal 1962, imperfect single crystals). The EN column
of the Rainwater and Havens sets holds wavelengths in Aa (handled in
`scripts/plots.py`). Proposal at 293.15K: at 2.5 meV inelastic 0.4725,
incoherent elastic 0.0018, absorption 0.0242 barn, at 25.3 meV inelastic
0.341 and Bragg 6.607 barn. With the absorption of `elements/Be/` (8.3
instead of 7.6 mb) the cross sections below the cut-off at 100K rise by
about 5%, still far below the Palevsky and Smith value.

![xs](results/plots/xs.svg)

Validation page (`results/datalib/`): total cross sections at room
temperature, 100 to 440K and 573 to 973K (EXFOR as above), heat capacity
(Ahlers fit, NIST-JANAF, Alcock et al. on request), entropy (NIST-JANAF),
msd (neutron and X-ray Ueq), uij (neutron, X-ray on request), dispersion
(Stedman et al. 1976 at the symmetry points, the branches of mp-87 on
request), VDOS (no data). The data file of mp-87 is on request.

## Open issues

- No measured phonon spectrum of Be was found as numbers in open sources.
- The questions for the maintainer are in `open.json`.
