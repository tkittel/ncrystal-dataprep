# Y_sg194

Proposed: a new VDOS, from the force constants that Sinha et al. 1970
fitted to the dispersion they measured at 295K (`output/Y_sg194.ncmat`),
the model behind the curve of the file. Neither it nor the curve of the
file passes the heat capacity check (Cv above the measured Cp from 10 to
30K, see Dynamics). Until the maintainer decides,
`results/Y_sg194.ncmat` keeps the data lines of NCrystal 4.4.6 with a new
header.

## Summary

Changes of `results/Y_sg194.ncmat` against Y_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges. The
proposed `output/Y_sg194.ncmat` has the same structure and header, with
the VDOS of the Born-von Karman model of Sinha et al. 1970 and its
numbers in place of the curve of Landolt-Boernstein (see Dynamics:
Born-von Karman model of Sinha et al. 1970).

- Title with formula, lattice system and space group, phase range 0 to
  1751K (alpha-beta transition, Arblaster 2013).
- Structure credited to the measurement, Spedding, Daane and Herrmann
  1956 (COD 9010984). 4.4.6 cited the Wyckoff entry twice (AMCSD 0011199
  and COD 9008521, a duplicate of 9010984). Compatible: COD 9008521 and
  mp-112.
- VDOS: the Y section of Landolt-Boernstein III/13A (pp. 167-169, DOI
  10.1007/10201666_50).
- Notes with numbers: msd at 295K against Gopi Krishna and Sirdeshmukh
  1998, the heat capacity against the evaluation of Arblaster 2013 and
  against Jennings et al. 1960, and the Debye temperature at 0K against
  Tsang et al. 1985 (a known fault: too many low energy phonons), and why
  the site is isotropic. Lines within 80
  characters.

## Review

Triage found no physics problem, checked here:

- Cell and density (4.4721 g/cm3) of Spedding et al. 1956. mp-112 same
  pattern.
- msd: Gopi Krishna and Sirdeshmukh 1998, Table 1, recommend B_a 0.83(2),
  B_c 0.80(3), mean 0.82(2) Aa^2 at 295(3)K (Gopikrishna et al. 1986,
  corrected for thermal diffuse scattering). File 0.883 (+7.7%, 3.2 sd).
  Sears and Shelley 1991 model of the same dispersion data (Sinha et al.
  1970) 0.855. The heat capacity (below) shows the same: the curve is too
  soft at low energies.
- Anisotropy, left open by the triage: the measured B_c/B_a is 0.96
  (U11 larger, anisotropy 0.04). The model of Sinha et al. 1970 (below)
  gives the opposite: U33/U11 = 1.06 at 295K (anisotropy 0.059, above
  `matutils.ANISO_THRESHOLD`, 0.05), from its eigenvectors on a 36^3 mesh
  (`model_uij` in `scripts/plots.py`). With
  the two in disagreement on the sign, and the ML potential values of the
  triage spread from 0.02 to 0.25, the site is taken as isotropic. The
  measured shape changes cross sections by under 0.05%. No uij.

## Dynamics: heat capacity

Curves: the VDOS of the file (Landolt-Boernstein) and the proposed one
from the model of Sinha et al. 1970 (next section). The Materials Project
has no phonons of Y. Measured heat capacity:

- Jennings, Miller and Spedding 1960, Table I: smoothed Cp and entropy of
  yttrium from 15 to 340K (measured points not printed, deposited with the
  Library of Congress), extrapolated below about 13K. Sample corrected for
  0.44% Ta and 0.97% oxyfluoride (net 0 to 0.6% of Cp, correct to 10 to
  15% of the correction), up to 0.5% of Dy, Gd, Ca, Mg and Cr not
  corrected. Stated error at most about 0.3% above 30K, precision 0.3% at
  20K and 2% at 15K, entropy at room temperature within 0.25 J/(K mol).
  Their gamma (8.5 mJ/(K^2 mol)) and Debye temperature (213.7K) are fitted
  near room temperature, not measured at low temperatures: not used. The
  printed -(F-H0)/T at 200 and 300K do not match S - (H-H0)/T (suspected
  misprints, columns not used).
