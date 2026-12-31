# Pd_sg225

Header only: the data lines of `results/Pd_sg225.ncmat` are those of
Pd_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Pd_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title spelt right ("Paladium" and "struture" were misspelt),
  with formula and "cubic, SG-225 / Fm-3m", phase range 0 to 1828K
  (Arblaster 2018), the structure source cited once (COD 9008478, Wyckoff
  1963, which is AMCSD 0011155), compatible COD entries 9009820 (Ellner
  1981) and 9012962 (Owen and Yates 1933) and Materials Project mp-2, the
  VDOS source as the chapter Pd of Landolt-Boernstein III/13a with its DOI
  (296K curve of Fig. 4, from force constants fitted to the phonons of
  Miiller and Brockhouse 1971), the E^2 extension below 2.73 THz, the msd
  against the measured value, the Debye temperature at 0K and the heat
  capacity against the evaluations of Furukawa et al. 1974 and Arblaster
  2018, the isotropic site, and the missing resonance near 2.9eV.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.8898 Aa, density 12.010 g/cm3: agrees with Owen and Yates 1933
  (3.8824 kX = 3.8902 Aa at 18C) and Ellner 1981, Bragg cross sections
  within 0.4 to 0.7% (`results/plots/structures.svg`). mp-2 (DFT, a=3.917 Aa) is 0.7%
  larger. No quick fix needed.
- The VDOS was digitised from Fig. 4 (296K) of the Landolt-Boernstein
  chapter, not taken from its Table 4: compared with the tabulated 296K
  values it deviates by up to about 7 to 20% point by point. The grid
  starts at 11.28 meV (2.73 THz), with 11% of the modes below, which
  NCrystal fills as E^2. Table 4 of the chapter follows E^2 there too.
  The tabulated curve would be a cleaner source (open issue, not a
  decision for 5.0.0: msd and cross sections would change little).
- msd at 293.15K 0.005525 Aa^2, 3.1% below Butt et al. 1988 (0.0057(8)),
  2.7% below the Sears and Shelley model (from the same Miiller and
  Brockhouse DOS). Triage claims hold.
- Heat capacity: see Dynamics. An earlier note here used gamma = 9.42
  mJ/(K^2 mol) from a textbook. It is replaced by the 9.40(9) mJ/(K^2 mol)
  selected by Furukawa et al. 1974.

## Sources

- COD 9008478, 9009820, 9012962 (CC0), mp-2 structure (CC BY 4.0, no
  phonons), EXFOR subentries in `scripts/fetch.py`.
- H. R. Schober and P. H. Dederichs, "Pd", Landolt-Boernstein III/13a
  (1981) 112, https://doi.org/10.1007/10201666_32: Fig. 4 (source of the
  VDOS) and Table 4.
- A. P. Miiller and B. N. Brockhouse, Can. J. Phys. 49 (1971) 704,
  https://doi.org/10.1139/p71-087: the phonons behind the curve (not read).
- J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
  https://doi.org/10.1595/205651318X696648 (open access): melting point,
  and Table I (p. 49), selected Cp, H - H0, S and free energy functions
  from 5 to 298.15K, an evaluation based mainly on the heat capacities
  measured by Boerstoel et al., Clusius and Schachinger and Mitacek and
  Aston (p. 48, not read). Transcribed into `scripts/fetch.py`
  (`input/arblaster2018_table1.csv`), rows checked against the page. Its
  H - H0 matches its Cp integrated (monotone cubic) within 0.05% at 20, 50
  and 100K, and its S the integral of Cp/T within 0.1% at 298.15K. It gives
  no electronic coefficient.
- G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem. Ref.
  Data 3 (1974) 163, https://doi.org/10.1063/1.3253137: an evaluation of
  the heat capacity of Ru, Rh, Pd, Ir and Pt from 0 to 300K (data to
  1970). Used for its selected gamma = 9.40(9) mJ/(K^2 mol) and Debye
  temperature at 0K 274.5(2.5)K of Pd (p. 180). Its Table 6 (selected Cp of
  Pd from 0 to 300K) is not transcribed: Arblaster 2018 is the later
  evaluation of the same measurements.
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.45(6) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).

## Structure

One site, Pd on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

No other curve set is held: the Materials Project has no phonons for mp-2,
phonondb no elemental metals. msd 0.001287, 0.002193 and 0.005525 Aa^2 at
20, 100 and 293.15K.

### Heat capacity

