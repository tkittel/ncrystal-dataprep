# Sc_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Sc_sg194.ncmat` against Sc_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  1610K (alpha-beta transition, Arblaster 2013).
- Structure credited to the measurement, Spedding, Daane and Herrmann,
  Acta Cryst. 9 (1956) 559 (COD 9010985). 4.4.6 cited the Wyckoff entry
  twice (AMCSD 0011192 and COD 9008514, a duplicate of 9010985, same
  cell). Compatible: COD 9008514, 9011704 (Saw et al. 1983) and mp-67.
- VDOS: the Sc section of Landolt-Boernstein III/13A (pp. 132-135, DOI
  10.1007/10201666_38).
- Notes with numbers: msd at 300K against Saw et al. 1983 and Gopi
  Krishna and Sirdeshmukh 1998, heat capacity against Gerstein et al. 1971
  (and the evaluation of Arblaster 2013, same numbers) and the Debye
  temperature at 0K against Tsang et al. 1985 (386K against
  345.3(1.0)K), why the site is isotropic. Lines within 80 characters.

## Review

Triage found no physics problem, checked here:

- Cell and density (2.9858 g/cm3) of Spedding et al. 1956. Saw et al.
  1983 (neutron, single crystal) a -0.01%, c -0.10%. mp-67 same pattern.
- msd: Saw, Beaudry and Stassis, Phys. Rev. B 27 (1983) 7013, Table II,
  pure Sc at room temperature: B 0.68(2) Aa^2, u^2 0.0083(2) in the plane,
  0.0094(3) along c. File B at 300K 0.745 (+9.6%, 3.3 sd). Gopi Krishna
  and Sirdeshmukh 1998, Table 1: B 0.72(1) at 295(3)K (B_a 0.72(1), B_c
  0.73(1)), file 0.734 (+1.9%). Sears and Shelley 1991 model (same
  dispersion data, Wakabayashi et al. 1971) 0.770 at 300K. The two
  measurements differ by 6%, so the VDOS is kept.
- Anisotropy: Saw et al. 0.127 (U33 larger), Gopi Krishna 0.014. Either
  shape changes the cross sections by under 0.05% at 293.15K. No uij.
- No NIST-JANAF table and no Materials Project phonons for Sc. Heat
  capacity: see below.

## Dynamics: heat capacity

The only curve set is the VDOS of the file (Landolt-Boernstein): no
candidate is held. Measured and evaluated heat capacity:

- Gerstein, Taylor, Schickell and Spedding 1971: 172 points from 4.5 to
  349K (Table II, adiabatic calorimetry, 0.10 at.% impurities with 300 at.
  ppm Fe) and smoothed values with the entropy (Table I). Stated accuracy
  0.2% from 40 to 300K, 1% at 20K, 2% at 10K, 10% at 6K. The point of
  series 13 at 48.763K (5.554 J/(K mol)) is 10% below the other series
  around it, as printed: a misprint or an outlier, left out.
- Tsang, Gschneidner, Schmidt and Thome 1985 (Table VI, electrotransport
  purified, 1 to 20K): gamma = 10.334(11) mJ/(K^2 mol), Debye temperature
  at 0K 345.3(1.0)K (the abstract says 354.3K, corrected by the erratum).
  The neutron value they list (their ref. 22) is 349.4K. p. 242: gamma is
  enhanced by 1 + lambda = 2.90 (spin fluctuations 1.60, phonons 0.30).
  Iron impurities of a few at. ppm change gamma and the Debye temperature
  of Sc (p. 242), so the points of Gerstein et al. below 20K (300 ppm Fe)
  are not used for the limit at 0K.
- Arblaster 2013, Handbook on the Physics and Chemistry of Rare Earths 43,
  Table 8 (pp. 336-337): selected Cp, H - H0, S and -(G - H0)/T from 5 to
  298.15K (5K steps to 50K, then 10K), an evaluation from the equations
  of Swenson 1996 (measurements 1 to 110K, gamma 10.38 mJ/(K^2 mol),
  Debye temperature at 0K 352.2K, Table 1, p. 330) combined with Gerstein
  et al. 1971. It replaces the 300 ppm Fe sample of Gerstein et al. below
  15K. Against it the smoothed Cp of Gerstein et al. (Table I) is 2.0%
  lower at 10K and within 0.6% from 15 to 298.15K. Checks: -(G - H0)/T
  equals S - (H - H0)/T to the last digit except at 260K and 280K
  (misprints in that column, see below).

