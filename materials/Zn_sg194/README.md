# Zn_sg194

## Summary

Parked (no usable candidate VDOS). Zn_sg194.ncmat of NCrystal 4.4.6 has a
VDOS digitised
from Landolt-Boernstein (msd 0.0150 Aa^2 at 293K) and no uij. The
measured U11, U33 of Nuss et al. 2010 (single-crystal X-ray, 40-500K)
and Skelton and Katz 1968 (300K) give:

- **uij added** in `results/Zn_sg194.ncmat`: the shape measured at 300K by
  Nuss et al. (U11=0.0110, U33=0.0269 Aa^2, U33/U11=2.45), with the VDOS
  of the file kept (anisotropy 0.98). Bragg cross sections change by
  1.3% on average (NCrystal 4.4.6 against `results/`, 0.5-7 Aa, 293.15K). Not
  delivered while parked.
- **The VDOS of the file is about 6% low in msd** at 293-300K (5-8%
  below the three measurements), but its rise from 100 to 300K matches
  that of Nuss et al. within 1%: the gap is a nearly constant offset of
  0.0008 to 0.0010 Aa^2.
- **Heat capacity** (NBS Monograph 21, less gamma T and Cp - Cv): the VDOS
  of the file is within 2% from 30 to 140K. Below, against Cetas et al.
  1969 (1 to 25K, 0.5%), it is 6 to 186% above (11% at 20K, 40% at 10K,
  141% at 4K, Debye temperature at 0K 228K against 325.4(3.5)K), a fault
  of the E^2 extension below 5.55 meV, stated in the header.
  Scaling the curve by 0.978 (to match the entropy of NIST-JANAF at 298K)
  puts its heat capacity 1 to 5% above the measured one at 30 to 100K and
  its msd rise 4% above the measured one: not proposed (section "Heat
  capacity").
- Our DFPT (unstable, see below) gives U33 1.75-2 times the measured
  value, and U11 14-25% too small, and its dispersion is 19% rms off the
  phonons measured at 80K by Almqvist and Stedman 1971: not proposed. Its curves and uij are in
  `output/Zn_sg194.ncmat`, for comparison.
- The cell of the file (Wyckoff 1963) is within 0.05% of the 300K cell
  of Nuss et al. (a as measured at 343K, c at 303K): kept.

## Sources

- COD 9008522: Wyckoff 1963 (also AMCSD 0011200). Cell used.
- J. Nuss, U. Wedig, A. Kirfel, M. Jansen, Z. Anorg. Allg. Chem. 636, 309
  (2010): single-crystal X-ray (Mo K-alpha), a, c, U11, U33 from 40 to
  300K (one crystal) and 260 to 500K (another), Table 2. Compared, and
  the uij shape at 300K (first series) used. Its two 300K refinements
  differ by 2% (U11) and 3% (U33). Two misprints in Table 2 are in
  UPSTREAM_ERRORS.md.
- E. F. Skelton, J. L. Katz, Phys. Rev. 171, 801 (1968): single-crystal
  X-ray, U11=0.0112(3) and U33=0.0259(10) Aa^2 at 300K (text, p. 803).
  Other temperatures only in figures. Compared.
- V. F. Sears, S. A. Shelley, Acta Cryst. A 47, 441 (1991): model of the
  Debye-Waller factor fitted to the phonon density of states from
  measured dispersion (Young and Koppel 1964), Table 1. Its isotropic
  msd is compared.
- R. J. Corruccini and J. J. Gniewek, "Specific heats and enthalpies of
  technical solids at low temperatures", NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21: Table 4 (printed p. 14), smoothed
  Cp of zinc from 1 to 300K from Bronson and Wilson 1936, Clusius and
  Harteck 1928, Silvidi and Daunt 1950 and Smith 1955
  (`input/corruccini1960_zinc.csv`, written by `scripts/fetch.py`, values
  checked against the page, the H-H0 column agrees with the integral of
  Cp within 1% from 20K), and Table 3 (p. 6): gamma = 0.63 mJ/(K^2 mol)
  and the Debye temperature at 0K, 300K (up to 4K). Stated accuracy at
  best about 1% up to 20K and 0.2% above 40K. The rows from 1 to 6K have
  two figures, and gamma T is 88 to 20% of Cp there, so they test the
  lattice part only roughly. The entropy is integrated from Cp (log-log
  interpolation): 41.51 J/(K mol) at 298.15K, against 41.72 of NIST-JANAF.
- T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679,
  https://doi.org/10.1103/PhysRev.182.679: smoothed Cp of a zinc single
  crystal (99.999+%) from 1 to 4.2K (Table III, T58 scale) and 3.8 to 25K
  (Table IV, T618 scale), with the equivalent Debye temperature of Cp - a1
  T, accuracy about 0.5%, and from Table II (p. 681) a1 = 643.3(10)
  microJ/(K^2 mol) and the Debye temperature at 0K 325.4(3.5)K (fit from 1
  to 4K). Transcribed into `scripts/fetch.py` (Table III below 3.8K, Table
  IV from 3.8K used), rows checked against the page. The printed Debye
  temperatures follow from Cp - a1 T within 0.2K, except at 3.8 to 5K in
  Table IV, 0.5 to 1.0K above (perhaps a different a1 for that table).
- L. Almqvist and R. Stedman, J. Phys. F 1 (1971) 785,
  https://doi.org/10.1088/0305-4608/1/6/312: phonon frequencies of zinc
  measured by inelastic neutron scattering at 80K along all symmetry lines
  (Table 1, pp. 787-788, 203 values with counting errors of 0.01 to 0.04
  THz), cell at 80K a = 2.6596, c = 4.8784 Aa. No force constant model
  published (a central-force fit is mentioned, p. 785). Transcribed into
  `scripts/fetch.py`, rows checked against the pages.
- H. M. Ledbetter, "Elastic properties of zinc: a compilation and a
  review", J. Phys. Chem. Ref. Data 6 (1977) 1181,
  https://doi.org/10.1063/1.555564: bulk modulus of polycrystals 0.60(3)e11
  N/m^2 (Table 4, average of static measurements, used as K_T for Cp - Cv),
  and the recommended Debye temperature at 0K, 328K from elastic constants
  (322K calorimetric, after Garland and Silverman 1961, p. 1198).
- NIST-JANAF table Zn-001: Cp and S from 100K, compared.
- EXFOR: total cross sections (see the plot below).

## Structure

The cell of Wyckoff (a=2.6648, c=4.9467 Aa, no temperature given) lies
between the 300K values of Nuss et al. (a=2.6636, c=4.9457 Aa) and their
350K values: a matches about 343K, c 303K (second series, interpolated).
It is kept.

Zn is strongly anisotropic: measured U33/U11 is 1.6 at 40K and 2.4-2.6
from 240 to 500K (Skelton: 2.31 at 300K, neutron values of Merisalo and
Larsen quoted by Nuss et al.: 2.25-2.55 at 295K). `results/Zn_sg194.ncmat`
has the
shape of Nuss et al. at 300K (first series, U12=U11/2, U13=U23=0, as for
site 2c). NCrystal scales it to the msd of the VDOS.

## Dynamics

![msd](results/plots/msd.svg)

msd (2U11+U33)/3 of the VDOS of the file against the measurements:

| T [K] | measured msd [Aa^2] | file | Sears model |
| --- | --- | --- | --- |
| 40 | 0.0047 (Nuss) | -31% | -38% |
| 100 | 0.0066 (Nuss) | -15% | -18% |
| 200 | 0.0112 (Nuss) | -7% | -10% |
| 300 | 0.0163, 0.0167 (Nuss), 0.0161 (Skelton) | -6, -8, -5% | -9, -11, -8% |
| 400 | 0.0230 (Nuss) | -12% | -15% |
| 500 | 0.0299 (Nuss) | -15% | -18% |

Near room temperature the file is 5-8% low. At 40-100K the
measurements are well above both the file and the model of Sears and
Shelley (from measured dispersion), so the low-temperature values of
Nuss et al. probably carry an offset (their fits give U11=0.0030 and
U33=0.0037 Aa^2 at 0K). Above 300K the gap grows, as expected from
anharmonic softening. The entropy of NIST-JANAF, less gamma T (gamma
0.63 mJ/(K^2 mol), NBS Monograph 21, Table 3), implies phonon energies of
the file +0.5% at 100K, -0.8% at 200K, -2.2% at 298K, -3.8% at 400K and
-7.7% at 600K (Garland and Silverman 1961,
https://doi.org/10.1063/1.1731674, give gamma 1.56e-4 cal/(K^2 mol), 0.653
mJ/(K^2 mol)).

The file could be made to match the msd at 293K better by scaling its
energies by about 0.978 (as the entropy of NIST-JANAF without its
electronic part suggests, giving msd 0.0157 Aa^2 at 293K). The heat
capacity and the rise of the measured msd speak against it (section
"Heat capacity").

The measured msd rises from 100 to 300K by 4.91e-5 Aa^2/K (Nuss et al.,
first series, linear fit), the file by 4.86e-5 (ratio 0.99), the curve
scaled by 0.978 by 5.09e-5 (1.04), own DFPT by 6.83e-5 (1.39). The
measured values less those of the file are 0.00101, 0.00082 and 0.00098
Aa^2 at 100, 200 and 300K (0.0015 at 40K): a nearly constant offset, as
from static disorder or a systematic error of the refinements, rather than
phonons too stiff. Above 300K the second series rises 1.3 times faster
than the file (anharmonic softening).

### Heat capacity

Cv of each curve against the Cp of NBS Monograph 21 less the electronic
part (gamma T, gamma = 0.63 mJ/(K^2 mol), Table 3, against 0.653 of
Garland and Silverman) and less Cp - Cv. Cp - Cv = T V beta^2 K_T, with beta = 2
alpha_a + alpha_c from cubic fits of the cell of Nuss et al. (40 to 300K)
and K_T = 60 GPa (Ledbetter 1977), is A Cp^2 T with A = 6.9e-6 mol/J (6.6
to 7.1e-6 from 100 to 300K), used at all temperatures: 0.2% of Cp at 40K,
0.6% at 60K, 1.3% at 100K, 3.3% at 200K and 5.3% at 300K. Above about
100K it is larger than the differences between the curves (1.0% between
the file and the scaled curve at 100K, 0.2% at 300K) and uncertain by
about 12% of itself, so the heat capacity tests the curves only below.

| T [K] | 1 to 4 | 6 to 10 | 15 to 25 | 30 to 60 | 70 to 140 | 160 to 300 |
| --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (Landolt-Boernstein) | +83 to +132% | +32 to +136% | +8 to +23% | -1.5 to +0.7% | +0.1 to +1.6% | +0.4 to +0.8% |
| scaled by 0.978 | +96 to +148% | +43 to +153% | +13 to +32% | +1.0 to +5.0% | +1.3 to +2.8% | +0.8 to +1.0% |
| own DFPT (unstable) | +719 to +926% | +143 to +670% | +7 to +44% | -1.0 to +0.2% | +0.8 to +2.1% | +0.6 to +0.9% |

Against Cetas et al. 1969, less a1 T (643.3 microJ/(K^2 mol)), smallest
and largest Cv/(Cp - a1 T) - 1 in each range (Cp - Cv is below 0.2% of Cp
there):

| curve | theta0 | 1-3K | 3-5K | 5-8K | 8-12K | 12-16K | 16-20K | 20-25K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured | 325.4(3.5)K | | | | | | | |
| NCrystal 4.4.6 | 228K | +160 to +186% | +120 to +160% | +61 to +120% | +30 to +61% | +18 to +30% | +11 to +18% | +6 to +11% |
| scaled by 0.978 | 223K | +178 to +206% | +136 to +178% | +74 to +136% | +40 to +74% | +27 to +40% | +17 to +27% | +12 to +17% |
| own DFPT (unstable) | 139K | +1047 to +1180% | +712 to +1047% | +296 to +712% | +89 to +296% | +33 to +89% | +14 to +33% | +6 to +14% |

Debye temperatures from Cv (K) at 1, 4, 10, 15, 20 and 25K: Cetas et al.
(Cp - a1 T) 324, 306, 236, 209, 203, 205, file 228, 228, 211, 196, 196,
200. Cetas et al. against NBS Monograph 21 in Cp: -2.6 to -4.4% from 1
to 4K, +15.8% at 6K, -0.5% at 8K, -5.7% at 10K, +1.7% at 15K, +7.6% at
20K, +1.3% at 25K. The rows of NBS Monograph 21 below 30K (older
measurements, two figures up to 6K) differ from Cetas et al. by up to
16%, so Cetas et al. replace them for the comparison below 25K. They show the fault of the E^2
extension to be larger than NBS Monograph 21 gave: Cv 141% too high at
4K (not 83 to 132% from 1 to 4K) and still 6 to 11% at 20 to 25K.

Without Cp - Cv, the file is -1.9 to +0.4% from 30 to 100K and the
scaled curve +0.4 to +2.8%. NIST-JANAF (from 100K) has a Cp 1.5% above NBS
Monograph 21 at 100K, 0.2% below at 200K. Against it, less gamma T and Cp
- Cv, the file is 0.0% at 100K and the scaled curve +1.1%.

| | NCrystal 4.4.6 | scaled by 0.978 | own DFPT | measured |
| --- | --- | --- | --- | --- |
| Debye temperature at 0K | 228K | 223K | 139K | 325.4(3.5)K (Cetas et al. 1969), 300K (NBS Monograph 21), 328K (elastic, Ledbetter 1977) |
| phonon energies from S at 100, 200, 298K (NBS Monograph 21) | +0.8, 0.0, -1.4% | +2.5, +2.1, +0.8% | +1.9, +1.2, -0.1% | |
| same (NIST-JANAF) | +0.5, -0.8, -2.2% | +2.2, +1.3, -0.1% | +1.6, +0.5, -0.9% | |
| msd rise 100 to 300K / measured | 0.99 | 1.04 | 1.39 | Nuss et al. 2010 |

(Phonon energies from the entropy: the mean change of the phonon energies
of the curve that would give the measured entropy, less gamma T.)

![Heat capacity and entropy](results/plots/thermo.svg)

The curve of the file fits the heat capacity from 30 to 140K and the
entropy at 100 and 200K within about 1%. At room temperature the entropy
implies phonons 1.4% (NBS Monograph 21) to 2.2% (NIST-JANAF) softer than
the file: the two entropies differ by 0.5% at 298K (0.2 J/(K mol)), and
their Cp by 1.5% at 100K. The curve scaled by 0.978 matches the entropy of
NIST-JANAF at 298K only. Its heat capacity is 1 to 5% above the measured
one at 30 to 100K (against NBS Monograph 21, 1.1% at 100K against
NIST-JANAF), which a harmonic Cv can not be, and its msd rises 4% faster
than the measured one from 100 to 300K. So the heat capacity does not
support the scaling: it would fit only the entropy of NIST-JANAF at room
temperature, while the measured msd gap is an offset. One VDOS can not fit
both ends exactly: the file is right at 30 to 200K and about 1.4 to 2.2%
too stiff at 298K.

Below 30K all curves are far above the measured heat capacity: against
Cetas et al. 6 to 11% at 20 to 25K, 11 to 30% at 12 to 20K and 30 to
186% at 1 to 12K for the file. This comes from the E^2 extension below
the first point of the curve (5.55 meV): its Debye temperature at 0K is
228K, against 325.4(3.5)K (Cetas et al.), 300K (NBS Monograph 21) and
328K (from elastic constants). This part holds 2.3% of the modes but 23% of the msd
at 293K (modes weighted by coth(E/2kT)/E), so it matters for cross sections
too. The header of the file states this problem. Own DFPT, with its
imaginary modes left out, is worse (139K).

### Dispersion

Own DFPT against Table 1 of Almqvist and Stedman 1971 (80K), each measured
frequency against the nearest mode of the DFPT at its q (force constants
from the dynamical matrices of `output/dfpt_dyn.tar.xz`, q2r.x and
phonopy), (measured - DFPT)/measured (`results/plots/dispersion.svg`):

| branch | points | rms | mean |
| --- | --- | --- | --- |
| T1, T1' lower (qx) | 13 | 7.6% | +6.3% |
| T1, T1' upper (qx) | 14 | 6.1% | +4.8% |
| T2 (qx) | 13 | 8.9% | +7.3% |
| T3 (qx) | 14 | 22.2% | +18.5% |
| T4, T4' lower (qx) | 14 | 4.2% | -0.3% |
| T4, T4' upper (qx) | 13 | 5.4% | +3.4% |
| S1, S1' lower (qx, qz=1) | 7 | 62.1% | -47.2% |
| S1, S1' middle (qx, qz=1) | 3 | 5.1% | +5.1% |
| S1, S1' upper (qx, qz=1) | 6 | 8.4% | +7.5% |
| Sigma1 lower (qy) | 10 | 4.2% | +1.2% |
| Sigma1 upper (qy) | 11 | 8.1% | +7.2% |
| Sigma3 lower (qy) | 10 | 22.0% | +15.0% |
| Sigma3 upper (qy) | 11 | 12.1% | -1.2% |
| Sigma4 lower (qy) | 9 | 4.0% | +3.0% |
| Sigma4 upper (qy) | 9 | 7.3% | +3.6% |
| R1+R3 lower (qy, qz=1) | 4 | 18.2% | -6.7% |
| R1+R3 upper (qy, qz=1) | 4 | 9.5% | +8.3% |
| Delta1 (qz) | 8 | 26.3% | -5.7% |
| Delta2 (qz) | 9 | 11.5% | +1.9% |
| Delta5 (qz) | 9 | 6.9% | +0.4% |
| Delta6 (qz) | 8 | 46.3% | -33.1% |
| U1, U2, P3, P1+P3 (qz=0.5) | 4 | 0.3 to 25.7% | |
| all | 203 | 18.9% | +1.1% |

In the plane qz=0 the branches of the DFPT are up to 7% too low on
average (means -1.2 to +7.3%), and the lowest transverse branches T3 and
Sigma3 lower 15 to 19% too low. On the plane qz=1 (A-H-L) the lowest
branch is imaginary (down to -1.27 THz at the points of Table 1), where
the lowest measured S and R branches lie at 1.9 to 2.5 THz. Part of the softness in the plane qz=0 is the
cell: the DFPT uses the cell of Wyckoff (near 300K), c 1.4% longer than at
80K. The measured dispersion confirms that the DFPT is not usable. No
force constant model fitted to these data is published, and `ncdataprep.bvk`
has no hcp lattices, so no candidate VDOS is built from them. The lowest
measured frequencies, 0.59 THz (T3 at qx=0.1) and 0.74 THz (Delta6 at
qz=0.3), lie well below 5.55 meV (1.34 THz), where the curve of the file
starts.

## Own DFPT calculation

`scripts/dft.py`: Quantum ESPRESSO, PBE, SG15 pseudopotential (80 Ry),
Marzari-Vanderbilt smearing 0.02 Ry, 12x12x7 k-points, 6x6x4 q-grid (21
irreducible q-points), at the measured cell (a=2.6648, c=4.9467 Aa), as
PBE does not reproduce c/a of Zn. The dynamical matrices and inputs are
kept in `output/dfpt_dyn.tar.xz`, so the analysis can be redone without
rerunning DFPT.

- Cost: the SCF takes minutes, the q-points from 4 minutes to 2 hours
  each (most at qz=c*/2), in all about 16 hours of wall time on 4 cores.
  The run was resumed twice (`recover`).
- Result: at the zone boundary plane qz=c*/2 the lowest mode is imaginary
  for 5 of the 7 in-plane q-points (-23 to -42 cm^-1, i.e. -3 to -5 meV,
  doubly degenerate), so the instability is in the calculation, not in
  the interpolation. Phonopy then finds 3348 imaginary modes on its mesh
  (lowest -1.18 THz), and the curves of the remaining modes give msd
  0.0208 Aa^2 at 293K (30% above the measured values) and U33=0.053 Aa^2
  (twice the measured 0.026). NCrystal, with this VDOS and uij shape,
  gives at 300K U33 75% above and U11 25% below Nuss et al. (phonopy U11
  0.0093 Aa^2 at 293K, 14% below).

![VDOS](results/plots/vdos.svg)

## Open issues

- The decision on the VDOS (question in `open.json`): keep the curve of
  NCrystal 4.4.6 (with the measured uij shape, unparked), or scale it.
  The heat capacity and the msd rise speak against scaling by 0.978.
- The E^2 extension below 5.55 meV is too soft (heat capacity 6 to 186%
  above Cetas et al. 1969 at 1 to 25K). Stated in the header. A better low energy part
  needs measured dispersion or a stable calculation.
- Materials Project mp-79 phonons (pheasy, no imaginary modes, msd 3%
  below the file at 293K according to the triage) are not yet compared:
  fetching them needs the Materials Project key.
- Own DFPT, possible causes of the instability, not yet tested: the
  measured cell is not in equilibrium for PBE (the stress may drive the
  instability), too coarse k-points or too much smearing for the Fermi
  surface of Zn, or the pseudopotential. Testing them needs several more
  runs of this size.
- Measured data to judge further candidate curves: the U11, U33, heat
  capacities and entropies (msd.svg, thermo.svg), and the phonon dispersion
  at 80K of Almqvist and Stedman 1971 (dispersion.svg, compared with own
  DFPT only, as the curve of the file has no dispersion). A Born-von Karman
  fit to that table would give a candidate with the measured low energy
  part, but needs an hcp model in `ncdataprep.bvk`.
- Neutron U11, U33 (Merisalo and Larsen, not read) would check
  the X-ray values, in particular the low-temperature offset.
- Not reviewed yet: the header otherwise (title, phase range, the
  Landolt-Boernstein reference), EXFOR comparison in detail.

## Validation

Total cross sections of the file of NCrystal 4.4.6, of `results/` (uij)
and of our DFPT
against EXFOR data:

![Cross sections](results/plots/xs.svg)

## References

- J. Nuss, U. Wedig, A. Kirfel, M. Jansen, Z. Anorg. Allg. Chem. 636, 309
  (2010), https://doi.org/10.1002/zaac.200900460
- E. F. Skelton, J. L. Katz, Phys. Rev. 171, 801 (1968),
  https://doi.org/10.1103/PhysRev.171.801
- V. F. Sears, S. A. Shelley, Acta Cryst. A 47, 441 (1991),
  https://doi.org/10.1107/S0108767391002970
- R. J. Corruccini, J. J. Gniewek, NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21
- H. M. Ledbetter, J. Phys. Chem. Ref. Data 6, 1181 (1977),
  https://doi.org/10.1063/1.555564
- T. C. Cetas, J. C. Holste, C. A. Swenson, Phys. Rev. 182, 679 (1969),
  https://doi.org/10.1103/PhysRev.182.679
- L. Almqvist, R. Stedman, J. Phys. F 1, 785 (1971),
  https://doi.org/10.1088/0305-4608/1/6/312
