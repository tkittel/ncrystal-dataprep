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
- Miiller and Brockhouse 1971 (phonons at 120 to 853K, force constants,
  entropies, harmonic and total lattice heat capacities): the spectrum of
  the curve is that of their force constants at 120K (MP1), not that of
  296K (MP2): its phonons are 1.3% stiffer than those at 296K. Header
  states it, and Cp - Cv from their Table 10. Two candidates from these
  force constants in `output/` (`Pd_sg225_mp1.ncmat`, `Pd_sg225_mp2.ncmat`),
  extra data files on the validation page with a dispersion plot. Neither
  is proposed, question in `open.json`.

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
- A. P. Miiller and B. N. Brockhouse, "Crystal dynamics and electronic
  specific heats of palladium and copper", Can. J. Phys. 49 (1971) 704,
  https://doi.org/10.1139/p71-087: phonons of a Pd crystal measured by
  inelastic neutron scattering at 120, 296, 673 and 853K (Table 3, pp. 708
  and 709, errors about twice standard deviations, p. 707), eighth
  neighbour force constants fitted to them (Table 6, p. 712: MP1 120K, MP2
  and MP2* 296K, MP3 673K, MP4 853K), mean frequency ratios (Table 8, p.
  716), lattice entropies from their spectra (Table 9, p. 717), harmonic
  and total lattice heat capacities at constant pressure from the spectrum
  at 296K (Table 10, p. 718), elastic constants from the literature (Table
  1, p. 706). Transcribed into `input/miiller1971_table*.csv` (rows checked
  against the pages). Two values of Table 3 are probable misprints, kept as
  printed and left out of the comparisons: [0z1]Lambda z=0.8 at 120K, 3.44
  THz (4.44 at 296K, 4.53 from MP1), and [0zz]L z=0.15 at 120K, 2.75 THz
  (2.46 at 296K, 2.56 from MP1). Table 1 prints the unit of gamma as cal
  mole^-1 (deg K)^2 (for (deg K)^-2).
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

The Materials Project has no phonons for mp-2, phonondb no elemental
metals. msd of the curve 0.001287, 0.002193 and 0.005525 Aa^2 at 20, 100
and 293.15K.

### Force constants of Miiller and Brockhouse 1971

Candidates: the spectra of their models MP1 (120K) and MP2 (296K), with
`ncdataprep.bvk` on a jittered 128^3 mesh (`scripts/produce.py`). The sign
convention (springs) and the components were checked by the branches
against the measured phonons:

![Phonon dispersion](results/plots/dispersion.svg)

Branches against the phonons at the temperature of each model (rms of
calculated/measured-1, the two misprints left out):

| model | T [K] | points | rms | mean | worst branch |
| --- | --- | --- | --- | --- | --- |
| MP1 | 120 | 76 | 1.5% | -0.5% | T1 [0zz] 3.3% |
| MP2 | 296 | 91 | 1.6% | -0.2% | T1 [0zz] 3.1% |
| MP2* | 296 | 91 | 2.3% | +0.3% | T1 [0zz] 5.9% |
| MP3 | 673 | 79 | 1.0% | -0.0% | T1, T2, L [0zz] 1.2% |
| MP4 | 853 | 64 | 1.2% | +0.1% | T [zzz] 2.6% |
| MP1 | 296 | 91 | 2.2% | +1.1% | T1 [0zz] 3.0% |

The curve has no force constants, so it is tested through its spectrum:

| | NCrystal 4.4.6 | MP1 (120K) | MP2 (296K) |
| --- | --- | --- | --- |
| entropy at 120K (cal/(K mol), Table 9: 3.690) | 3.690 | 3.691 | 3.750 |
| entropy at 296K (Table 9: 8.515) | 8.439 | 8.438 | 8.515 |
| entropy at 673K (Table 9: 13.500) | 13.224 | 13.223 | 13.303 |
| entropy at 853K (Table 9: 14.997) | 14.627 | 14.626 | 14.706 |
| mean energy (meV) | 18.32 | 18.34 | 18.08 |
| Debye temperature at 0K | 272.2K | 276.8K | 272.1K |
| msd at 293.15K (Aa^2) | 0.005525 | 0.005564 | 0.005684 |
| msd against Butt et al. 1988 | -3.1% | -2.4% | -0.3% |
| Cv against C_h of Table 10, 20K | +1.1% | +4.0% | +5.7% |
| Cv against C_h of Table 10, 100K | +0.4% | +0.3% | +1.3% |

The curve has the entropy of MP1 within 0.03% at 120 and 296K, and its
mean energy within 0.1%: it is the spectrum of the phonons at 120K, not of
those at 296K as the chapter labels it. Its phonons are 1.3% stiffer than
those at 296K (entropy 0.9% below Table 9), as Table 8 also gives for 120K
against 296K (1.6%). It differs from MP1 only below its grid (11.28 meV),
where NCrystal extends it as E^2: MP1 has more modes at a few meV
(Cv at 10 to 20K) and fewer at the lowest energies (Debye temperature at
0K).
Table 10 (C_h, from the spectrum at 296K, histogram) is below the spectrum
of MP2 by 5% at 10 to 30K, so it is too coarse to test the curve below 50K.
The Debye temperatures at 0K of the elastic constants of Table 1 (Christoffel
equation, averaged over directions) are 271.4K at 120K and 269.2K at 296K,
against 274.5(2.5)K of Furukawa et al. (from heat capacities), 272.2K of
the curve and 276.8K of MP1.