- Tsang, Gschneidner, Schmidt and Thome 1985, Table VII (electrotransport
  purified, 1 to 20K): gamma = 7.878(4) mJ/(K^2 mol), Debye temperature at
  0K 244.4(5)K (the neutron value they list, their ref. 29, is 245K). p.
  242: gamma is enhanced by 1 + lambda = 1.74 (spin fluctuations 0.44,
  phonons 0.30).
- Arblaster 2013, Table 20 (pp. 349-350): selected Cp, H - H0, S and
  -(G - H0)/T from 5 to 298.15K, an evaluation based on Tsang et al. 1985
  and Berezovskii et al. 1989 (8 to 296K), chosen for the very high purity
  and precision of their samples (p. 342), with gamma = 7.851 mJ/(K^2 mol)
  and the Debye temperature at 0K 244.1K (Tsang et al. revised, Table 12).
  Arblaster finds Jennings et al. up to 2% below above 20K and 1% above
  near room temperature, and Cetas et al. 11% above at first, then 2%
  below from 20K (pp. 342-343). Checked here: Jennings et al. are 1.4 to
  2.3% below from 40 to 100K and 0.9% above at 298K, Cetas et al. within
  1.4% from 5 to 20K and 2.0% below at 25K. Table 20 is consistent: S -
  (H - H0)/T matches the printed -(G - H0)/T within the rounding of H.
  The measurements of Berezovskii et al. are not held.
- Cetas, Holste and Swenson 1969, Tables VII and VIII (p. 684): smoothed
  Cp from 1 to 26K of a 99.5% sample with magnetic impurities, for two
  analyses of an impurity anomaly below 10K: the first gives a1 = 8.748
  mJ/(K^2 mol) and a Debye temperature at 0K of 276(3)K, the second forces
  the 256K of elastic constants (a1 = 8.180). Below 4K the values are
  extrapolations. The analyses differ by up to 6.7% below 10K and agree
  from 10K. Stated accuracy about 0.5%. Here each analysis is taken less
  its own a1 T, as for the Debye temperatures of Table VIII (which this
  reproduces).

As for Sc_sg194, the enhancement need not hold above the 20K of the fit,
so above 20K the electronic part is taken between gamma T and gamma
T/1.74 (`scripts/plots.py`). At 100K they differ by 1.7% of Cp - gamma T,
at 300K by 4.2%. Cp - Cv is not taken out (no thermal expansion and bulk
modulus of Y held): it would lower the measured lattice part, so it only
adds to an excess of Cv. Cv of the curve against each set (mean of Cv/(Cp
- electronic) - 1 over the rows in each range, lower limit included: the
rows of Arblaster from 5 to 20K are at 5, 10 and 15K) and entropy:

| set, electronic part | 1-5K | 5-10K | 10-15K | 15-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-340K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Arblaster 2013, gamma T | | +16.4% | +19.5% | +17.6% | +6.9% | +2.2% | +0.5% | +0.4% | +1.1% | +15.3% | +3.8% | +1.7% | +1.1% |
| Arblaster 2013, gamma T/1.74 (from 20K) | | | | | +3.6% | +0.6% | -1.0% | -1.7% | -2.4% | +1.9% | +1.0% | -0.2% | -1.3% |
| Jennings 1960, gamma T | | | | +14.0% | +9.3% | +3.8% | +2.6% | +1.4% | +0.7% | +9.1% | +4.2% | +3.1% | +1.9% |
| Jennings 1960, gamma T/1.74 (from 20K) | | | | | +5.3% | +2.1% | +1.1% | -0.8% | -3.0% | -3.0% | +1.4% | +1.1% | -0.5% |
| Cetas 1969, first analysis, a1 T | +61.6% | +38.6% | +26.0% | +16.8% | +9.2% | | | | | | | | |
| Cetas 1969, second analysis, a1 T | +32.9% | +26.5% | +22.7% | +15.6% | +8.7% | | | | | | | | |

![Heat capacity and entropy](results/plots/heatcapacity.svg)

Debye temperatures (K) from Cv:

| T [K] | 0 | 5 | 10 | 15 | 20 | 30 | 40 | 60 | 100 |
|---|---|---|---|---|---|---|---|---|---|
| Cp - gamma T (Arblaster) | 244.4(5) (Tsang) | 244 | 233 | 216 | 206 | 204 | 206 | 207 | 210 |
| Cp - gamma T/1.74 (Arblaster) | | | | | 204 | 202 | 204 | 204 | 201 |
| Cp - gamma T (Jennings) | | | | 214 | 206 | 205 | 208 | 212 | 217 |
| Cp - gamma T/1.74 (Jennings) | | | | | 204 | 203 | 206 | 209 | 209 |
| curve | 232 | 232 | 220 | 204 | 200 | 201 | 203 | 206 | 208 |