The enhancement of gamma is measured below 20K and need not hold at higher
temperatures. So the electronic part is taken between gamma T and gamma T/
2.90 (`scripts/plots.py`). At 100K the two differ by 4.3% of Cp - gamma T,
at 300K by 9%. Cp - Cv is not taken out (no thermal expansion and bulk
modulus of Sc held): it would lower the measured lattice part. Cv of the
curve against the points (mean of Cv/(Cp - electronic) - 1 per range) and
entropy against Table I:

| electronic part | 4-10K | 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-350K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gamma T | -22.9% | -1.4% | +7.4% | +3.2% | +1.8% | +2.4% | +4.5% | +6.3% | +4.3% | +2.5% | +2.9% |
| gamma T/2.90 (from 20K) | | | -10.3% | -3.2% | -2.5% | -2.6% | -3.4% | | -9.2% | -4.1% | -3.3% |

The same against Arblaster 2013 (Cp and S of Table 8, first range 5 to
10K, from 20K for gamma T/2.90, entropy at 298.15K):

| electronic part | 5-10K | 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-298K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gamma T | -25.9% | -7.6% | +7.8% | +4.4% | +2.1% | +2.5% | +4.0% | -1.9% | +4.3% | +2.7% | +2.9% |
| gamma T/2.90 (from 20K) | | | -13.7% | -3.6% | -2.3% | -2.5% | -3.4% | | -9.2% | -4.0% | -3.2% |

Single temperatures (gamma T): 5K -25.9%, 10K -14.9%, 15K -0.3%, 20K
+7.1%, 25K +8.5%, 30K +6.8%. Entropy at 10K -19%, 15K -9.7%.

![Heat capacity and entropy](results/plots/heatcapacity.svg)

Debye temperatures (K) from Cv:

| T [K] | 0 | 20 | 30 | 40 | 60 | 100 |
|---|---|---|---|---|---|---|
| Cp - gamma T (Gerstein) | 345.3(1.0) (Tsang) | 331 | 318 | 313 | 317 | 323 |
| Cp - gamma T/2.90 | | 302 | 305 | 304 | 308 | 306 |
| curve | 386 | 324 | 310 | 309 | 312 | 316 |

Against Arblaster 2013 (Cp - gamma T), with 5 to 15K:

| T [K] | 0 | 5 | 10 | 15 | 20 | 30 | 40 | 60 | 100 |
|---|---|---|---|---|---|---|---|---|---|
| Arblaster | 352.2 (selected) | 349 | 352 | 344 | 331 | 317 | 314 | 316 | 325 |
| curve | 386 | 385 | 371 | 344 | 324 | 310 | 309 | 312 | 316 |

- Below 10K the curve is too stiff: its Debye temperature at 0K (386K,
  from the E^2 law below the first point of the curve at 4.18 meV) is 12%
  above that of Tsang et al., so Cv is 28% too low in the T^3 limit (the
  points from 4 to 10K scatter, mean -23%). The curve lacks modes below
  about 4 meV. The 0.2% of modes below the grid carry 8.6% of the msd at
  293K: with the E^2 law of 345.3K up to the grid, the msd would be 3.4%
  larger, further from Saw et al. Arblaster 2013 confirms it with smooth
  values: Cv 26% too low at 5K and 15% at 10K, Debye temperature of the
  curve 385K and 371K against 349K and 352K.
- From 10 to 20K it agrees with the points of Gerstein et al. (-1.4%),
  and with Arblaster from 15K (-0.3% at 15K). From 20 to 30K it is 7% above Cp -
  gamma T, the full electronic part being expected there: a little too
  soft.
- From 30 to 350K it lies between the two limits of the electronic part
  (+1.8 to +4.5% and -2.5 to -3.4%), and so does the entropy at 298K
  (+2.9% and -3.3%, S(298.15K) = 34.78(20) J/(K mol)). The heat capacity
  can not test the curve there, nor tell between the msd of Saw et al.
  (curve 10% above) and of Gopi Krishna and Sirdeshmukh (2% above).