Cv of the curve against Cp of Arblaster 2018 (Table I) less gamma T, with
gamma = 9.40(9) mJ/(K^2 mol) of Furukawa et al. 1974, and entropy against
S - gamma T (mean of Cv/(Cp - gamma T) - 1 over the rows in each range,
smallest and largest below):

| | Cv 5-10K | 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-298K | S 20K | S 50K | S 100K | S 200K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mean | -4.1% | -4.5% | -0.1% | +1.4% | +2.2% | +1.7% | +2.4% | -4.6% | +0.7% | +1.7% | +1.7% | +1.9% |
| range | -5.4 to -2.8% | -5.8 to -2.3% | -2.3 to +1.5% | +0.8 to +2.3% | +1.7 to +2.5% | +1.5 to +2.2% | +1.7 to +3.4% | | | | | |

![Heat capacity and entropy](results/plots/heatcapacity.svg)

Debye temperatures (K) from Cv:

| T [K] | 0 | 5 | 10 | 15 | 20 | 30 | 50 | 100 |
|---|---|---|---|---|---|---|---|---|
| Cp - gamma T (Arblaster) | 274.5(2.5) (Furukawa) | 270 | 267 | 266 | 267 | 271 | 277 | 292 |
| curve | 272 | 272 | 272 | 271 | 270 | 269 | 275 | 284 |

- At 0K the curve agrees with Furukawa et al. (272K against 274.5(2.5)K):
  the E^2 extension below 11.28 meV has the right Debye temperature.
- From 5 to 20K its Cv is 2 to 6% below Cp - gamma T, where gamma T is 79
  to 19% of Cp. The error of gamma (1%) moves this by 0.4 to 1.9% (at 10K
  -6.3 to -4.6%, at 20K -2.5 to -2.1%). The Debye temperature of Cp - gamma
  T dips from 270K at 5K to 266K at 15K, that of the curve stays at 271 to
  272K: the curve is about 2% too stiff at 2 to 4 meV, or the electronic
  part is not gamma T there (spin fluctuations add a T^3 ln T term). A
  harmonic Cv below Cp is allowed, so this is no clear fault.
- From 20 to 60K it is within 2.3%.
- From 60 to 298K it is 1.5 to 3.4% above Cp - gamma T, and the entropy
  1.7 to 1.9% above from 100 to 298K (phonon energies 0.8% above those of
  the curve at 100K, 2.6% at 298K). The electronic heat capacity of Pd is
  enhanced by spin fluctuations and phonons at low temperatures, and this
  enhancement need not hold higher up, and Cp - Cv (thermal expansion and
  bulk modulus of Pd not held) adds to Cp. Both lower the lattice part
  below Cp - gamma T, so the excess does not show phonons too soft, and
  the heat capacity can not test the curve there.

Decision: no candidate to compare with, the curve is kept. The heat
capacity shows no fault beyond the uncertainty of the electronic part. The
header states the Debye temperature at 0K and these numbers.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `vdos.svg`, `heatcapacity.svg`.
On the validation page: total cross sections (Duggal and Thaper 1962,
Teich et al. 1967 in two ranges, Richter and Bagge 1964, Meaze and Kim
2011, with the bragg=0 curve on request), heat capacity and entropy of
Arblaster 2018 (an evaluation) less gamma T from 5 to 298K, msd against
Butt et al. 1988. Thin plate data (EXFOR 30838002, 31666002, 31666003)
stay out, as before. Missing: the heat capacities measured by Boerstoel
et al., Clusius and Schachinger and Mitacek and Aston (not held), which
Arblaster 2018 evaluates.

## Open issues

- The VDOS could be taken from Table 4 of the chapter (tabulated 296K
  spectrum) instead of the digitised Fig. 4, once transcribed. Not a
  decision for 5.0.0.
- Heat capacity above 60K: an electronic heat capacity of Pd as a
  function of temperature, and Cp - Cv, would be needed to test the curve
  there (none held, no decision depends on it).
- Resonance near 2.9eV and the interference below it missing (NCrystal
  feature).

## References

- J. W. Arblaster, "A re-assessment of the thermodynamic properties of
  palladium: improved values for the enthalpy of fusion", Johnson Matthey
  Technol. Rev. 62 (2018) 48, https://doi.org/10.1595/205651318X696648
- G. T. Furukawa, M. L. Reilly and J. S. Gallagher, "Critical analysis of
  heat-capacity data and evaluation of thermodynamic properties of
  ruthenium, rhodium, palladium, iridium, and platinum from 0 to 300 K. A
  survey of the literature data on osmium", J. Phys. Chem. Ref. Data 3
  (1974) 163, https://doi.org/10.1063/1.3253137
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929
