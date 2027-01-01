# Mo_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.1473 Aa, density 10.219 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2896K (NIST-JANAF Mo-002), structure reference
  in the usual form with its address (the 4.4.6 header cited the same
  entry twice, as AMCSD 0011221 and COD 9008543), mp-129 as a compatible
  entry, source of the lattice parameter (Jette and Foote 1935), VDOS
  reference with chapter, figure and DOI and the force constants it comes
  from, note that its msd is 12% below the measured B and what that does
  to Bragg scattering, with numbers.
- Heat capacity and entropy compared from 1K with the recommended values of
  Desai 1987 (see Validation): the curve agrees within 0.8% from 60 to
  298K and within -4.4 to +2.5% from 20 to 50K. Below 20K Desai's values
  disagree with each other. No fault of the curve, so the data file is
  unchanged. The question is in `open.json`.
- The Born-von Karman model behind the curve (Powell et al. 1977, Table
  9), recalculated, gives the 139 frequencies they measured at 296 K
  (Table 8) within 2.4% (rms) and the msd of the curve within 0.04% at
  293K: the curve is confirmed. Its Debye temperature at 0K, 457K (E^2
  below the grid), is 3.6% below the 474.5K of the elastic constants of
  Featherston and Neighbours 1963 at 0K, and well above the 430(20)K
  recommended by Desai.

## Review of the existing file

The triage claims were checked and hold:

- Structure, cell, density: bcc, a=3.1473 Aa, density 10.2194 g/cm3, as
  in COD 9008543 (Wyckoff 1963, = AMCSD 0011221). COD 9012432 (Jette and
  Foote, J. Chem. Phys. 3 (1935) 605, doi 10.1063/1.1749562) gives 3.1410, in kX units (times
  1.00202: 3.1473). mp-129: 3.1676 (+0.6%).
- The site (2a, m-3m) is isotropic, so no uij.
- VDOS: the grid (2.5 to 8.07 THz, 128 points) and shape match Fig. 4 of
  the Mo chapter of Landolt-Boernstein III/13a (Schober and Dederichs,
  pp. 86-92, doi 10.1007/10201666_27), the spectrum at 296K of the
  Born-von Karman fit of Powell, Martel and Woods, Can. J. Phys. 55 (1977)
  1601, doi 10.1139/p77-204. The chapter gives no table, so the curve was read off the figure.
- msd at 293K: 0.00278 Aa^2 (B 0.220), -12.1% against Butt et al. 1988
  (0.25(2), -1.5 sigma), -0.2% against Sears and Shelley 1991 (fitted to
  the same spectrum of Powell et al.).
- Heat capacity against NIST-JANAF Mo-002 with gamma T (1.85 mJ/(K^2
  mol) of Desai 1987) and Cp - Cv removed: +0.7% (100K), 0.0% (200K),
  -0.6% (298K). Entropy: phonon energies within 0.3% of the curve from
  100 to 298K. The header compares with Desai 1987 (see Validation).

Header problems found and fixed: title, no phase range, one source cited
twice, no Materials Project entry, VDOS reference to the volume only.

## Sources

- COD 9008543 and 9012432 (CC0), Materials Project mp-129 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 1.006).
- H. R. Schober and P. H. Dederichs, "Mo", Landolt-Boernstein III/13a
  (1981) 86-92, doi 10.1007/10201666_27 (source of the VDOS, read only to
  identify it).
- NIST-JANAF Mo-002 (melting point 2896K, Cp and S from 100K).
- C. Kittel, Introduction to Solid State Physics, 8th ed. (2005), chapter
  6, table 2: gamma 2.0 mJ/(K^2 mol) (cited in the header).
- K. W. Katahara, M. H. Manghnani, L. C. Ming and E. S. Fisher, "b.c.c.
  transition metals under pressure: results from ultrasonic interferometry
  and diamond-cell experiments", report CONF-760716-4 (Argonne National
  Laboratory, 1976), https://www.osti.gov/biblio/7317845, Table 2, p. 19:
  isothermal bulk modulus of molybdenum from ultrasonic measurements,
  2.6099 Mbar (261.0 GPa) at 25C, for Cp - Cv.