The first analysis of Cetas et al. gives 276(3)K at 0K and 264.7K at 5K,
the second 256K and 252.6K (Table VIII), far above Tsang et al. and
Arblaster: below 10K their lattice part depends on the impurity anomaly
removed. From 10 to 26K the two agree and lie within 2% of Arblaster.

- From 0 to 30K the curve is too soft: its Debye temperature at 0K (232K,
  from the E^2 law below the first point of the curve) is 5% below that of
  Tsang et al. (Cv 17% too high in the T^3 limit), and its Cv is above Cp
  - gamma T of Arblaster by 16 to 20% at 5 to 15K and 9.3% at 20K (6.9%
  from 20 to 30K, 3.6% with the smaller electronic part), beyond the
  uncertainty of the sets, which agree within about 2% there. A harmonic
  Cv can not exceed Cp: the curve has too many phonons below about 5 meV.
- From 30 to 60K it is 2.2% above Cp - gamma T of Arblaster (0.6% with
  gamma T/1.74), 3.8% above Jennings et al. (2.1%): Jennings et al., whose
  sample held 0.44% Ta, 0.97% oxyfluoride and up to 0.5% other metals, are
  1.4 to 2.3% below Arblaster from 40 to 100K.
- From 60 to 298K it lies between the two limits of the electronic part
  against Arblaster (+0.3 to +1.7% and -0.6 to -2.5%), as does the
  entropy at 298K (+1.1% and -1.3%, S(298.15K) = 44.826 J/(K mol) of
  Arblaster, 44.48(25) of Jennings et al.).
- The msd at 295K, 7.7% above the X-ray value of Gopi Krishna and
  Sirdeshmukh (3.2 standard deviations), points the same way.

Arblaster 2013 confirms the fault below 30K, and shows the curve right
within the uncertainty of the electronic part above 60K.

## Dynamics: Born-von Karman model of Sinha et al. 1970

S. K. Sinha, T. O. Brun, L. D. Muhlestein and J. Sakurai, Phys. Rev. B 1
(1970) 2430, measured the phonons of a Y single crystal (about 4 cm3) at
295K by inelastic neutron scattering (Table I, p. 2434, 91 frequencies in
THz) and fitted a sixth-neighbour modified axially symmetric (MAS) model
to their Fourier coefficients, the elastic constants and the M point
frequencies (Table III, p. 2436, dyn/cm, in GTF and MAS notation). The
model is complete. Landolt-Boernstein (Fig. 2 Y) calculates its frequency
spectrum from this model, and the curve of the file is that spectrum.

`scripts/bvkmodel.py` builds it with `bvk.hcp_mas` for the cell of the
file and the natural mass, and writes its VDOS on a 96^3 mesh. The MAS
constants of the Appendix (pp. 2440-2441) give K and C_B of the form of
`bvk.hcp_mas`: for like atoms (2nd, 4th, 6th neighbours) alpha, beta_x,
beta_z are K, C_Bx, C_Bz (alpha4 + beta4z the K of the 4th), for unlike
atoms delta multiplies 12 x_i x_j / a^2, so K = delta (4 + 3 g^2), delta
(16 + 3 g^2), delta (28 + 3 g^2) for the 1st, 3rd and 5th (g = c/a), and
eps_x, eps_z are C_Bx, C_Bz. The tensors so built give back all 17 GTF
constants of Table III within their rounding (G1 11519.8 against 11518.7,
the others within 0.1 dyn/cm).

Against Table I (`plots/dispersion.svg`): rms 3.3%, mean +0.1%. Per
branch: Delta1(LA) 2.5, Delta2(LO) 1.5, Delta5(TA) 6.9, Delta6(TO) 2.8,
Sigma1(LA) 4.6, Sigma1(LO) 1.2, Sigma3(TAperp) 6.8, Sigma3(TOperp) 1.0,
Sigma4(TApar) 7.9 (mean -5.6), Sigma4(TOpar) 2.4, T3(TAperp) 2.2,
T2(TOperp) 2.5%. The paper says the TA branches along Gamma-M fit worst.