Decision: no candidate to compare with. The curve is kept, and the header
states the Debye temperature at 0K and the agreement above 30K. The
earlier review had no heat capacity check (no tables held): these data
show no fault above 15K beyond the uncertainty of the electronic part.
The evaluation of Arblaster 2013 changes none of the numbers stated in the
header (it rests on the same measurements above 15K).

## Born-von Karman model of Wakabayashi et al. 1982 (no data file)

Wakabayashi, Scherm and Smith, Phys. Rev. B 25 (1982) 5122, Table V (p.
5129), refitted the dispersion of Sc of Wakabayashi, Sinha and Spedding
1971 with a third-neighbour Born-von Karman model (general tensors of
their Table II, p. 5125, no charge fluctuation terms). Table V gives
alpha, beta, gamma of the first three neighbours, epsilon2 is blank (not
determinable without the T1 and T4 branches, p. 5128), and delta1 and
delta3, the xz couplings of the first and third neighbours, are not given:
they "cannot be determined from the data obtained only along the
principal symmetry directions" (p. 5128).

The hcp model is now in `ncdataprep.bvk` (`hcp`, `hcp_table2`,
`hcp_energies`, `hcp_mesh_energies`). Checks:

- Their six-neighbour model of Ti (Table I, p. 5124, transcribed into
  `scripts/fetch.py` for this check): the [001] branches equal the
  interplanar sums of its force constants within 2e-9 THz, and those sums
  give the Fourier constants (THz^2) of T[001] Phi1 9.00, Phi2 0.21 and of
  L[001] 17.54 and 7.29, against 8.86, 0 and 17.89, 6.99 printed in their
  Fig. 2 for separate Fourier fits to the same data (frequencies within
  -1.0 to +0.9% for L, +0.8 to +5.3% for T, the largest near Gamma).
  Overlaid on Fig. 1 (outside this repository, as a check only), the
  branches lie on the solid lines of the paper along all directions. The
  opposite sign of epsilon2 moves branches along [zz0] by up to 0.5 THz,
  visibly off, so the sign convention holds.
- Sc (cell of the file, natural mass, delta1 = delta3 = 0): overlaid on
  Fig. 6 the branches lie on the lines of the paper. delta1 and delta3
  change no frequency along Gamma-K, K-M, M-Gamma and Gamma-A (checked
  numerically), as the paper says.

So the fitted dispersion is reproduced from what is printed, but the VDOS
is not: it needs delta1 and delta3. With zero and with the values axially
symmetric bonds would have (xz the square root of (xx - yy)(zz - yy) of the
printed constants: delta1 = 9.91, delta3 = -3.12 N/m), against Arblaster
2013 less gamma T (as above, `scripts/plots.py`, 48^3 mesh) and B at 295K
(Gopi Krishna and Sirdeshmukh 0.72(1)) and 300K (Saw et al. 0.68(2)
Aa^2):

| delta1, delta3 [N/m] | theta0 | B 295K | B 300K | Cv 5-10K | 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-298K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0, 0 | 378K | 0.656 | 0.666 | -20.5% | -18.4% | -22.7% | -14.3% | -2.6% | +1.5% | +3.8% | -20.6% | -15.2% | -5.6% | -0.1% |
| 9.91, 0 | 366K | 0.698 | 0.709 | -10.5% | -7.4% | -10.6% | -6.0% | -0.5% | +1.8% | +3.8% | -9.4% | -6.4% | -1.9% | +1.2% |
| 0, -3.12 | 370K | 0.664 | 0.675 | -17.2% | -15.3% | -20.3% | -13.1% | -2.4% | +1.5% | +3.8% | -17.7% | -13.9% | -5.1% | +0.1% |
| 9.91, -3.12 | 321K | 0.751 | 0.763 | +27.2% | +20.7% | +2.1% | -2.8% | -0.1% | +1.8% | +3.8% | +13.9% | -1.5% | -0.4% | +1.7% |
| curve of the file | 386K | 0.734 | 0.745 | -25.9% | -7.6% | +7.8% | +4.4% | +2.1% | +2.5% | +4.0% | -1.9% | +4.3% | +2.7% | +2.9% |

