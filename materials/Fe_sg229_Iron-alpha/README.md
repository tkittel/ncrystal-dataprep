# Fe_sg229_Iron-alpha

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=2.8676 Aa, density 7.8655 g/cm3, VDOS curve), except one comment
  in the `@CELL` section: "to five decimals" corrected to "to four
  decimals" (the value 2.8676 has four), reworded to fit in 80 characters.
  Hence no `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range (0 to 1184K, and delta-iron 1665 to 1809K, NIST-JANAF
  Fe-004), ferromagnetism up to 1042K and what NCrystal does not model
  (magnetic Bragg scattering, spin waves, paramagnetic scattering), with
  numbers, title and authors of the source of the lattice parameter (Seki
  and Nagata 2005), mp-13 as a compatible entry, title and full author list
  of Toellner et al. 1997, a reference (Brown et al. 2018) for the remark on
  ENDF/B-VIII.0, agreement with the measured B, with numbers.
- Header note on a known fault of the VDOS: its heat capacity is 14 to 18%
  above the recommended Cp of Desai 1986 less gamma T at 40 to 60K (2.6% at
  100K, uncertainty 1.7%), its Debye temperature at 0K 458K against 465(3)K,
  and the entropy implies phonon energies 1.7 to 1.9% higher at 100 to 200K
  (see Validation). No other VDOS candidate was made: the question is in
  `open.json`.

## Review of the existing file

The triage claims were checked and hold:

- Lattice parameter: the formula of Seki and Nagata, ISIJ International
  45 (2005) 1789 (a0 = 1.602e-9 T^2 + 2.059e-6 T + 0.2860 nm, 295 to
  1183K), gives 2.8676 Aa at 300K (2.8674 at 293K). COD 9008536 (Wyckoff
  1963, 298K) has 2.8665, 9006588 (Zhang and Guyot 1999) 2.8658. COD
  9013414 (Davey 1925, 2.858) and 9013463 (Jette and Foote 1935, 2.8604)
  are 0.2 to 0.3% smaller, consistent with kX units labelled as Aa (times
  1.00202: 2.8638 and 2.8662). mp-13: 2.8630.
- The site (2a, m-3m) is isotropic, so no uij.
- msd at 293K: 0.00431 Aa^2 (B 0.340), -2.8% against Butt et al. 1988
  (0.35(1), -1.0 sigma), +1.1% against Sears and Shelley 1991 (fitted to
  the spectrum of Minkiewicz et al. 1967, the source of the curve).
- Heat capacity against NIST-JANAF Fe-004 with gamma T and Cp - Cv
  removed: +2.3% (100K), -1.0% (200K), -2.5% (298K). Its entropy implies
  phonon energies 1.1% higher than the curve at 100 to 200K and equal at
  298K. Against the low-temperature values of Desai 1986 the curve is much
  too soft below 100K (see Validation): the triage's hint of a curve a few %
  too soft at low energy holds, and more.

Header problems found and fixed: title, no phase range, no word on the
magnetism, Toellner et al. without title and as "et. al.", the remark on
ENDF/B-VIII without a reference, the "five decimals" comment.

## Sources

- I. Seki and K. Nagata, ISIJ International 45 (2005) 1789, doi
  10.2355/isijinternational.45.1789 (lattice parameter, formula checked).
- COD 9008536, 9006588, 9013414, 9013463 (CC0), Materials Project mp-13
  (CC BY 4.0, `input/materialsproject.md`, cell ratio 0.998).
- V. J. Minkiewicz, G. Shirane and R. Nathans, Phys. Rev. 162 (1967) 528,
  https://doi.org/10.1103/PhysRev.162.528 (source of the VDOS, cited as in
  the 4.4.6 file).
- T. S. Toellner, M. Y. Hu, W. Sturhahn, K. Quast and E. E. Alp, Appl.
  Phys. Lett. 71 (1997) 2112, https://doi.org/10.1063/1.120448 (title and
  authors checked with Crossref).
- NIST-JANAF Fe-004 (alpha-delta iron): transitions (Curie 1042K, alpha to
  gamma 1184K, gamma to delta 1665K, melting 1809K), Cp and S.
- P. D. Desai, "Thermodynamic properties of iron and silicon", J. Phys.
  Chem. Ref. Data 15 (1986) 967, https://doi.org/10.1063/1.555761 (free
  reprint at https://srd.nist.gov/jpcrdreprint/1.555761.pdf): Table 1
  (p. 968), recommended Cp from 1 to 298.15K, gamma 4.942(110) mJ/(K^2
  mol), Debye temperature at 0K 465(3)K, S(298.15K) 27.085(80) J/(K mol),
  uncertainty of Cp 3% below 10K and 1.5% from 10 to 298.15K (p. 972).
  Transcribed into `input/desai1986_table1.csv` (all 46 rows checked against
  the page). Desai bases it on calorimetry (Keesom and Kurrelmeyer,
  Duyckaerts, Eucken and Werth from 5 to 20K, Eucken and Werth, Stepakoff
  and Kaufman, Kelley, Simon and Swain, Reddy and Reddy above), not held.
- R. J. Corruccini and J. J. Gniewek, "Thermal expansion of technical
  solids at low temperatures", NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29, Table 2.1 (linear expansion
  coefficient of iron, 50 to 300K), and H. M. Ledbetter and R. P. Reed,
  "Elastic properties of metals and alloys, I. Iron, nickel, and
  iron-nickel alloys", J. Phys. Chem. Ref. Data 2 (1973) 531,
  https://doi.org/10.1063/1.3253127 (reprint
  https://srd.nist.gov/jpcrdreprint/1.3253127.pdf), Table 14, p. 580 (best
  value of the isothermal bulk modulus at room temperature, 164.9(25) GPa):
  Cp - Cv = T V beta^2 K_T.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, and V. F. Sears
  and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970 (tables in `input/*.csv`).
- EXFOR search (`ncdataprep exfor '26-FE-0' --emax 10`, EXFOR of
  2026-09-08): 34 subentries. Used: 13733005 (Harvey et al. 1982),
  11714002-4 (Palevsky and Hughes 1953, 1100, 300 and 100K), 11732014 and
  11732016 (Havens and Rainwater 1951), 30177002 (Vinhas et al. 1967, added
  to the validation), 11732002 (Havens and Rainwater 1951, resonances from
  174 eV, in a plot of its own). Not used: 31794002/3 (Vinhas et al. 1981,
  coding errors, see Validation), 23662002-4 (Gkatis et al. 2024,
  transmissions that give 3 to 8 barn against 11.3 to 11.7 of all other
  data, per the triage), sets from 2.4 eV on (Harvey
  1974 and 1984, Moore 1963, Hibdon 1953), single points and empty ones.
  Literature in ncrystal-datalib: Santisteban et al. 2001, Sato et al. 2023.

## Structure

![Structures compared](results/plots/structures.svg)

The COD entries and mp-13 differ from the file by the size of the cell
only: Bragg cross sections 0.25% (COD 9008536), 0.36% (9006588), 1.7%
(9013414), 1.3% (9013463) and 0.8% (mp-13) apart on average.

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 10.39 meV, mean energy 27.2 meV. The 1.83% of modes below the
grid carry 22% of the msd at 293K. Neither phonondb nor the Materials
Project has phonons of alpha-iron that were used (magnetic).

![msd](results/plots/msd.svg)

Magnetism: with a moment of 2.2 Bohr magnetons, p(0) = 5.9 fm and the Fe
form factor <j0> (0.553 at (110), 0.341 at (200)), the magnetic Bragg
intensity of an unpolarised powder is (2/3) p^2 f^2 / b^2 of the nuclear
one: 8.0% at (110), 3.1% at (200), 1.3% at (211).

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Harvey et al. 1982: 1.014
at 0.1-1 eV, 1.022 at 1-5.7 eV, 0.922 in the Bragg region. Havens and
Rainwater 1951: 1.045 and 1.048 in the Bragg region. Vinhas et al. 1967:
1.013 below the cut-off, 1.03 to 1.07 in the Bragg region, 0.999 from 50
to 145 meV. Santisteban et al. 2001: 1.013 from 5 meV to 0.3 eV.
Palevsky and Hughes 1953 below the cut-off: 1.014 (100K), 0.993 (300K),
1.186 (1100K, paramagnetic). Sato et al. 2023 below the cut-off: 1.04
(293K) to 1.17 (1073K), in the Bragg region 0.92 to 0.94 at all
temperatures.

Vinhas et al. 1981 (EXFOR 31794002, 31794003): as coded, the medians are
0.084 and 0.116 of the file. Read as wavelengths (Aa) in the EN column and
cross sections in units of 10 barn, they are 1.005 and 1.058.

Heat capacity and entropy: the curve against Desai 1986 (Table 1) less
gamma T (4.942(110) mJ/(K^2 mol), Desai 1986) and Cp - Cv (T V beta^2 K_T,
0.21% at 100K, 1.0% at 200K, 1.7% at 298K), by range of the rows (mean,
range, uncertainty of the lattice part from those of Cp and gamma, mean
share of Cp - Cv):

| T [K] | Cv / Cv(measured) - 1 | range | uncertainty | Cp - Cv |
| --- | --- | --- | --- | --- |
| 1 to 5 | +4.6% | +3.7 to +6.4% | 41 to 970% | 0.00% |
| 6 to 10 | +9.5% | -0.8 to +15.5% | 7.5 to 31% | 0.00% |
| 15 to 30 | +5.2% | +2.7 to +7.4% | 2.0 to 4.1% | 0.00% |
| 40 to 60 | +15.9% | +13.7 to +17.9% | 1.6 to 1.7% | 0.04% |
| 70 to 100 | +5.0% | +2.6 to +7.7% | 1.6% | 0.14% |
| 110 to 200 | +0.7% | -0.6 to +2.1% | 1.6% | 0.64% |
| 210 to 298.15 | -1.5% | -2.4 to -0.7% | 1.6% | 1.5% |

Single rows: +6.0% (20K, uncertainty 2.8%), +4.7% (30K, 2.0%), +16.2%
(40K), +17.9% (50K), +13.7% (60K), +5.0% (80K), +2.6% (100K), +0.7%
(150K), -0.6% (200K), -2.4% (298.15K, 1.6%). Entropy integrated from the
table (27.088 J/(K mol) at 298.15K, 27.085(80) printed; H(298.15K)-H(0)
4481 J/mol, 4481(10) printed), less gamma T, against the curve (S/S-1,
uncertainty for fully correlated errors of Cp, phonon energies implied):
+7.6% (43%) at 10K, +4.2% (10%) at 20K, +12.2% (2.6%) at 50K, +7.9% (1.9%,
+1.7%) at 100K, +2.8% (1.7%, +1.9%) at 200K, +0.9% (1.7%, +0.9%) at 298K.
NIST-JANAF gives an entropy 0.86% higher at 298.15K. Debye temperature at
0K: 458.1K for the curve (from its E^2 part below the grid at 10.39 meV, an
extrapolation), 465(3)K from Desai: Cv 4.6% higher in the T^3 limit.

Below 15K the lattice part is a small difference of Cp and gamma T, and
the uncertainty of gamma (2.2%) makes it too uncertain to judge. From 20 to
100K the curve is far above the measured Cp, up to 18% at 50K, ten times
the uncertainty: a harmonic Cv can not exceed Cp, so this is a lower bound
of the error. The curve has too many phonons below about 20 meV (Cv at 50K
comes mostly from phonons below a few kT). Above 150K it falls below,
where Cp - Cv, anharmonicity and the magnetic part add to Cp.

Spin waves: iron is ferromagnetic, and the heat capacity of its spin waves
(proportional to T^1.5 at low temperatures) is part of the measured Cp.
It is not separated here: Desai gives no coefficient for it (below 5K his
values are gamma T + beta T^3 only, above 5K they follow the calorimetry,
which includes it), so it is left in Cp - gamma T and counted as lattice
heat capacity. Taking it out would lower the measured lattice part, so the
excess of the curve at 20 to 100K would only grow.

Delivered to ncrystal-datalib (`results/datalib/`): four total cross
section plots (thermal, Palevsky and Hughes at three temperatures, Sato et
al. 2023, the resonances from 174 eV), heat capacity and entropy (Desai
1986 from 1K, NIST-JANAF Fe-004 from 100K on request), msd (Butt et al.,
Sears and Shelley). Missing: a measured phonon spectrum (Mauger et al., Phys. Rev. B 90 (2014) 064303,
https://doi.org/10.1103/PhysRevB.90.064303, measured it from 300 to
1500K, not transcribed).

## Open issues

- The VDOS curve has too many phonons below about 20 meV: its heat
  capacity is up to 18% above the measured Cp at 40 to 60K. No other
  candidate was made (phonondb and the Materials Project have no phonons
  of alpha-iron that were used). Stated in the header, question in
  `open.json`.

- Magnetic scattering is not modelled (Bragg 8% at (110), the excess below
  the cut-off at high temperature). A feature request for NCrystal rather
  than for the data file.
- EXFOR 31794002/3: coding errors to report to the EXFOR compilers.
