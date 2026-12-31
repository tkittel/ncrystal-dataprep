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
  100K, against an uncertainty of 1.5% for Cp and 1.6 to 1.7% for its
  lattice part), its Debye temperature at 0K 458K against 465(3)K,
  and the entropy implies phonon energies 1.7 to 1.9% higher at 100 to 200K
  (see Validation). The note adds that the spectra of the force constants
  fitted to the phonons measured at room temperature by Minkiewicz et al.
  1967 and by Abou-Helal 1967 give the same excess, so that it does not come
  from the digitisation.
- Two candidates from these force constants (Born-von Karman, `bvk`), in
  `output/` and on the validation page as extra data files, with the
  measured phonon dispersion: neither is better than the curve, which they
  confirm (see Dynamics). None is proposed: `results/` keeps the curve of
  NCrystal 4.4.6. The question of a new VDOS stays in `open.json`.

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
- C. G. Shull, "Recent magnetic structure studies by neutron diffraction",
  J. Phys. Radium 20 (1959) 169,
  https://doi.org/10.1051/jphysrad:01959002002-3016900 (open access): p.
  172, the magnetic scattering adds 8% of the nuclear scattering to the
  dominant Bragg reflection of iron, 0.7% for nickel.
- V. J. Minkiewicz, G. Shirane and R. Nathans, Phys. Rev. 162 (1967) 528,
  https://doi.org/10.1103/PhysRev.162.528 (source of the VDOS, cited as in
  the 4.4.6 file). Not open and not held: its fifth neighbour force
  constants (300K) are used as quoted in Extended Data Table 1 of C. Dornes
  et al., "The ultrafast Einstein-de Haas effect", Nature 565 (2019) 209,
  https://doi.org/10.1038/s41586-018-0822-7 (p. 38 of the open copy
  arXiv:1804.07159v2), transcribed into `input/dornes2019_edt1.csv`.
- H. E. Abou-Helal, "Neutron scattering studies of lattice vibrations in
  b.c.c. metals", M.Sc. thesis, McMaster University (1967), supervised by
  B. N. Brockhouse,
  https://macsphere.mcmaster.ca/bitstream/11375/13146/1/fulltext.pdf:
  phonon frequencies of iron at room temperature (Tables 3 and 4, pp. 51
  and 52, Chalk River and McMaster triple axis spectrometers) and the
  fifth neighbour force constants fitted to them (Table 5, p. 64),
  transcribed into `input/abouhelal1967_table*.csv` (all rows, checked
  against the pages). Table 3 does not label the two columns of [x00],
  [xx0] and [xxx] as longitudinal or transverse: the lower one at small x
  is taken as transverse (T2 for [xx0], T1 being in Table 4), which the
  branches of both sets of force constants confirm (within 0.9 to 2.6% rms
  per branch). Probably the data of B. N. Brockhouse, H. E. Abou-Helal and
  E. D. Hallman, Solid State Commun. 5 (1967) 211 (not open).
- Other force constants of alpha-iron, not used: Klotz and Braden, Phys.
  Rev. Lett. 85 (2000) 3209 (not open), Mauger et al., Phys. Rev. B 90
  (2014) 064303 (open, constants only in a figure), J. Neuhaus et al., Phys.
  Rev. B 89 (2014) 184302 (open, from 773K up). No force constants at low
  temperature were found.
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
grid carry 22% of the msd at 293K. No phonondb entry of alpha-iron is held,
and the phonons of mp-13 of the Materials Project were not fetched (no API
key was available).

Candidates from force constants (`scripts/produce.py`, with
`ncdataprep.bvk` on a jittered 128^3 mesh): those of Minkiewicz et al.
1967 as quoted by Dornes et al. 2019, and those of Abou-Helal 1967, both
fifth neighbour fits to phonons measured at room temperature. The sign
convention (springs) and the components of the tables were checked by the
branches against the measured phonons, branch by branch:

![Phonon dispersion](results/plots/dispersion.svg)

| | NCrystal 4.4.6 | Minkiewicz et al. | Abou-Helal |
| --- | --- | --- | --- |
| rms against Abou-Helal (56 points) | | 2.2% | 1.6% |
| largest deviation | | -6.9% | +7.0% |
| mean energy (meV) | 27.19 | 27.14 | 27.07 |
| msd at 293K (Aa^2) | 0.00431 | 0.00429 | 0.00421 |
| msd against Butt et al. 1988 | -2.8% | -3.2% | -5.0% |
| Debye temperature at 0K | 458.1K | 465.9K | 489.7K |
| Cv against Desai, 40 to 60K | +13.7 to +17.9% | +14.3 to +18.5% | +14.6 to +18.3% |
| Cv against Desai, 20K | +6.0% | +3.7% | -4.3% |

The spectrum of the force constants of Minkiewicz et al. lies on the
curve of NCrystal 4.4.6, which was digitised from it (heat capacity within
0.6% at 40 to 60K and within 1% from 30 to 298K, msd at 293K 0.5% less): it
confirms the digitisation. It differs only below the grid of the curve,
where NCrystal extends the curve as E^2: its Debye temperature at 0K is
465.9K against 458.1K, closer to 465(3)K of Desai, but that only changes
the heat capacity below about 20K (by 2.2% at 20K), where the uncertainty
of the lattice part (2.8% at 20K, from that of gamma) hides it. Its T1 branch along [xx0] is 4.9% (rms) below the points measured with
the McMaster spectrometer. The force constants of Abou-Helal fit his own
points better (1.6% rms) but give a Debye temperature at 0K of 490K (8
standard deviations above Desai) and a msd at 293K 5.0% below the measured
one (1.8 standard deviations). Both have the same excess in heat capacity
at 40 to 60K as the curve (see Validation).