![Dispersion](results/plots/dispersion.svg)

The curve of the file starts at 4.2 meV, and NCrystal puts an E^2 law
through its first point below. Above 5 meV the two curves agree within
1.3% of the peak (mean |difference|, `plots/vdos.svg`), and the fraction
of modes below 5 meV is 0.0155 in the file and 0.0142 in the model. Cv
against Arblaster 2013 and Jennings et al. 1960, as in the table above:

| curve, set, electronic part | 5-10K | 10-15K | 15-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-340K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| file, Arblaster, gamma T | +16.4% | +19.5% | +17.6% | +6.9% | +2.2% | +0.5% | +0.4% | +1.1% | +15.3% | +3.8% | +1.7% | +1.1% |
| proposed, Arblaster, gamma T | +0.8% | +10.5% | +13.2% | +5.1% | +1.8% | +0.4% | +0.4% | +1.1% | +10.6% | +2.8% | +1.3% | +0.9% |
| proposed, Arblaster, gamma T/1.74 | | | | +1.8% | +0.2% | -1.1% | -1.8% | -2.4% | -2.3% | +0.1% | -0.6% | -1.4% |
| proposed, Jennings, gamma T | | | +9.7% | +7.1% | +3.3% | +2.5% | +1.3% | +0.7% | +4.6% | +3.2% | +2.7% | +1.7% |
| proposed, Cetas first, a1 T | +23.1% | +18.7% | +13.3% | +7.5% | | | | | | | | |
| proposed, Cetas second, a1 T | +12.4% | +15.6% | +12.1% | +6.9% | | | | | | | | |

Debye temperatures from Cv of the proposed curve at 0, 5, 10, 15, 20, 30,
40, 60, 100K: 246, 243, 226, 207, 201, 202, 204, 206, 208K (file 232,
232, 220, 204, 200, 201, 203, 206, 208K, Arblaster less gamma T 244.4(5)
(Tsang), 244, 233, 216, 206, 204, 206, 207, 210K).

- The model brings the Debye temperature at 0K to 246K (244.4(5)K
  measured), but that value is set by the elastic constants at room
  temperature that the model is fitted to (Smith and Gjevre 1960, Sinha et
  al. p. 2432), so it is no independent test: the Debye temperature at 0K
  of elastic constants used by Cetas et al. is 256K. Cv at 5K is +0.8%
  instead of +16.4%, and the excess at 10 and 15K is lower (10.5 and 13.2%
  instead of 19.5 and 17.6%). It is still above Cp - gamma T from 10 to
  30K, which a harmonic Cv can not be. The measured dispersion does not
  show why: at 10 and 15K Cv comes from modes of 2 to 10 meV (10 to 90% of
  Cv, median 4.4 and 7.0 meV), and there the model is below some measured
  TA points (Sigma4 TA(par) 12.6% at 8.40 meV, xi=0.3, Delta5 TA 7.6 and
  9.6% at 6.9 and 7.4 meV) and above others (Delta5 TA 4 to 5% at 3.9 and
  4.3 meV). Phonons measured at 295K may also stiffen on cooling, as the
  elastic constants do.
- B at 295K 0.860 Aa^2, 4.9% (2.0 sd) above the X-ray value of Gopi
  Krishna and Sirdeshmukh 0.82(2) (file 0.883, +7.7%, 3.2 sd). Sears and
  Shelley 1991 (fitted to the spectrum of the same model) 0.855.
- Above 30K and in total cross sections (within 0.1%) the two curves are
  the same.
- Table IV (G functions for the Debye-Waller factor) is not used: G
  vanishes at 0K and G(2)/G(1) is 3.65, so it is not a plain Debye-Waller
  function of T/theta0, and its definition (Eq. (6)) was not needed: the
  msd comes from the VDOS.

The model is better than the curve of the file below 20K and in the msd,
and the same elsewhere. Neither passes the heat capacity check (Cv above
the measured Cp at 10 to 30K, by more than the uncertainty of the data),
so no candidate agrees with all measurements. The model is in
`output/Y_sg194.ncmat` (header with the remaining fault), and the choice is
the maintainer's (`open.json`).

## Born-von Karman model of Wakabayashi et al. 1982 (no data candidate)

