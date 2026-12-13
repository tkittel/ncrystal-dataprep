# Zn_sg194

## Summary

Parked. The file of NCrystal has a VDOS digitised from Landolt-Boernstein
(msd 0.0150 Aa^2 at 293K). Our own phonon calculation (DFPT, about 16
hours of wall time on 4 cores) is unstable, so it gives no usable curves.
Nothing is delivered.

## Own DFPT calculation

`scripts/dft.py`: Quantum ESPRESSO, PBE, SG15 pseudopotential (80 Ry),
Methfessel-Paxton smearing 0.02 Ry, 12x12x7 k-points, 6x6x4 q-grid (21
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
  0.0208 Aa^2 at 293K and U33=0.053 Aa^2, much too large.

## Open issues

- Possible causes, not yet tested: the measured cell is not in
  equilibrium for PBE (the stress may drive the instability), too coarse
  k-points or too much smearing for the Fermi surface of Zn, or the
  pseudopotential. Testing them needs several more runs of this size.
- Measured data to judge any new curves: Zn phonon dispersion (inelastic
  neutron scattering), uij from diffraction, and the heat capacity of
  NIST-JANAF (`input/janaf_Zn-001.txt`).
