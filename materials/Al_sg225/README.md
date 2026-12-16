# Al_sg225

## Summary

- **VDOS curve kept** (digitised from a figure of Togo and Tanaka 2015).
  A new VDOS calculated here (`scripts/dft.py`, DFPT in Quantum ESPRESSO)
  agrees closely: msd at 293K 0.01011 instead of 0.00981 Aa^2 (+3%),
  Debye temperature 406 instead of 412K, and both give the same heat
  capacities and cross sections. The header now says so. The DFPT curve
  is delivered as validation data (`output/Al_sg225.ncmat` is the file it
  would have given).
- msd against measurements: the measured B of Butt et al. 1988 at 293K
  (msd 0.01089(13) Aa^2) is 11% above the file and 8% above the DFPT
  curve. The force constants fitted by Kresch et al. 2008 to the phonons
  measured at 300K give 0.0107 Aa^2 (-2%). Both curves are harmonic
  phonons at the cell of low temperatures, so they miss the softening to
  room temperature (mean phonon energy -3.6% from 10 to 300K, Kresch et
  al.).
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

## Mean squared displacement

The msd of the file and of the DFPT curve, against:

- the force constants of Kresch et al. 2008 (Table II), Born-von Karman
  models fitted to the phonon DOS measured at 10, 150, 300, 525 and 775K
  (eight shells up to 300K, three above), used here to calculate a VDOS
  (`scripts/bvk.py`: 64^3 q points with a 4 times finer mesh near q=0).
  The 10K set gives X at 23.8 and 39.1 meV, L at 17.4 and 40.2 meV, and
  a mean energy of 25.63 meV (file 25.76, DFPT 25.83).
- the model of Sears and Shelley 1991 (fitted to the VDOS of Gilat and
  Nicklow 1966, their ref. h).
- B=0.86(1) Aa^2 at 293K, recommended by Butt et al. 1988 from
  measurements.

![msd](results/plots/msd.svg)

| msd [Aa^2] | 293.15K |
| --- | --- |
| file | 0.00981 |
| own DFPT | 0.01011 |
| Kresch et al. 10K set | 0.01074 |
| Kresch et al. 150K set | 0.01010 |
| Kresch et al. 300K set | 0.01070 |
| Sears and Shelley | 0.01019 |
| Butt et al. (measured) | 0.01089(13) |

The three low temperature sets of Kresch et al. bracket the two curves
(0.0101 to 0.0107): a model fitted to a DOS is not unique at low energies,
and below 8 meV their DOS is not measured (an E^2 form replaced the
elastic peak). The 525 and 775K sets (three shells) give 0.0238 and
0.0384 Aa^2 at their temperatures, 40% and 55% above the file, far more
than their mean energy shifts (-7% and -10%): their low energy part is
not reliable.

Butt et al. favour a 6 to 11% larger msd at 293K than the curves. The
softening measured by Kresch et al. (mean energy -3.6% from 10 to 300K,
Table I) accounts for about 7% of it. The phonon entropies of Kresch et
al. (Table I) imply energies 2.1%, 5.4%, 8.5% and 9.8% below those of the
file at 150, 300, 525 and 775K. Their own fitted models miss these
entropies by -0.07 to +0.10 kB/atom (1 to 2% in energies), and the
resolution broadening raises them by up to 0.03 kB/atom, so these shifts
are uncertain by about 2%.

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

## Open issues

- The file and the DFPT curve have a msd at 293K 8 to 11% below the
  measured one (Butt et al. 1988). A curve for room temperature (e.g.
  from the 300K force constants of Kresch et al. 2008, msd 0.0107 Aa^2)
  would fit it: a decision for the maintainer. Stedman and Nilsson 1966
  (Phys. Rev. 145, 492) measured the dispersion at 80 and 300K, but give
  it only in figures (shifts from 80 to 300K mostly 0.3 to 0.7 meV, p. 498). The
  force constants of Gilat and Nicklow 1966 were not read.