Wakabayashi, Scherm and Smith, Phys. Rev. B 25 (1982) 5122, Table V (p.
5129), refitted the dispersion of Y of Sinha et al. 1970 (the data behind
the curve) with a third-neighbour Born-von Karman model (general tensors
of their Table II, p. 5125, no charge fluctuation terms). Table V gives
alpha, beta, gamma of the first three neighbours, epsilon2 is blank (not
determinable without the T1 and T4 branches, p. 5128), and delta1 and
delta3, the xz couplings of the first and third neighbours, are not given:
they "cannot be determined from the data obtained only along the
principal symmetry directions" (p. 5128).

The hcp model is in `ncdataprep.bvk` (`hcp`, `hcp_table2`,
`hcp_energies`, `hcp_mesh_energies`), checked against the Ti model of the
same paper (Table I, Figs. 1 and 2, see the README of Sc_sg194). With the
cell of the file, the natural mass and delta1 = delta3 = 0, overlaid on
Fig. 7 (outside this repository, as a check only), the branches lie on the
lines of the paper. delta1 and delta3 change no frequency along Gamma-K,
K-M, M-Gamma and Gamma-A (checked numerically), as the paper says.

So the fitted dispersion is reproduced from what is printed, but the VDOS
is not: it needs delta1 and delta3. With zero and with the values axially
symmetric bonds would have (xz the square root of (xx - yy)(zz - yy) of the
printed constants: delta1 = 9.67, delta3 = -0.62 N/m), against Arblaster
2013 less gamma T (as above, `scripts/plots.py`, 48^3 mesh) and B at 295K
(Gopi Krishna and Sirdeshmukh 0.82(2) Aa^2):

| delta1, delta3 [N/m] | theta0 | B 295K | Cv 5-10K | 10-15K | 15-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-298K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0, 0 | 253K | 0.749 | -8.1% | -14.2% | -22.0% | -20.4% | -7.4% | -1.3% | +0.0% | +1.0% | -20.6% | -10.3% | -4.6% | -1.7% |
| 9.67, 0 | 237K | 0.823 | +11.6% | +5.7% | -2.6% | -6.4% | -2.4% | -0.6% | +0.1% | +1.0% | -2.1% | -3.0% | -1.4% | -0.3% |
| 0, -0.62 | 253K | 0.749 | -7.9% | -14.0% | -21.9% | -20.3% | -7.4% | -1.3% | +0.0% | +1.0% | -20.4% | -10.3% | -4.5% | -1.7% |
| 9.67, -0.62 | 232K | 0.834 | +19.4% | +11.0% | -0.3% | -5.7% | -2.3% | -0.6% | +0.1% | +1.0% | +0.4% | -2.6% | -1.3% | -0.3% |
| curve of the file | 232K | 0.883 | +16.4% | +19.5% | +17.6% | +6.9% | +2.2% | +0.5% | +0.4% | +1.1% | +15.3% | +3.8% | +1.7% | +1.1% |

Measured: theta0 244.4(5)K (Tsang et al.). Below 60K the result depends
on delta1: with zero Cv is 8 to 22% too low from 5 to 30K and B 9% below
the measured one, with the axial value Cv is 6 to 19% too high below 15K
and 6% too low from 20 to 30K, while B fits. theta0 spans 232 to 253K,
which brackets the measured value. delta3 matters little (-0.62 N/m).
Above 100K all agree within 0.1%. delta1 acts through the sound
velocities off the symmetry directions: at 45 degrees to c the transverse
mode polarised in the plane of c and the wave vector is 33% slower with
9.67 than with 0 N/m. Choosing delta1 to fit the heat capacity, or
measured elastic constants (C13), would be a fit of our own, not the
published model. Decision: no candidate is built from Table V, and the
file keeps its curve. The axial variant, better than the curve of the file
below 20K in Cv and at 295K in B, is an assumption, not a measurement.

## Sources

COD 9010984, 9008521 (CC0), mp-112 (CC BY 4.0), EXFOR (see
`input/provenance.json`), publications cited in the header. Tables of
Jennings et al. 1960 (I), Tsang et al. 1985 (VII), Cetas et al. 1969 (VII,
VIII), Arblaster 2013 (20), Wakabayashi et al. 1982 (the Y column of V)
and Sinha et al. 1970 (I, III) transcribed in `scripts/fetch.py`
(`input/*.csv`), rows checked against the pages (Table III also by the
GTF to MAS relations above).