Measured: theta0 345.3(1.0)K (Tsang et al.), 352.2K (Arblaster). Below
100K the result depends wholly on the two missing constants: with both
zero Cv is 14 to 23% too low from 5 to 60K, with both axial 21 to 27% too
high below 20K, and theta0 spans 321 to 378K, which brackets the measured
value. Above 100K all agree within 0.3% (the electronic part decides
there, see above). Choosing delta1 and delta3 to fit the heat capacity
would be an adjustment, not the published model. They act through the
sound velocities off the symmetry directions: at 45 degrees to c the
transverse mode polarised in the plane of c and the wave vector is 26%
slower with delta1 = 9.91 than with 0.
Measured elastic constants (C13) could fix them, but that is a fit of our
own as well. The model also gives two shear velocities that the hcp
elastic tensor makes equal (both set by C44: along c, and in the basal
plane polarised along c) 8% apart, so its long wave limit is not that of an
elastic medium. Decision: no candidate is built from Table V, and the file
keeps its curve.

## Sources

COD 9010985, 9008514, 9011704 (CC0), mp-67 (CC BY 4.0), EXFOR (see
`input/provenance.json`), publications cited in the header. Tables of
Gerstein et al. 1971 (I and II), Tsang et al. 1985 (VI), Arblaster 2013
(8) and Wakabayashi et al. 1982 (I, and the Sc column of V) transcribed in
`scripts/fetch.py` (`input/*.csv`), rows checked against the pages. Table
V prints the label gamma1(T) twice: the second is gamma2(T) (dipolar
terms, not used for Sc).

## Validation data (`results/datalib/`)

- Total cross sections: Wilson 1967 (10488003, within 2% from 0.02 to
  2.5 eV), Dilg and Mannhart 1974 (20965002, within 3% at micro-eV),
  Koester et al. 1993 (22241010, 5 to 6% below, metal with W and Ta),
  Pattenden 1955 (21280002 and 21280003, Sc2O3, on request). Liou et al.
  1978 (10687003) only above 3 eV, not shown.
- Debye-Waller factors: Saw et al. 1983, Gopi Krishna and Sirdeshmukh
  1998.
- Heat capacity: the selected values of Arblaster 2013 from 5K and the
  points of Gerstein et al. 1971 from 10K, entropy of Arblaster from 10K
  and of Gerstein et al. (Table I), all less gamma T with gamma from
  gamma/2.90 to gamma (Tsang et al. 1985).
- Missing: heat capacity of a purer sample above 20K (Tsang et al. stop
  at 20K).

## Open issues

- The curve is too stiff below 15K (Debye temperature at 0K 386K
  against 345.3(1.0)K, Cv 26% low at 5K against Arblaster 2013), stated
  in the header. Question in `open.json`.
- The Born-von Karman model of Wakabayashi et al. 1982 does not give a
  VDOS without the delta1 and delta3 the paper leaves out (theta0 321 to
  378K for plausible values): no candidate. Own DFT phonons remain the
  candidate to build.

## References

- J. W. Arblaster, "Selected values of the thermodynamic properties of
  scandium, yttrium, and the lanthanide elements", Handbook on the Physics
  and Chemistry of Rare Earths 43 (2013) 321,
  https://doi.org/10.1016/B978-0-444-59536-2.00005-2
- B. C. Gerstein, W. A. Taylor, W. D. Schickell and F. H. Spedding, "Heat
  capacity of scandium from 6 to 350 K", J. Chem. Phys. 54 (1971) 4723,
  https://doi.org/10.1063/1.1674747
- T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
  "Low-temperature heat capacity of electrotransport-purified scandium,
  yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985) 235,
  https://doi.org/10.1103/PhysRevB.31.235, erratum Phys. Rev. B 31 (1985)
  6095, https://doi.org/10.1103/PhysRevB.31.6095
- C. K. Saw, B. J. Beaudry and C. Stassis, Phys. Rev. B 27 (1983) 7013,
  https://doi.org/10.1103/PhysRevB.27.7013
- N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
  https://doi.org/10.1107/S0108767398004176
- N. Wakabayashi, R. H. Scherm and H. G. Smith, "Lattice dynamics of Ti,
  Co, Tc, and other hcp transition metals", Phys. Rev. B 25 (1982) 5122,
  https://doi.org/10.1103/PhysRevB.25.5122