Against higher temperatures: the entropy of the spectra measured at 673 and
853K (Table 9) is 2.0 and 2.5% above that of the curve, phonon energies
4.6 and 6.2% lower (Table 8: 3.2 and 5.1% lower than at 296K). The curve
is harmonic.

### Heat capacity

Cv of the curve against Cp of Arblaster 2018 (Table I) less gamma T, with
gamma = 9.40(9) mJ/(K^2 mol) of Furukawa et al. 1974, and entropy against
S - gamma T (mean of Cv/(Cp - gamma T) - 1 over the rows in each range,
smallest and largest below):

| | Cv 5-10K | 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-298K | S 20K | S 50K | S 100K | S 200K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| curve, mean | -4.1% | -4.5% | -0.1% | +1.4% | +2.2% | +1.7% | +2.4% | -4.6% | +0.7% | +1.7% | +1.7% | +1.9% |
| curve, range | -5.4 to -2.8% | -5.8 to -2.3% | -2.3 to +1.5% | +0.8 to +2.3% | +1.7 to +2.5% | +1.5 to +2.2% | +1.7 to +3.4% | | | | | |
| curve, less Cp - Cv | -4.1% | -4.5% | -0.1% | +1.6% | +2.8% | +3.1% | +5.0% | | | | | |
| MP1, mean | -2.9% | -0.9% | +1.5% | +1.5% | +2.1% | +1.6% | +2.4% | -1.0% | +1.2% | +1.8% | +1.7% | +1.8% |
| MP1, range | -4.2 to -1.6% | -1.6 to +0.5% | +0.5 to +2.1% | +0.7 to +2.5% | +1.5 to +2.4% | +1.4 to +2.1% | +1.7 to +3.4% | | | | | |
| MP2, mean | +1.0% | +1.0% | +3.7% | +4.0% | +3.6% | +2.2% | +2.6% | +0.8% | +3.7% | +3.6% | +2.8% | +2.8% |
| MP2, range | +0.9 to +1.2% | -0.2 to +2.1% | +2.1 to +4.8% | +3.1 to +5.3% | +3.1 to +3.8% | +1.9 to +3.1% | +2.0 to +3.5% | | | | | |

Cp - Cv is C_l - C_h of Table 10 of Miiller and Brockhouse (thermal
expansion and anharmonicity): 0.34% of C_h at 60K, 0.83% at 100K, 1.9% at
200K, 2.9% at 300K.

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
  enhancement need not hold higher up, and Cp - Cv (Table 10 of Miiller and
  Brockhouse) adds to Cp. With Cp - Cv removed the excess grows to 2.8 to
  5.0%: Cv + (Cp - Cv) + gamma T exceeds Cp by 2.9% at 100K and 5.6% at
  298K. So the electronic heat capacity falls below gamma T higher up (by
  about half at 298K, as Miiller and Brockhouse derived, their Fig. 9,
  figure only), the excess does not show phonons too soft, and the heat
  capacity can not test the curve there.
- MP1 has the right heat capacity at 10 to 20K (within 1.6%), 1.6 to 4.2%
  low at 5 to 10K, and is the curve above 30K (within 0.2%). MP2, the
  spectrum of 296K, is 2 to 5% above Cp - gamma T from 20 to 100K, where
  Cp - Cv is under 1%: too soft for low temperatures, as expected.

Decision: the curve is kept, as the process asks for a candidate that
essentially agrees with it. MP1 is the same spectrum above 4 meV and
better only below 20K (by 3 to 4% in Cv, beyond the uncertainty of gamma,
0.4 to 1.9%). MP2 is the measured spectrum at room temperature (msd at
293K 2.9% larger than the curve, 0.3% below Butt et al., whose uncertainty
is 13%), but too soft below 100K. Both are shown as extra data files, and
the choice is asked in `open.json`. The header states the Debye
temperature at 0K, the match with MP1 and these numbers.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `vdos.svg`, `heatcapacity.svg`.
On the validation page: total cross sections (Duggal and Thaper 1962,
Teich et al. 1967 in two ranges, Richter and Bagge 1964, Meaze and Kim
2011, with the bragg=0 curve on request), heat capacity and entropy of
Arblaster 2018 (an evaluation) less gamma T from 5 to 298K, msd against
Butt et al. 1988, phonon dispersion of Miiller and Brockhouse 1971 at 120,
296, 673 and 853K with the branches of MP1 and MP2, and MP1 and MP2 as
extra data files. Table 9 (entropy from the measured spectra) is in the
comment of the entropy plot only (a calculation, not shown as data). Thin plate data (EXFOR 30838002, 31666002, 31666003)
stay out, as before. Missing: the heat capacities measured by Boerstoel
et al., Clusius and Schachinger and Mitacek and Aston (not held), which
Arblaster 2018 evaluates.

## Open issues

- The VDOS could be taken from Table 4 of the chapter (tabulated 296K
  spectrum) instead of the digitised Fig. 4, once transcribed. Not a
  decision for 5.0.0.
- Heat capacity above 60K: an electronic heat capacity of Pd as a
  function of temperature would be needed to test the curve there (Cp - Cv
  is in Table 10 of Miiller and Brockhouse, Ce only in their Fig. 9). No
  decision depends on it.
- The curve is the spectrum at 120K (MP1), its phonons 1.3% stiffer than
  at 296K: MP1 or MP2 instead, question in `open.json`. Above room
  temperature the measured spectra soften further (4.6% at 673K, 6.2% at
  853K by the entropy), which the harmonic file does not follow.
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
- A. P. Miiller and B. N. Brockhouse, "Crystal dynamics and electronic
  specific heats of palladium and copper", Can. J. Phys. 49 (1971) 704,
  https://doi.org/10.1139/p71-087
