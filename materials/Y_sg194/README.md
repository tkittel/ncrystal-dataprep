# Y_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Y_sg194.ncmat` against Y_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  1751K (alpha-beta transition, Arblaster 2013).
- Structure credited to the measurement, Spedding, Daane and Herrmann
  1956 (COD 9010984). 4.4.6 cited the Wyckoff entry twice (AMCSD 0011199
  and COD 9008521, a duplicate of 9010984). Compatible: COD 9008521 and
  mp-112.
- VDOS: the Y section of Landolt-Boernstein III/13A (pp. 167-169, DOI
  10.1007/10201666_50).
- Notes with numbers: msd at 295K against Gopi Krishna and Sirdeshmukh
  1998, the heat capacity against Jennings et al. 1960 and the Debye
  temperature at 0K against Tsang et al. 1985 (a known fault: too many low
  energy phonons), and why the site is isotropic. Lines within 80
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
  (U11 larger, anisotropy about 0.03), so the site is close to isotropic,
  and the ML potential values of the triage (0.02 to 0.25) are not needed.
  The measured shape changes cross sections by under 0.05%. No uij.

## Dynamics: heat capacity

The only curve set is the VDOS of the file (Landolt-Boernstein): no
candidate is held (the Materials Project has no phonons of Y). Measured
heat capacity:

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

As for Sc_sg194, the enhancement need not hold above the 20K of the fit,
so above 20K the electronic part is taken between gamma T and gamma
T/1.74 (`scripts/plots.py`). At 100K they differ by 1.7% of Cp - gamma T,
at 300K by 4.2%. Cp - Cv is not taken out (no thermal expansion and bulk
modulus of Y held): it would lower the measured lattice part, so it only
adds to an excess of Cv. Cv of the curve against Table I (mean of Cv/(Cp
- electronic) - 1 per range) and entropy:

| electronic part | 15-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-340K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|
| gamma T | +14.0% | +9.3% | +3.8% | +2.6% | +1.4% | +0.7% | +9.1% | +4.2% | +3.1% | +1.9% |
| gamma T/1.74 (from 20K) | | +5.3% | +2.1% | +1.1% | -0.8% | -3.0% | | +1.4% | +1.1% | -0.5% |

![Heat capacity and entropy](results/plots/heatcapacity.svg)

Debye temperatures (K) from Cv:

| T [K] | 0 | 15 | 20 | 30 | 40 | 60 | 100 |
|---|---|---|---|---|---|---|---|
| Cp - gamma T (Jennings) | 244.4(5) (Tsang) | 214 | 206 | 205 | 208 | 212 | 217 |
| Cp - gamma T/1.74 | | | 204 | 203 | 206 | 209 | 209 |
| curve | 232 | 204 | 200 | 201 | 203 | 206 | 208 |

- From 0 to 100K the curve is too soft: its Debye temperature at 0K (232K,
  from the E^2 law below the first point of the curve) is 5% below that of
  Tsang et al. (Cv 17% too high in the T^3 limit), and its Cv is above Cp
  less the electronic part by 9 to 14% from 15 to 30K, 3.8% from 30 to 60K
  and 2.6% from 60 to 100K. Even with the smaller electronic part it is
  5.3%, 2.1% and 1.1% above, beyond the stated error (0.3% above 20K, 2% at
  15K). A harmonic Cv can not exceed Cp: the curve has too many phonons at
  low energy.
- Above 100K it lies between the two limits of the electronic part, as
  does the entropy at 298K (+1.9% and -0.5%, S(298.15K) = 44.48(25)
  J/(K mol)).
- The msd at 295K, 7.7% above the X-ray value of Gopi Krishna and
  Sirdeshmukh (3.2 standard deviations), points the same way.

Decision: no candidate to compare with, so the curve is kept, with the
fault stated in the header. The earlier review had no heat capacity check
(no table held) and kept the curve because the msd rested on one X-ray
study: the heat capacity confirms that the curve is too soft. A
question in `open.json`.

## Sources

COD 9010984, 9008521 (CC0), mp-112 (CC BY 4.0), EXFOR (see
`input/provenance.json`), publications cited in the header. Tables of
Jennings et al. 1960 (I) and Tsang et al. 1985 (VII) transcribed in
`scripts/fetch.py` (`input/*.csv`), rows checked against the pages.

## Validation data (`results/datalib/`)

- Total cross sections: Schmunk et al. 1960 (11634004), Rustad et al.
  1954 (11886007), Koester et al. 1981 (21842022), Seth et al. 1958
  (11788005). Rustad et al. and Schmunk et al. agree within 1% (median)
  from 4 meV to 1 eV, Seth et al. are 3% below from 0.5 to 10 eV,
  Koester et al. 1% above at 1.26 and 5.19 eV. Below the Bragg cut-off
  (2.05 meV) Rustad et al. are 12 to 17% above.
- Debye-Waller factor: Gopi Krishna and Sirdeshmukh 1998.
- Heat capacity and entropy: Jennings et al. 1960 from 15K, less gamma T
  with gamma from gamma/1.74 to gamma (Tsang et al. 1985).
- Missing: the measured points of Jennings et al. (not printed), a
  measured phonon spectrum.

## Open issues

- The curve has too many low energy phonons (heat capacity 9 to 14% above
  the measured one from 15 to 30K, Debye temperature at 0K 232K against
  244.4(5)K), stated in the header. Question in `open.json`.

## References

- L. D. Jennings, R. E. Miller and F. H. Spedding, "Lattice heat capacity
  of the rare earths. Heat capacities of yttrium and lutetium from 15-350
  K", J. Chem. Phys. 33 (1960) 1849, https://doi.org/10.1063/1.1731516
- T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
  "Low-temperature heat capacity of electrotransport-purified scandium,
  yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985) 235,
  https://doi.org/10.1103/PhysRevB.31.235, erratum Phys. Rev. B 31 (1985)
  6095, https://doi.org/10.1103/PhysRevB.31.6095
- N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
  https://doi.org/10.1107/S0108767398004176