Misprints in Table 3 Y of Landolt-Boernstein III/13a (p. 168), which
lists the model in the K, C_B form: K1 is 23.239 N/m, Sinha et al. give
delta1 2047.2 dyn/cm, that is K1 = 23.349 N/m, and C_Bz of the 2nd
neighbours is 0.150 N/m against beta2z 510.36 dyn/cm (0.510 N/m) of
Table III.

## Validation data (`results/datalib/`)

- Total cross sections: Schmunk et al. 1960 (11634004), Rustad et al.
  1966 (11886007, report NYO-72-28), Koester et al. 1981 (21842022), Seth et al. 1958
  (11788005). Rustad et al. and Schmunk et al. agree within 1% (median)
  from 4 meV to 1 eV, Seth et al. are 3% below from 0.5 to 10 eV,
  Koester et al. 1% above at 1.26 and 5.19 eV. Below the Bragg cut-off
  (2.05 meV) Rustad et al. are 12 to 17% above.
- Debye-Waller factor: Gopi Krishna and Sirdeshmukh 1998.
- Dispersion: Table I of Sinha et al. 1970 and the branches of their
  model.
- The validation files are written for the proposed file.
- Heat capacity: Arblaster 2013 (an evaluation) from 5K and Jennings et
  al. 1960 from 15K, less gamma T with gamma from gamma/1.74 to gamma
  (Tsang et al. 1985), and Cetas et al. 1969 from 10 to 26K less their own
  a1 T (8.180 to 8.748 mJ/(K^2 mol)). Entropy: Arblaster 2013 from 10K and
  Jennings et al. 1960 from 15K.
- Missing: the measured points of Tsang et al. 1985 above 4K and of
  Berezovskii et al. 1989 (behind Arblaster 2013, not held), of Jennings
  et al. (not printed), a measured phonon spectrum.

## Open issues

- Whether the VDOS of the model of Sinha et al. 1970 replaces the curve
  of the file (proposed, no candidate passes the heat capacity check). Its
  remaining fault: Cv 10 to 13% above
  Arblaster 2013 less gamma T at 10 and 15K. Question in `open.json`.
- The Born-von Karman model of Wakabayashi et al. 1982 does not give a
  VDOS without the delta1 and delta3 the paper leaves out (theta0 232 to
  253K for plausible values): no candidate.

## References

- L. D. Jennings, R. E. Miller and F. H. Spedding, "Lattice heat capacity
  of the rare earths. Heat capacities of yttrium and lutetium from 15-350
  K", J. Chem. Phys. 33 (1960) 1849, https://doi.org/10.1063/1.1731516
- T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
  "Low-temperature heat capacity of electrotransport-purified scandium,
  yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985) 235,
  https://doi.org/10.1103/PhysRevB.31.235, erratum Phys. Rev. B 31 (1985)
  6095, https://doi.org/10.1103/PhysRevB.31.6095
- J. W. Arblaster, "Selected values of the thermodynamic properties of
  scandium, yttrium, and the lanthanide elements", Handbook on the Physics
  and Chemistry of Rare Earths 43 (2013) 321,
  https://doi.org/10.1016/B978-0-444-59536-2.00005-2
- T. C. Cetas, J. C. Holste and C. A. Swenson, "Heat capacities from 1 to
  30 K of Zn, Cd, Sn, Bi, and Y", Phys. Rev. 182 (1969) 679,
  https://doi.org/10.1103/PhysRev.182.679
- N. Wakabayashi, R. H. Scherm and H. G. Smith, "Lattice dynamics of Ti,
  Co, Tc, and other hcp transition metals", Phys. Rev. B 25 (1982) 5122,
  https://doi.org/10.1103/PhysRevB.25.5122
- N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
  https://doi.org/10.1107/S0108767398004176
- S. K. Sinha, T. O. Brun, L. D. Muhlestein and J. Sakurai, "Lattice
  dynamics of yttrium at 295 K", Phys. Rev. B 1 (1970) 2430,
  https://doi.org/10.1103/PhysRevB.1.2430
- H. R. Schober and P. H. Dederichs, Landolt-Boernstein III/13a (1981),
  https://doi.org/10.1007/b19988: Y Table 3 and Fig. 2 (pp. 167-169)
