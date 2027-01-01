# Polyethylene_CH2: the GDOS of Ramic et al. 2018 against the VDOS curves

Data: `ramic2018_fig3.csv`, the generalised DOS (GDOS) of HDPE measured on
ARCS at 5 and 295 K, Fig. 3 of K. Ramic et al., Ann. Nucl. Energy 120
(2018) 778, https://doi.org/10.1016/j.anucene.2018.06.029, digitised by a
script (figure only, no table).

Weighting: the GDOS of Eq. 14 (p. 780) is the incoherent scattering
divided by Q^2/M, exp(-<u^2>Q^2) and the Bose factor, so each element
counts with fraction x sigma/M: H 2/3 x 81.4 = 54.2, C 1/3 x 0.462 = 0.154
barn/amu (NCrystal element data). C is 0.28% of it: the GDOS is the partial
VDOS of H. Multiphonon scattering is not removed (only data with
<u^2>Q^2 < 1 kept, p. 780), and the four incident energies are joined by
the areas of their overlaps, which the authors say does not keep the
ratios of the peak areas (p. 781). Resolution 1 to 5% of the energy
(p. 780). So the peak positions are a test, the distribution of weight
much less.

Curve: the VDOS of Polyethylene_CH2.ncmat of NCrystal 4.4.6, weighted as
above, broadened by a Gaussian of FWHM 3% of E (1 or 5% move the peaks by less than 1 meV, except where
neighbouring peaks merge), scaled to the area of the 5 K curve from 0.2 to
465.4 meV (where the 5 K line ends).

| 5 K | measured | NCrystal 4.4.6 |
| --- | --- | --- |
| lattice modes [meV] | 24.6 | 23.0 |
| longitudinal acoustic | 65.4 | 63.2 |
| CH2 rocking | 91.0 | 90.8 |
| C-C stretching | 131.1 | 130.0 |
| CH2 twisting and wagging | 161.1 | 162.2 |
| CH2 scissoring | 181.2 | 183.8 |
| C-H stretching | 360.1 | 364.5 |
| area below 10 / 20 / 40 meV | 0.2 / 1.1 / 3.1% | 0.4 / 4.5 / 8.2% |
| mean energy [meV] | 258 | 204 |
| rms difference (of the measured peak), 3% (1 to 5%) | | 35% (31 to 42%) |

The band maxima are those of each range. The measured peaks at 40.3 and 195.9 meV have no
clear counterpart. The peaks of NCrystal 4.4.6 are within 2.6 meV (up to
200 meV) and 4.4 meV (C-H stretching, 1.2%) of the measured ones. The
measured mean energy is 26% higher, from the multiphonon continuum from
200 to 500 meV, and the measured weight below 40 meV is less than half of
that of the curve. The weights do not test the
curves for the reasons above, but the measurement gives no sign of more
weight at low energies than the file has. At 295 K the curve is smooth
(peaks at 23.9, 64.1, 132.0, 163.9 and 368.6 meV), as multiphonon and
quasielastic scattering grow (p. 781).