Decision: neither candidate agrees with the measurements better than the
curve, and the one of Minkiewicz et al. essentially is the curve, so the
curve is kept (as the process asks, to avoid churn), with both candidates
shown on the validation page as extra data files.

![msd](results/plots/msd.svg)

Magnetism: the magnetic Bragg scattering of iron adds 8% of the nuclear
one to the dominant reflection, (110) (Shull 1959, p. 172).

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Harvey et al. 1982: 1.014
at 0.1-1 eV, 1.022 at 1-5.7 eV, 0.922 in the Bragg region. Havens and
Rainwater 1951: 1.045 and 1.048 in the Bragg region. Vinhas et al. 1967:
1.013 below the cut-off, 1.03 to 1.07 in the Bragg region, 0.999 from 50
to 145 meV. Santisteban et al. 2001: 1.013 from 5 meV to 0.3 eV. Palevsky
and Hughes 1953 below the cut-off: 1.014 (100K), 0.993 (300K), 1.186
(1100K, paramagnetic). Sato et al. 2023 (read off a figure) below the
cut-off: 1.039 (293K), 1.048 (573K), 1.057 (673K), 1.054 (773K), 1.087
(873K), 1.061 (923K), 1.079 (973K), 1.117 (1023K), 1.171 (1073K) and 1.143
(1143K), in the Bragg region 0.92 to 0.94 at all temperatures.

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
table (27.088 J/(K mol) at 298.15K, 27.085(80) printed, and H(298.15K)-H(0)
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

The spectra of both sets of force constants have the same excess at 40 to
60K, within 0.6% (Minkiewicz et al.) and 0.9% (Abou-Helal) of the curve.
So it does not come from the digitisation, but from the phonons measured
at room temperature, or from the recommended Cp. Debye temperatures from
Cv (K), of Desai less gamma T and Cp - Cv, and of the curve and the two
sets of force constants:

| T [K] | 20 | 25 | 30 | 40 | 50 | 60 | 80 | 100 | 150 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desai 1986 | 463 | 450 | 445 | 449 | 448 | 443 | 431 | 428 | 425 |
| NCrystal 4.4.6 | 454 | 446 | 438 | 427 | 421 | 420 | 419 | 419 | 420 |
| Minkiewicz et al. | 457 | 448 | 439 | 426 | 421 | 419 | 418 | 418 | 419 |
| Abou-Helal | 469 | 457 | 444 | 428 | 421 | 418 | 417 | 417 | 418 |

From 80 to 150K the measured values are 1.4 to 3.4% higher than those of the
force constants, at 40 to 60K 5 to 6.5% higher, at 25 and 30K about the
same. Stiffening on cooling alone would be expected to grow towards low
temperatures, not to peak at 40 to 60K, and the values of Desai rise again
from 30 to 40K, a wiggle the curves do not show. Desai (p. 968) lists
measurements that deviate from his values below 80K: Bendick and
Pepperhoff, Acta Metall. 30 (1982) 679,
https://doi.org/10.1016/0001-6160(82)90117-1, "- 8 to 30 higher" below 80K
(agreeing above), Schroder and MacInnes up to 26% below 140K.

Bendick and Pepperhoff 1982 (read) measured from 320 to 1720K only (p.
680, points in Fig. 1). The cp of alpha-iron of their Table 1 (p. 683) is
their model (p. 681): a Debye curve of 430K plus 6.5 mJ/(K^2 mol) times T
(electronic and anharmonic parts). This reproduces the printed values
from 20 to 200K within the last digit (0.33, 1.80, 4.90, 8.66 J/(K mol) at
20, 40, 60, 80K), 29, 16, 9 and 1.7% above Desai. So the deviation Desai
lists is that of a model, not of calorimetry, and the paper says nothing
about iron at 30 to 80K. The excess of the curve at 40 to 60K stands
against Desai's evaluation, and no measurement held questions it.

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
Sears and Shelley), phonon dispersion (Abou-Helal 1967 at room
temperature, all 56 points, with the branches of the force constants of
Minkiewicz et al. and, on request, of Abou-Helal), and the two candidates
from force constants as extra data files. Missing: a measured phonon
spectrum (Mauger et al., Phys. Rev. B 90 (2014) 064303,
https://doi.org/10.1103/PhysRevB.90.064303, measured it from 300 to 1500K,
only in figures), and phonon dispersion at low temperature (none found).

## Open issues

- The VDOS curve has too many phonons below about 20 meV for low
  temperatures: its heat capacity is up to 18% above the recommended Cp at
  40 to 60K, as are those of the force constants of Minkiewicz et al. and
  of Abou-Helal (room temperature). No force constants or phonons of iron
  measured at low temperature were found. Bendick and Pepperhoff 1982,
  listed by Desai 1986 as deviating below 80K, has no measurements below
  320K (its low temperature values are a Debye model of 430K). Stated in
  the header, question in `open.json`.

- Magnetic scattering is not modelled (Bragg 8% at (110), the excess below
  the cut-off at high temperature). A feature request for NCrystal rather
  than for the data file.
- EXFOR 31794002/3: coding errors to report to the EXFOR compilers.
