# Rb_sg229

A quick fix (see `docs/process.md`): the cell, and the header.

## Summary

Changes of `results/Rb_sg229.ncmat` against Rb_sg229.ncmat of NCrystal
4.4.6:

- **Cell** a=5.700 Aa, measured by X-ray diffraction at 297K (Kelly and
  Pearson 1955, COD 9012876) instead of 5.605 Aa, the cell at 78K
  (Barrett 1956, via Wyckoff 1963, AMCSD 0011228, COD 9008550). Volume
  +5.2%, density from 1.6120 to 1.5327 g/cm3, so all cross sections per
  volume 4.9% lower. Bragg edges 1.7% longer in wavelength ((110) from
  7.927 to 8.061 Aa). Cross sections per atom change only at the edges.
- **Header** rewritten in the usual style: title with formula and space
  group (was "Rubidium (bcc)"), melting point 312K (no phase range
  before), the structure reference with its DOI and the cell temperature,
  compatible COD entries, the VDOS reference with a DOI address (ISBNs and
  the note on an ignored 12K curve dropped) and identified as the 120K
  distribution of Copley and Brockhouse 1973, notes on thermal expansion,
  on the phonon softening at room temperature, and that the site is
  isotropic (no uij), with two references.
- Data lines: VDOS curve unchanged (same numbers, reformatted by
  `NCMATComposer`). No uij (cubic site).

Not changed: the VDOS curve (120K). Evaluated entropies show that it is
right near 150K, and that at room temperature the phonons are about 7%
softer. The VDOS of the force constants at 205K of Copley and Brockhouse
is shown by default on the validation page, with the trade-off in
numbers: it is better near room temperature, the kept curve below about
270K (see Dynamics). The choice is a decision for the maintainer
(`open.json`). The total cross sections of Joki et al. 1955 are shown,
with their offset explained in part by NCrystal's incoherent cross
section of Rb (see Validation).

## Review of the existing file

The file cites AMCSD 0011228, which is COD 9008550 (Wyckoff, Crystal
Structures vol. 1, 1963): the 78K cell of Barrett 1956 (also COD 9011009,
from the paper). The header does not say so. As NCrystal has no thermal
expansion and files are used at room temperature by default, the cell
should be that at room temperature:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9011008 (Barrett 1956, Acta Cryst. 9, 671) | 5K | 5.585 |
| COD 9011009 (Barrett 1956), 9008550 (Wyckoff 1963, NCrystal 4.4.6) | 78K | 5.605 |
| COD 9012874, 9012877, 9012880 (Kelly and Pearson 1955, Can. J. Phys. 33, 17) | 77K | 5.612, 5.609, 5.607 |
| COD 9012876, 9012879 (Kelly and Pearson 1955), two samples | 297K | 5.700, 5.697 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.699 |

Kelly and Pearson measured the cells of Rb by X-rays (CuKa1, in Aa) from
77K to room temperature (Table I of the paper). The 297K values are
measured: from room temperature photographs (reflections up to (321)),
extrapolated with the Nelson-Riley slope of the 77 and 90K photographs
of the same undisturbed specimen (the footnote "estimated" of Table I,
copied by COD). Their two samples agree to 0.05% at 297K, and to 0.1%
with Barrett at 77-78K. Both expand by 1.56% in a from 77 to 297K (K:
1.50% from 78 to 298K, see K_sg229). The 5.699 Aa of Pearson's Handbook
(Pearson is a co-author of the paper) is probably the mean of the two,
not an independent value, and so is the molar volume Anderson and
Swenson (Phys. Rev. B 28 (1983) 5395) give for 295K, 55.74 cm3/mol
(a=5.699 Aa), which cites Kelly and Pearson and the handbook.
Hume-Rothery and Lonsdale (quoted in Table I)
had 5.710 Aa at 291K, 0.2% larger. COD 9012876 is used: a COD entry with
a DOI, measured near room temperature, in agreement with the other
sample. The density of the file, 1.5327 g/cm3, agrees with the handbook
value of 1.53 g/cm3 near room temperature (NCrystal 4.4.6: 1.6120). The "transition at ~180K" of the
title is in the resistivity, without a change of crystal structure
(abstract of the paper): Rb is bcc from 0K to melting (Alcock et al.
1994).

Other header points: the file had no phase range. Rb melts at 312.45K
(adopted by Alcock et al., NIST-JANAF 312.65K). The Materials Project
entry of bcc Rb (mp-70) is a slightly distorted 8-atom cell (P1 at a
symmetry tolerance of 0.01 Aa, Im-3m at 0.1 Aa, triage of 2026-12-18),
so it is not listed as compatible, but cited in the header with this
note (every crystalline file cites its Materials Project entry).

