# Al_sg225

## Summary

- **VDOS curve kept** (digitised from a figure of Togo and Tanaka 2015).
  A new VDOS calculated here (`scripts/dft.py`, DFPT in Quantum ESPRESSO)
  agrees closely: msd at 293K 0.01011 instead of 0.00981 Aa^2 (+3%),
  Debye temperature 406 instead of 412K, and both give the same heat
  capacities and cross sections. The header now says so. The DFPT curve
  is delivered as validation data (`output/Al_sg225.ncmat` is the file it
  would have given).
- Header: "Structure converted from" (no tool name), mp-134 added to the
  compatible structures (a=4.0389 Aa, -0.3%). Structure unchanged.
- No uij: the site is cubic (m-3m), so displacements are isotropic.

## Structure

The cited COD entries have a=4.04958 (9008460, Wyckoff 1963), 4.04961
(9012002), 4.046 (9011602) and 4.0413 Aa (9012428). The header and cell
are kept.

## VDOS

`scripts/dft.py`: QE 7.6 (conda-forge), PBE, SG15 ONCV pseudopotential at
80 Ry (pressure converged to 0.2 kbar against 100 Ry), Methfessel-Paxton
smearing 0.02 Ry, 16x16x16 k-points, DFPT on an 8x8x8 q-grid, force
constants interpolated with phonopy (acoustic sum rule imposed). The
relaxed cell (a=4.0433 Aa) is used for the phonons, the file keeps the
experimental cell. No imaginary modes.

The element VDOS uses a dense symmetry-reduced mesh (141^3): on the 35^3
mesh used for the per-axis analysis, the region below a few meV is too
sparse and gave a 3% too large msd in NCrystal (which extrapolates as E^2
below the first point, here 2 meV).

![VDOS](results/plots/vdos.svg)

## Validation

Heat capacity: Cv of both curves against Cp of NIST-JANAF (Al-001). They
are 2% and 4% low at 100 and 200K. Above, the difference is mostly Cp-Cv and
anharmonicity, which the harmonic VDOS does not contain:

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections (EXFOR): Palevsky et al. 1955 below the Bragg cut-off
at 100, 300 and 800K, and Zhitarev 1981 at 295K (13 to 21 Aa). The two
files agree with the data at 100 and 300K. At 800K both are about 10% low
(anharmonicity and thermal expansion are not modelled):

![Cold neutrons](results/plots/xs_cold.svg)

Polycrystal (Brown and Bollinger 1958, Havens 1952, Bally 1962, Malik
1970), single crystal with Bragg scattering off (Grabcev et al. 1979) and
ultracold neutrons (Steyerl and Vonach 1972, at 33, 95.5 and 298K). The
polycrystal Bragg peaks of the data are higher than those of the model near
2 and 4 Aa, as expected from texture. Beyond the Bragg cut-off, Bally 1962
(shot aluminium) is 25% above the model and the other data, so it is not
in the validation plots of ncrystal-datalib:

![Cross sections](results/plots/xs.svg)

EXFOR was searched with `ncdataprep exfor '13-AL-(0|27)\(N,TOT\)' --emax 1`
(EXFOR of 2026-09-08): the other hits are single points, resonance
parameters or data above 1 eV.

The stdlib file and the DFPT one give the same cross sections within the line width
in all of these.
