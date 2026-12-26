# Zn_sg194

## Summary

Parked (no usable new VDOS). The file of NCrystal has a VDOS digitised
from Landolt-Boernstein (msd 0.0150 Aa^2 at 293K) and no uij. The
measured U11, U33 of Nuss et al. 2010 (single-crystal X-ray, 40-500K)
and Skelton and Katz 1968 (300K) now give:

- **uij added** in `results/Zn_sg194.ncmat`: the shape measured at 300K by
  Nuss et al. (U11=0.0110, U33=0.0269 Aa^2, U33/U11=2.45), with the VDOS
  of the file kept (anisotropy 0.98). Bragg cross sections change by
  1.3% on average (old file against new, 0.5-7 Aa, 293.15K). Not
  delivered while parked.
- **The VDOS of the file is about 6% low in msd** at 293-300K (5-8%
  below the three measurements), consistent with the entropy of
  NIST-JANAF (phonon energies 3.0% too high at 298K).
- Our DFPT (unstable, see below) gives U33 1.75-2 times the measured
  value, and U11 14-25% too small: not proposed. Its curves and uij are in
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
- NIST-JANAF table Zn-001: Cp and S, compared.
- EXFOR: total cross sections (see the plot below).

## Structure

The cell of Wyckoff (a=2.6648, c=4.9467 Aa, no temperature given) lies
between the 300K values of Nuss et al. (a=2.6636, c=4.9457 Aa) and their
350K values: a matches about 343K, c 303K (second series, interpolated).
It is kept.

Zn is strongly anisotropic: measured U33/U11 is 1.6 at 40K and 2.4-2.6
from 240 to 500K (Skelton: 2.31 at 300K, neutron values of Merisalo and
Larsen quoted by Nuss et al.: 2.25-2.55 at 295K). The file now has the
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
anharmonic softening. The entropy of NIST-JANAF says the same: phonon
energies of the file +0.2% at 100K, -3.0% at 298K, -4.8% at 400K and
-9.2% at 600K against those implied by the measured entropy. These leave
the electronic entropy in (gamma 1.56e-4 cal/(K^2 mol), Garland and
Silverman 1961, https://doi.org/10.1063/1.1731674): without it they are
+0.7%, -2.2%, -3.7% and -7.4%.

![Heat capacity and entropy](results/plots/thermo.svg)

The file could be made to match the msd at 293K by scaling its energies
by about 0.978 (as the entropy without its electronic part suggests,
giving msd 0.0157 Aa^2 at 293K): a possible proposal, not made
while the material is parked.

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

- Possible causes, not yet tested: the measured cell is not in
  equilibrium for PBE (the stress may drive the instability), too coarse
  k-points or too much smearing for the Fermi surface of Zn, or the
  pseudopotential. Testing them needs several more runs of this size.
- Measured data to judge any new curves: the U11, U33 and entropies
  above (msd.svg, thermo.svg), and the phonon dispersion (inelastic
  neutron scattering, not yet compared).
- Neutron U11, U33 (Merisalo and Larsen, open.json) would check
  the X-ray values, in particular the low-temperature offset.
- Not reviewed yet: the header otherwise (title, phase range, the
  Landolt-Boernstein reference), EXFOR comparison in detail.

## Validation

Total cross sections of the old file, the new one (uij) and of our DFPT
against EXFOR data:

![Cross sections](results/plots/xs.svg)

## References

- J. Nuss, U. Wedig, A. Kirfel, M. Jansen, Z. Anorg. Allg. Chem. 636, 309
  (2010), https://doi.org/10.1002/zaac.200900460
- E. F. Skelton, J. L. Katz, Phys. Rev. 171, 801 (1968),
  https://doi.org/10.1103/PhysRev.171.801
- V. F. Sears, S. A. Shelley, Acta Cryst. A 47, 441 (1991),
  https://doi.org/10.1107/S0108767391002970