## Sources

- COD 9012876, 9012879, 9008550, 9011009, 9011008 (CC0).
- F. M. Kelly and W. B. Pearson, "The rubidium transition at ~180 K",
  Can. J. Phys. 33 (1955) 17, https://doi.org/10.1139/p55-003: the cells
  of the COD entries (Table I).
- J. R. D. Copley and B. N. Brockhouse, "Crystal dynamics of rubidium. I.
  Measurements and harmonic analysis", Can. J. Phys. 51 (1973) 657,
  https://doi.org/10.1139/p73-087: phonons measured at 12, 85, 120 and
  205K (Table 1, a scanned page: transcribed into
  `input/copley1973_table1.csv`, each row read twice and spot-checked
  against the page images, values kept as printed), and force constants
  of four-neighbour fits at each temperature (Table 2, typed into
  `scripts/produce.py`, checked against the page image). Their VDOS
  curves (12 and 120K) are only in a figure.
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: a model of the Debye-Waller
  factor fitted to the VDOS of Copley and Brockhouse (Table 1, Rb
  coefficients typed into `scripts/plots.py`). Not a measurement.
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): lattice parameters
  (Table 1.1), adopted Cp and entropy of Rb from 5 to 298.15K (Table 5.5,
  values typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity gamma=2.61 mJ/(K^2 mol) and melting point
  (Tables 5.1 and 5.3).
- NIST-JANAF table Rb-002 (Rb, crystal), Cp.
- EXFOR 11443004: E. G. Joki, L. G. Miller and J. E. Evans, total cross
  sections of Na, K and Rb from 0.03 to 10 eV (report IDO-16276 and Phys.
  Rev. 99, 610 (1955), an abstract). EXFOR has no sample description or
  temperature.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'37-RB-(0|85|87)\('` with `--emax 1` (5 subentries: Joki 1955 and
  resonance parameters), `'37-RB-' --process '' --emax 1` (40:
  scattering lengths, absorption, resonances, single points),
  `'RUBIDIUM' --process ''` (8, nothing more). Joki et al. is the only set
  of Rb total cross sections in the thermal range.
- Phonons: phonondb has no entry for Rb (the NIMS Materials Data
  Repository and the archived listing of the Kyoto phonondb were searched,
  elemental metals such as Al are absent too), and the Materials Project
  has no phonons for mp-70. Own DFT was not done (see Open issues).

## Structure

bcc (Im-3m), Rb at (0,0,0), a=5.700 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is the one at 120K of Landolt-Boernstein III/13a (1981).
It is the distribution of Copley and Brockhouse 1973 from their force
constants fitted at 120K: the constants of their Table 2, with a
Born-von Karman model on a fine q-mesh (`scripts/bvk.py`), give the same
curve (mean phonon energy 3.883 against 3.887 meV, first moment 0.939
THz as in the paper, dotted line below). The models reproduce the
measured zone boundary phonons (Table 1 of the paper):

| | H | N (L) |
| --- | --- | --- |
| 120K: model, measured [THz] | 1.325, 1.32 | 1.488, 1.465 |
| 205K: model, measured [THz] | 1.257, 1.24 | 1.422, 1.41 |

Curves for room temperature, all judged against the evaluated entropies
of Alcock et al. 1994 (no measured msd of Rb was found). This quick fix
keeps the first (see `docs/process.md`):

- the 120K curve of NCrystal 4.4.6 (kept).
- the VDOS from the force constants fitted at 205K (the highest
  temperature measured, Rb melts at 312K), in
  `output/Rb_sg229_205K.ncmat`, shown by default on the validation
  page.
- the 205K curve with energies scaled by 0.949, extrapolating the change
  of the mean phonon energy of the models from 120 to 205K (-5.0%) to
  293K.
- the 120K curve with energies scaled by 0.932, to match the entropy at
  298.15K (an empirical fix).

![VDOS](results/plots/vdos.svg)

Cv against Cp minus the electronic part gamma T, and the entropy against
the measured one (as S changes by -3R per unit change of the mean ln(E)
of the phonons, the difference gives the mean shift of the phonon
energies the measurements imply at each temperature, bottom panel):

![Heat capacity and entropy](results/plots/thermo.svg)

Phonon energies implied by the entropy, relative to each curve:

| T [K] | 10 | 50 | 120 | 200 | 280 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (120K) | +1.5% | +3.1% | +1.1% | -2.0% | -5.9% | -7.1% |
| 205K | +3.6% | +8.4% | +6.7% | +3.7% | -0.2% | -1.4% |
| 205K extrapolated to 293K | +5.3% | +13.3% | +11.9% | +8.9% | +5.0% | +3.8% |
| 120K curve scaled to the entropy at 298.15K | +3.7% | +9.7% | +8.1% | +5.1% | +1.2% | 0.0% |

The 120K curve is right near 150K, close to the temperature of its force
constants. The 205K curve is not right at 205K by the entropy, but near
room temperature: it is 4% softer than the entropy implies at 200K. Yet
it fits the phonons measured at 205K within 2.0% rms (see the dispersion
below), so the phonons measured at 205K are softer than the entropy
implies there: by the mean ln(E) of the force constants, 5.4% below
those at 120K, against 1.9% from the entropy at 200K. Fewer phonons were
measured at 205K, with larger errors, and the entropy weighs all modes,
so the two do not settle which is right. Extrapolating the 205K curve
further makes it 4% too soft at 298K.
At 298.15K the 205K curve is within 1.4%, as close as the empirical
scaling of the 120K curve, with the shape of measured phonons:

![msd](results/plots/msd.svg)

| msd at 293.15K [Aa^2] | |
| --- | --- |
| NCrystal 4.4.6 (kept) | 0.1761 |
| 205K | 0.2131 |
| 205K extrapolated to 293K | 0.2367 |
| 120K curve scaled to the entropy at 298.15K | 0.2029 |
| model of Sears and Shelley 1991 (from the 120K distribution) | 0.1680 |

Phonon dispersion (`plot_dispersion` in `scripts/plots.py`): the
frequencies of Table 1 of Copley and Brockhouse at 120 and 205K against
the branches of their force constants at 120K (behind the kept curve)
and 205K (behind the candidate), along the three symmetry axes and two
lines off them (from H to N along [zeta,zeta,1], from N through P to N
along [1/2,1/2,zeta]). The polarisations of the printed branches are
fixed by symmetry on all five lines (checked as eigenvectors). Repeats
of a measurement at a symmetry point (asterisk in the table, 20 rows at
each temperature, 17 at 205K) count once:

![Dispersion](results/plots/dispersion.svg)

Branches over measured frequencies minus 1, mean (rms), all lines:

| Measured at | 12K (37 points) | 85K (31) | 120K (94) | 205K (29) |
| --- | --- | --- | --- | --- |
| force constants at 120K | -3.6% (4.5%) | -1.0% (3.0%) | +0.1% (2.1%) | +6.9% (7.6%) |
| force constants at 205K | -8.8% (9.4%) | -6.9% (7.6%) | -5.9% (7.6%) | +0.6% (2.0%) |

The measured phonons soften on heating: by 3.7% from 12 to 120K and by
6.9% from 120 to 205K at the measured points (mean ln(E) of the force
constants: +2.1% at 12K, +0.5% at 85K and -5.4% at 205K against 120K).
The entropy implies +3.0% at 20K, +2.3% at 80K and -1.9% at 200K against
the 120K curve: it agrees at 12K, but implies less softening from 85 to
205K than the phonons. At 205K the kept curve gives Bragg cross sections
24% above those of the 205K curve (1 Aa wavelength), which matches the
phonons there. Off the symmetry axes (26 points at 120K, 3 at 12K, none
at 85 and 205K) the 120K branches are within 1.5% rms. The median error
of the measured frequencies is 2.4%.

The model of Sears and Shelley (and the B of Peng et al. 1996, from the
same VDOS) rests on the 120K distribution, so it is not an independent
check. Against the proposal: Copley and Brockhouse note that the factor
Q^2 exp(-BQ^2/8pi^2) of their intensities peaks at Q=2.6(2pi/a) at 205K,
which implies B=8pi^2/Q^2, i.e. a msd of about 0.12 Aa^2 (5% uncertain
from the two digits). The 120K curve gives 0.123 at 205K, the 205K one
0.149. They do not say how B was obtained (probably from a model), so
this is a weak check. For the 205K curve: the entropy, a measurement, at
room temperature, with phonons as measured. Against: it is too soft at
low temperatures, where the 120K curve is better. Re-evaluating the
dynamics is outside a quick fix: the curve is kept (see Open issues).

Trade-off by temperature (`tradeoff` in `scripts/plots.py`), as for
K_sg229: the kept curve scaled at each temperature to the entropy of
Alcock et al. serves as an estimate of the phonons there.

| T [K] | 20 | 80 | 150 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| energies from the entropy | x1.030 | x1.023 | x1.000 | x0.981 | x0.958 | x0.932 |
| msd, kept / 205K / from entropy [Aa^2] | 0.0142 / 0.0167 / 0.0135 | 0.0486 / 0.0588 / 0.0464 | 0.0904 / 0.1094 / 0.0903 | 0.1203 / 0.1457 / 0.1251 | 0.1503 / 0.1820 / 0.1636 | 0.1791 / 0.2170 / 0.2064 |
| Bragg at 1 Aa, kept | -3.6% | -4.6% | -0.1% | +4.5% | +10.3% | +18.4% |
| Bragg at 1 Aa, 205K | -15.2% | -21.8% | -18.9% | -15.8% | -11.8% | -5.9% |
| Bragg at 2 Aa, kept | -1.3% | -3.1% | -0.1% | +4.3% | +10.1% | +18.3% |
| Bragg at 2 Aa, 205K | -5.7% | -15.9% | -17.6% | -15.4% | -11.7% | -5.9% |

The kept curve is better below about 270K, the 205K curve near room
temperature. No measured msd of Rb tests this.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Joki et al. 1955 (EXFOR 11443004, 0.02 to 5
  eV), 13% below the file (mean 0.865, scatter 0.030 below 1 eV, 0.855
  from 1 to 5 eV), treated as K_sg229 treats the potassium data of the
  same work (9% above). In this range the cross section hardly depends
  on the VDOS. About half of the offset may come from NCrystal's element
  data (element data audit of the manager, December 2026): the
  incoherent cross section of Rb, 0.5 b, is the estimate of Sears 1992,
  while Koester, Knopf and Waschkowski 1981 (EXFOR 21842) measured a free
  coherent cross section of 6.26(4) b and an incoherent one of about 0
  (Mughabghab 2018: sigma_coh 6.25(4) b). With 0 b (`atomdb` cfg,
  `joki_incoherent` in `scripts/plots.py`) the scattering is 6.17 b at 1
  eV instead of 6.66 b, the total at 1 meV 3.80 b instead of 4.38 b, and
  Joki et al. are 0.931 of the file below 1 eV and 0.922 from 1 to 5 eV.
  The rest is probably from the sample (not described in EXFOR). The
  file keeps NCrystal's element data: a question for the maintainer
  (`open.json`).
- heat capacity (Cp) and entropy adopted by Alcock et al. 1994 (Table
  5.5, 5 to 298.15K, an evaluation, shown as calculated), with the
  electronic part gamma=2.61(5) mJ/(K^2 mol) subtracted.
- the VDOS (no measured spectrum).
- the 205K curve as a data file shown by default, with the trade-off in
  numbers in the summary, its reason and the comments.
- the phonon dispersion of Copley and Brockhouse 1973 in three plots:
  along the symmetry axes at 120K (the force constants at 120K by
  default, the data at 12, 85 and 205K and the force constants at 205K
  on request) and at 205K (the reverse), and off the axes at 120K.

Missing: any total cross section of a described Rb sample, Bragg edge or
diffraction data that test the cell, a measured Debye-Waller factor (none
found, so no msd plot).

![EXFOR](results/plots/xs_exfor.svg)

Heat capacity against NIST-JANAF (Rb-002, 100 to 300K): -4.1%, -9.6%,
-13.3% and -19.9% at 100, 200, 250 and 298.15K (205K curve: the same
within 0.2%). Most of it is Cp-Cv (thermal expansion, as for K), which
Cv cannot test (the entropy does):

![Heat capacity](results/plots/heatcapacity.svg)

The files of NCrystal 4.4.6 and of `results/` at 293.15 and 77K: the
Bragg edges move by 1.7%, the cross sections per atom are otherwise the
same (same VDOS):

![Cross sections](results/plots/xs.svg)

## Open issues

- The VDOS curve is too stiff for room temperature (phonon energies 7%
  too high at 298K, from evaluated entropies). Options: keep it (done,
  with a note in the header), the 205K curve of Copley and Brockhouse
  (right entropy near room temperature, too soft below 200K by the
  entropy, but fitting the phonons measured at 205K, where the kept
  curve is 6.9% too stiff), or scale
  the 120K curve to the entropy at 293K (empirical). Proposed: keep it in
  this quick fix, and settle the room temperature VDOS of K, Rb and Na
  together in a full pass (question in `open.json`).
- No measured Debye-Waller factor of Rb was found (searched in December
  2026, Crossref and OpenAlex): the only values (Sears and Shelley 1991,
  Peng et al. 1996) are calculated from the 120K curve. Copley 1973
  (Can. J. Phys. 51, 2564, anharmonic calculations of the phonon
  self-energy and the heat capacity) was not read in detail: a
  calculation, it would not decide between the curves.