- P. D. Desai, "Thermodynamic properties of manganese and molybdenum", J.
  Phys. Chem. Ref. Data 16 (1987) 91, https://doi.org/10.1063/1.555794
  (free reprint at https://srd.nist.gov/jpcrdreprint/1.555794.pdf): Table 9
  (p. 98), recommended Cp from 0.4 to 298.15K (normal state, below 0.912K
  in a magnetic field, the superconducting values not used), gamma 1.85(2)
  mJ/(K^2 mol), Debye temperature at 0K 430(20)K (Table 8, with 21
  measured values from 375 to 527K), S(298.15K) 28.592(80) J/(K mol),
  uncertainty of Cp 3% below 10K and 1.5% from 10 to 298.15K (p. 101).
  Transcribed into `input/desai1987_table9.csv` (rows checked against the
  page, the values at 10, 15 and 20K among them). Desai bases it on
  calorimetry (Horowitz and Daunt, Wolcott, Morin and Maita, Taylor and
  Finch, Clusius and Franzosini and others from 4K), not held.
- R. J. Corruccini and J. J. Gniewek, "Thermal expansion of technical
  solids at low temperatures", NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29, Table 2.1: linear expansion
  coefficient of molybdenum (10 to 300K), for Cp - Cv = T V beta^2 K_T.
- B. M. Powell, P. Martel and A. D. B. Woods, "Phonon properties of
  niobium, molybdenum, and their alloys", Can. J. Phys. 55 (1977) 1601,
  doi 10.1139/p77-204: Table 8 (pp. 1606-1608), 139 phonon frequencies of
  Mo measured by inelastic neutron scattering at 296 K along [xi00],
  [xixi0] and [xixixi], in `input/powell1977_table8.csv`, and the Mo
  column of Table 9 (p. 1609), the force constants of their
  seventh-neighbour Born-von Karman model at 296 K (fitted to Table 8 and
  the elastic constants of Hubbell and Brotzen 1972), in
  `input/powell1977_table9_mo.csv`. Their g(v) is in a figure only.
- F. H. Featherston and J. R. Neighbours, "Elastic constants of tantalum,
  tungsten, and molybdenum", Phys. Rev. 130 (1963) 1324, doi
  10.1103/PhysRev.130.1324, Table IV (p. 1327): elastic constants of Mo
  from 0 to 300 K by ultrasound (single observations about 0.5%), in
  `input/featherston1963_table4.csv`. From the constants at 0K they give a
  Debye temperature of 474.2K (Table VII).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, doi 10.1107/S0108767387011929, and V. F. Sears and S. A.
  Shelley, Acta Cryst. A47 (1991) 441, doi 10.1107/S0108767391002970
  (tables in `input/*.csv`).
- EXFOR search (`ncdataprep exfor '42-MO-0' --emax 10`, EXFOR of
  2026-09-08): 31 subentries. Used: 30413002 (Kropff Moreno et al. 1978),
  11915002 (Levin et al. 1951), 31594002 (Meaze et al. 2007), 31603002
  (Wang et al. 2008), and on request 21278015 (Egelstaff 1953), 21376005
  (Egelstaff and Taylor 1950) and 30795002 (Salama and Mazher 1984). Not
  used: raw transmissions from 1 eV (Leinweber et al. 2010, Mucciola et
  al. 2022), resonance data from 4 eV (Bollinger 1962, Hodgson 1952,
  Pevzner 1963, Grigoriev 2008), single points and derived values.

## Structure

![Structures compared](results/plots/structures.svg)

COD 9012432 differs by 1.0% on average (kX cell), mp-129 by 3.0%.

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 10.34 meV, mean energy 24.4 meV. The 1.8% of modes below the
grid carry 20% of the msd at 293K. No phonondb entry and no Materials
Project phonons were used.

![Dispersion](results/plots/dispersion.svg)

The model behind the curve, recalculated from the force constants of Table
9 of Powell et al. (`scripts/powell.py`, see Own calculation), against the
frequencies of their Table 8 (296 K):

| branch | modes | mean | rms | chi^2 per mode |
| --- | --- | --- | --- | --- |
| [xi00] L (Delta1) | 24 | -0.2% | 2.3% | 4.25 |
| [xi00] T (Delta5) | 13 | -0.3% | 2.6% | 4.90 |
| [xixi0] L (Sigma1) | 14 | -0.4% | 1.5% | 0.60 |
| [xixi0] T1, [1-10] (Sigma4) | 5 | +0.1% | 0.9% | 0.19 |
| [xixi0] T2, [001] (Sigma3) | 7 | +0.4% | 4.0% | 4.20 |
| [xixixi] L (Lambda1, F1) | 53 | -1.0% | 2.6% | 4.27 |
| [xixixi] T (Lambda3, F3) | 23 | +0.9% | 2.0% | 1.67 |
| all | 139 | -0.3% | 2.4% | 3.38 |

A seventh-neighbour model misses the Kohn anomalies, hence chi^2 above 1.
The VDOS of the model on a 128^3 mesh (`output/vdos_powell.txt`) has a msd
of 0.002786 Aa^2 at 293K (curve of the file 0.002783), a mean energy of
24.31 meV (file 24.43) and a Debye temperature at 0K of 463.5K (file
457.2K, from the E^2 law below its grid). Its Cv is within 1.3% of the
lattice part of Desai from 60 to 298K (file 0.8%) and 3.2% (file 2.5%)
from 25 to 50K, and its entropy implies phonon energies within 0.8% of
its own from 50 to 298K (file 0.3%) and 2.1% at 20K (file 2.9%). The curve read off the figure of
Landolt-Boernstein is thus confirmed, and kept.

Elastic constants (GPa) and the Debye temperatures they give (Christoffel
equation, mean 1/v^3 over directions, at the cell of the file):

| | c11 | c12 | c44 | Debye limit [K] |
| --- | --- | --- | --- | --- |
| Featherston and Neighbours, 0K | 450.0 | 172.9 | 125.0 | 474.5 |
| Featherston and Neighbours, 300K | 440.8 | 172.4 | 121.6 | 467.8 |
| model of Powell et al. (slopes) | 466.4 | 161.3 | 109.8 | 464.8 |
| curve of the file (E^2 law) | | | | 457.2 |
| Desai 1987, recommended | | | | 430(20) |

Against the values at 300K, the model has c44 10% and c12 6% lower and
c11 6% higher: its sound velocity of c44 is 5% low, that of (c11 - c12)/2
7% high. Yet its transverse branch along [xixi0] polarised along [001] is
6.6% above the measured 1.40 THz at xi = 0.1. Featherston and Neighbours give 474.2K
in their Table VII.

![msd](results/plots/msd.svg)

Phonon energies 6.5% lower (all scaled) would match B=0.25 Aa^2: the Bragg
cross section at 293K would drop by 2.8% at 1 Aa (6.6% at 0.6 Aa, 0.9% at
1.8 Aa), inelastic scattering rise by 13% at 1 Aa, and the total change by
less than 0.2% from 0.6 to 6 Aa. Heat capacity and entropy, which agree
within 0.8% from 60 to 298K and imply phonon energies within 0.3% of the
curve (Desai 1987), speak against such a softening, so the curve is kept.

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Kropff Moreno et al. 1978
0.973 (5-100 meV), 0.983 (0.1-1 eV), 0.970 (1-10 eV), 1.04 below the
cut-off (4.1 meV). Levin et al. 1951: 1.003 (0.1-1 eV). Meaze et al. 2007:
0.940, 0.965, 1.020. Wang et al. 2008: 0.955, 0.941, 0.901. Egelstaff and
Taylor 1950: 1.031, 1.141, 1.134. Egelstaff 1953: 1.04 below the cut-off.
Salama and Mazher 1984: 0.861, 0.919, 0.916. Over 10 eV the resonances are
not in the file. Shown by default: Kropff Moreno et al. (lathe shavings
made to remove the texture of the rolled sheet, 1.6 meV to 10 eV, the
best test), Levin et al., Meaze et al. and Wang et al. On request:
Egelstaff 1953 (1.2 to 5.7 meV, where Kropff Moreno et al. say the same
with denser points), Egelstaff and Taylor 1950 (rolled sheet, read from a
figure without uncertainties, 13 to 14% above the curve from 0.1 to 8 eV,
where all other sets are within 10% below to 2% above it), Salama and
Mazher 1984 (metal sheets).

Heat capacity and entropy: the curve against Desai 1987 (Table 9) less
gamma T (1.85(2) mJ/(K^2 mol), Desai 1987) and Cp - Cv (T V beta^2 K_T,
0.13% at 100K, 0.44% at 200K, 0.71% at 298K), by range of the rows from 1K
(mean, range, uncertainty of the lattice part from those of Cp and gamma,
mean share of Cp - Cv):

| T [K] | Cv / Cv(measured) - 1 | range | uncertainty | Cp - Cv |
| --- | --- | --- | --- | --- |
| 1 to 4 | -12.6% | -18.7 to +1.7% | 18 to 300% | 0.00% |
| 5 to 10 | +11.4% | -10.8 to +30.4% | 3.5 to 13% | 0.00% |
| 15 to 20 | +11.0% | -2.5 to +24.5% | 1.8 to 2.3% | 0.00% |
| 25 to 50 | -0.5% | -4.4 to +2.5% | 1.5 to 1.7% | 0.01% |
| 60 to 100 | +0.2% | -0.2 to +0.7% | 1.5% | 0.08% |
| 110 to 200 | +0.2% | -0.1 to +0.8% | 1.5% | 0.30% |
| 210 to 298.15 | -0.4% | -0.6 to -0.2% | 1.5% | 0.61% |

Single rows: -18.7% (2K, uncertainty 62%), -10.8% (5K, 13%), +30.4% (10K,
3.5%), +24.5% (15K, 2.3%), -2.5% (20K, 1.8%), -2.4% (30K), +2.5% (40K),
+1.9% (50K), -0.2% (60K), +0.7% (100K), -0.1% (200K), -0.5% (298.15K).
Entropy integrated from the table (28.581 J/(K mol) at 298.15K, 28.592(80)
printed), less gamma T, against the curve (S/S-1, uncertainty for fully
correlated errors of Cp, phonon energies implied): +9.9% (15%) at 10K,
+9.1% (4.1%) at 20K, +0.9% (1.7%) at 50K, +0.6% (1.6%, +0.3%) at 100K,
+0.2% (1.6%, +0.2%) at 200K, -0.2% (1.6%, -0.2%) at 298K. NIST-JANAF gives
an entropy 0.08% higher at 298.15K.

Debye temperature at 0K: 457.2K for the curve (from its E^2 part below the
grid at 10.34 meV, an extrapolation), 430(20)K recommended by Desai: Cv
17% lower in the T^3 limit (the Debye temperatures 1.4 standard
deviations apart). The 21 measured values Desai lists (his Table 8) range from
375 to 527K, with median 458K. The elastic constants of Featherston and
Neighbours at 0K give 474.5K (see Dynamics), 2.2 standard deviations above
the value of Desai: in the T^3 limit the curve is then 11% above the Cv
of the elastic constants, and the T^3 part of Desai below 4K 30% above.

The table of Desai is not consistent below 20K (its values at 10, 15 and
20K, 0.0341, 0.0834 and 0.213 J/(K mol), as printed): below 4K it is gamma
T + beta T^3 with 430K, from 5 to 10K its lattice part per T^3 falls to
0.0156 mJ/(K^4 mol) (0.0165 at 15K), 36% below that T^3 law (a Debye
temperature of 500K), and at 20 to 50K it rises to 0.029. A lattice Cv/T^3 that first falls far
below its T^3 limit and then rises again is not expected: the T^3 part
below 4K (from the recommended 430K, at the low end of the measured
values) and the measured values from 5 to 15K can not both be right. The
curve lies between them, and agrees from 20K on. The elastic constants
(474.5K) favour the measured values from 5 to 15K, which point to 500K,
over the T^3 law of 430K. Below 20K the comparison does not decide.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(4 sets shown, 3 on request), heat capacity and entropy (Desai 1987 from
0.4K, NIST-JANAF from 100K on request), msd (Butt et al., Sears and
Shelley), the measured dispersion (Powell et al. 1977, Table 8) with the
branches of their model and the sound velocities of Featherston and
Neighbours at 300K, and the VDOS of the model for the VDOS comparison.

## Own calculation

`scripts/powell.py` recalculates the seventh-neighbour tensor Born-von
Karman model of Powell et al. 1977 from the Mo column of their Table 9
(`ncdataprep.bvk`, force constant matrices of the shells (111), (200),
(220), (311), (222), (400) and (133) in units of a/2, in the notation of
Woods et al. 1962: alpha xx, beta yy (xy for (111) and (222), zz for
(220)), gamma xy for (220) and yz for (311) and (133), delta xy), with
NCrystal's mass of Mo (95.95) and the cell of the file. The branches
along [xi00], [xixi0] and [xixixi] follow from the polarisations fixed by
symmetry. The measured branches Sigma3 and Sigma4 are the transverse
ones polarised along [001] and [1-10] (by their frequencies at N, 4.56 and
5.73 THz, against 4.70 and 5.73 THz of the model). Elastic constants come
from the slopes at xi = 1e-4. The VDOS and msd come from a jittered 128^3
mesh (the 32^3 cells nearest to Gamma 4 times finer), histogram bins of
1/200 of the largest energy. The script takes about half a minute.

## Open issues

- Below 20K the recommended heat capacities of Desai 1987 disagree with
  each other (see Validation), so the heat capacity of the curve there is
  not tested. The measurements behind them are not held. Question in
  `open.json`.

- The 12% (1.5 sigma) gap between the msd and B of Butt et al. 1988 is
  not resolved: thermodynamics and the dispersion measured at 296K (the
  model fitted to it gives the msd of the curve) favour the curve.
