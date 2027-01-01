# Na_sg229

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Na_sg229.ncmat of NCrystal 4.4.6 (`matutils.with_header`).

## Summary

Changes of `results/Na_sg229.ncmat` against Na_sg229.ncmat of NCrystal
4.4.6:

- **Header**: title with formula, cubic and space group (was "Sodium
  (bcc)"), phase range 35 to 371K with the martensitic transformation
  below (Alcock et al. 1994), the structure reference in the "Structure
  converted from:" form with its COD address and the cell temperature
  (AMCSD 0011223 and the "additional reference" COD 9008545 are the same
  entry, cited once), COD 9011002 (Barrett 1956, 78K) and the Materials
  Project entry mp-127 as compatible, the VDOS reference with its chapter
  (Schober and Dederichs, pp. 92-96) and a DOI address (ISBNs dropped),
  notes on thermal expansion and on the phonon softening at room
  temperature (numbers below), and that the site is isotropic. Lines of
  at most 80 characters (two had 81).
- **Data**: unchanged (cell a=4.2906 Aa, density 0.9666 g/cm3, VDOS).
  Cross sections and Bragg edges are those of NCrystal 4.4.6, so no
  `nctest_reason`.

Not changed: the VDOS curve (phonons at 90K), too stiff at room
temperature. The maintainer decided to keep the curve, and to settle a
room temperature VDOS for K, Rb and Na together in a later full pass. For
that pass, `output/Na_sg229_bvk296.ncmat` has the VDOS of the force
constants measured at 296K by Millington and Squires 1971: the only curve
that agrees at room temperature with both the measured msd (0.104 against
0.100(3) Aa^2) and the evaluated entropy (energies within 0.8%), but too
soft below about 250K. It reproduces the phonons measured at 296K that it
was fitted to (rms 0.086 THz, digitised from the figures of the
publication). It is shown by default on the validation page, the
curve scaled to the entropy at 298K as extra (see `open.json`).

## Review of the existing file

- Structure: COD 9008545 (Wyckoff 1963, AMCSD 0011223) has a=4.2906 Aa at
  293K, Na at (0,0,0), as the file (density 0.9666 g/cm3). Alcock et al.
  1994 (Table 1.1) adopt 0.4291 nm at 298K. COD 9011002 (Barrett 1956,
  78K) has a=4.235 Aa (-1.3%): listed as compatible, with its temperature
  in the header. mp-127 (DFT) has a=4.2081 Aa (-1.9%), same pattern
  (Bragg cross sections 7.1% apart on average from 0.5 to 7 Aa, from the
  cell alone): listed as compatible.
- Header: as listed above. The VDOS chapter (Crossref): H. R. Schober and
  P. H. Dederichs, "Na", Landolt-Boernstein III/13a (1981) pp. 92-96,
  https://doi.org/10.1007/10201666_28. Its maximum, 15.85 meV, is that of
  the 90K density of states used by Sears and Shelley 1991 (nu_m 3.84
  THz).
- Phase data (Alcock et al. 1994, checked against the PDF): beta (bcc)
  from the martensite start temperature Ms of 35K to melting at 370.95K.

## Sources

- COD 9008545, 9011002 (CC0), mp-127 (CC BY 4.0).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): adopted Cp and S of Na
  from 5 to 298.15K (Table 3.9, 18 rows typed into `scripts/plots.py`,
  checked against the page image), gamma=1.36(4) mJ/(K^2 mol) (section
  3.6), phase data (Table 1.1). NIST-JANAF Na-002 agrees in Cp within 0.2%
  from 100 to 300K, and is 0.7 to 1.6% higher in S.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: B=7.9(2) Aa^2 at
  293K (Table 1), from two X-ray studies (Kumar, Valvoda and Viswamitra
  1971, Field and Medlin 1974, Table 2).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model fitted
  to a 90K density of states (6.6(2) Aa^2 at 293K), and p. 445, where Na
  is named as the case where anharmonicity explains the gap to the
  measurement.
- EXFOR 11443002 (Joki, Miller and Evans 1955, 0.02 to 10.6 eV, no sample
  description) and 21281003 (Hodgson et al. 1952, from 1.27 eV, vacuum
  distilled metal): total cross sections (EXFOR search of the triage).
- Phonons: phonondb has no elemental metals, the Materials Project no
  phonons for mp-127 (triage).
- A. J. Millington and G. L. Squires, J. Phys. F 1 (1971) 244,
  https://doi.org/10.1088/0305-4608/1/3/306: Born-von Karman force
  constants to fifth neighbours (Table 1, p. 248, in
  `input/millington1971_table1.csv`) fitted to about 600 phonons measured
  by cold neutron time of flight on two single crystals at 296K, with and
  without the constraint of the elastic constants of Daniels 1960 (not
  printed there), and fitted to the phonons of Woods et al. 1962 at 90K.
  Cell 4.29 Aa at 20C (Table 2). Two misprints in Table 1: the second
  element of neighbour 2 is printed xy, which vanishes by symmetry for the
  (2,0,0) neighbour, so it is yy, and neighbour 4 yy at 296K with
  constraints is printed 58 without sign, taken as -58, as the measured
  phonons confirm (see Dynamics). The units are printed "dynes cm^-2" for
  dyn/cm. Figs. 2 to 6 (pp. 245 to 247): the phonons at 296K along [z00],
  [zz0], [zzz], 18 deg from [100] in the (001) plane and 45 deg from [001]
  in the (1-10) plane (the caption says 45 deg to [110], the same
  direction), interpolated by the authors from their measurements, in
  figures only: digitised by script from the PDF, 193 points
  (`input/millington1971_fig2-6.csv`, two independent readings, rms
  difference 0.0035 THz).

## Structure

bcc (Im-3m), Na at (0,0,0), a=4.2906 Aa at 293K. The site is cubic
(m-3m): displacements are isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

Curves compared (this quick fix keeps the first, see `docs/process.md`):

- the 90K curve of NCrystal 4.4.6 (Landolt-Boernstein, kept), mean energy
  10.59 meV.
- the VDOS of the force constants at 296K of Millington and Squires 1971
  (constrained column of their Table 1), calculated with
  `ncdataprep.bvk` on a 192^3 mesh, in `output/Na_sg229_bvk296.ncmat`,
  shown by default on the validation page, mean energy 9.93 meV.
- the 90K curve with its energies scaled by 0.937, to fit the entropy at
  298.15K, in `output/Na_sg229_scaled.ncmat`, shown on the validation page
  as extra, mean energy 9.92 meV.

Force constants of Millington and Squires and the elastic constants
(long wave limit, a=4.29 Aa) they give, against the 90K curve:

| Table 1 column | C11 | C12 | C44 [1e11 dyn/cm2] | top [meV] | msd at 293K [Aa^2] |
| --- | --- | --- | --- | --- | --- |
| 296K, constrained, 4yy = -58 | 0.712 | 0.621 | 0.417 | 15.21 | 0.1044 |
| 296K, constrained, 4yy = +58 as printed | 0.958 | 0.218 | 0.821 | | |
| 296K, unconstrained | 0.743 | 0.745 | 0.485 | | |
| 90K (phonons of Woods et al. 1962) | 0.942 | 0.728 | 0.586 | 15.83 | 0.0806 |
| 90K curve of the file | | | | 15.85 | 0.0808 |

With +58 the constrained model would have C11-C12 four times that of the
unconstrained and 90K models, and C44 70% above them: the minus sign is
lost in print. The unconstrained model is marginally unstable (C11-C12
slightly negative), which is presumably why the authors constrained it.
The 90K force constants reproduce the curve of the file (top within 0.1%,
msd within 0.3%), as they should (the same phonons of Woods et al.).

Against the phonons measured at 296K (Figs. 2 to 6 of Millington and
Squires, digitised): calculated minus measured frequencies, rms by
direction and branch [THz], the rms and mean of all, and the scale of the
calculated frequencies that fits best (`plot_dispersion` in
`scripts/plots.py`). Branches by polarisation, from the eigenvectors: on
the axes L along the wave vector and T across it, each T point matched to
the nearer T branch (the two differ only along [zz0]). Off the axes (Fig.
5: 18 deg, Fig. 6: 45 deg) the mode polarised normal to the plane of the
measurement has no cross section (p. 247), so filled points are matched to
the upper and open ones to the lower of the other two modes. Taking instead
the mode with the largest longitudinal part puts the two filled points of
Fig. 6 beyond the zone boundary (|q|a/2pi 1.26 and 1.39) on the mode
normal to the plane, about 0.9 THz above them.

| Table 1 column | [z00] L | [z00] T | [zz0] L | [zz0] T | [zzz] L | [zzz] T | 18 deg L | 18 deg T | 45 deg L | 45 deg T | all | mean | scale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| points | 19 | 14 | 26 | 12 | 23 | 16 | 32 | 25 | 13 | 13 | 193 | | |
| 296K, constrained, 4yy = -58 | 0.145 | 0.066 | 0.083 | 0.045 | 0.077 | 0.076 | 0.081 | 0.077 | 0.094 | 0.069 | 0.086 | -0.038 | 1.018 |
| 296K, constrained, 4yy = +58 | 0.151 | 0.321 | 0.113 | 0.503 | 0.225 | 0.318 | 0.141 | 0.306 | 0.184 | 0.427 | 0.268 | +0.218 | 0.897 |
| 296K, unconstrained | 0.125 | 0.063 | 0.067 | 0.114 | 0.076 | 0.071 | 0.060 | 0.080 | 0.085 | 0.075 | 0.082 | -0.017 | 1.007 |
| 90K | 0.136 | 0.127 | 0.116 | 0.081 | 0.161 | 0.188 | 0.132 | 0.113 | 0.156 | 0.168 | 0.139 | +0.112 | 0.938 |
| 90K, frequencies x0.937 | 0.063 | 0.058 | 0.070 | 0.051 | 0.090 | 0.065 | 0.063 | 0.067 | 0.086 | 0.112 | 0.073 | +0.008 | 1.001 |

Near the zone boundary [THz], at the measured points (|q|a/2pi, H at 1 on
[z00] and 1.732 on [zzz], N at 0.707 on [zz0]) and at H and N:

| | measured | 4yy = -58 | 4yy = +58 | 90K |
| --- | --- | --- | --- | --- |
| [z00] L, 0.980 | 3.373 | 3.314 | 3.667 | 3.591 |
| [z00] T, 0.948 | 3.346 | 3.314 | 3.655 | 3.582 |
| [zzz] T, 1.692 | 3.338 | 3.319 | 3.666 | 3.592 |
| [zz0] T along [001], 0.621 | 2.340 | 2.334 | 2.609 | 2.523 |
| [zz0] T along [1-10], 0.612 | 0.991 | 0.955 | 1.481 | 0.939 |
| [zz0] T along [1-10], 0.663 | 0.954 | 0.980 | 1.484 | 0.951 |
| 18 deg L, 0.702 (highest measured) | 3.524 | 3.494 | 3.656 | 3.659 |
| H | | 3.316 | 3.669 | 3.593 |
| N, L (the highest frequency of each model) | | 3.669 | 3.833 | 3.829 |
| N, T along [001] | | 2.384 | 2.630 | 2.570 |
| N, T along [1-10] | | 0.987 | 1.485 | 0.954 |

The -58 reading reproduces the phonons it was fitted to, 1.8% low on
average, the printed +58 does not: its transverse frequencies are 27 to
65% too high on average per direction, the lowest branch near N by 49 and
56%, and it is 9 to 10% too high at the points nearest H and 4% at the
highest measured point. This confirms the misprint. The largest deviation
of the -58 model is for [z00] L (-0.117 THz on average). The 90K force
constants, which reproduce the curve of the file, give frequencies 7%
above those measured at 296K (best scale 0.938, +0.112 THz on average), so
the phonons of the file are too stiff at room temperature. Scaled by
0.937, the factor of `output/Na_sg229_scaled.ncmat`, they fit the 296K
phonons as well as the -58 model does (rms 0.073 against 0.086 THz): the
dispersion does not tell these two candidates apart. They differ mainly at
low energies (below), which the dispersion tests only near the origin. The
unconstrained model fits as well (rms 0.082 THz) but is marginally
unstable.

![Dispersion](results/plots/dispersion.svg)

![VDOS](results/plots/vdos.svg)

Against the tables of Alcock et al. (gamma T removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 20 | 30 | 50 | 100 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, NCrystal 4.4.6 | +15.7% | +6.5% | +1.2% | +0.5% | -2.4% | -6.3% | -8.7% | -11.5% |
| energies from entropy, NCrystal 4.4.6 | +0.1% | +0.6% | +0.9% | +0.4% | -0.1% | -2.8% | -4.6% | -6.5% |
| Cv/(Cp-gamma T)-1, 296K force constants | +62.9% | +26.7% | +12.8% | +5.7% | -1.0% | -6.0% | -8.5% | -11.4% |
| energies from entropy, 296K force constants | +0.5% | +2.5% | +4.2% | +5.6% | +6.6% | +4.4% | +2.7% | +0.8% |
| Cv/(Cp-gamma T)-1, x0.937 | +41.0% | +21.8% | +11.6% | +5.9% | -0.9% | -5.9% | -8.5% | -11.4% |
| energies from entropy, x0.937 | +0.3% | +1.7% | +3.2% | +4.6% | +5.6% | +3.5% | +1.8% | -0.1% |

The 90K curve fits up to 100K (the Cv excess at 10 and 20K concerns
the lowest energies, and the samples hold some of the close-packed phase
below 50K), and is too stiff above. The scaled curve fits at 298K and is
too soft below 200K. So is the curve of the 296K force constants, more so
at the lowest energies: its Debye temperature at 0K is 126K, against
161K (90K curve), 151K (scaled) and 150K from the Cp of Alcock et al. at
5K (less gamma T).

msd at 293K against Butt et al. (B/8pi^2 = 0.1001(25) Aa^2) and the model
of Sears and Shelley (0.0837 Aa^2):

![msd](results/plots/msd.svg)

| msd at 293K [Aa^2] | |
| --- | --- |
| NCrystal 4.4.6 (kept) | 0.0808 |
| force constants at 296K (Millington and Squires) | 0.1044 |
| x0.937 (entropy at 298.15K) | 0.0920 |
| x0.898 (needed for Butt et al.) | 0.1001 |
| model of Sears and Shelley | 0.0837 |
| measured, Butt et al. | 0.100(3) |

The kept curve is below the measured msd by 19% (7.6 standard
deviations), the scaled one by 8%. The entropy and the measured msd
differ in the softening they imply (6.5% and 10% in energy): the entropy
weighs the phonons by ln E, the msd by 1/E^2, so the low energy phonons
may soften more than the mean. The force constants at 296K confirm this:
with the same mean energy as the scaled curve (9.93 and 9.92 meV) they
have more weight at low energies and give 0.1044 Aa^2, 4.3% (1.7
standard deviations) above the measurement, while fitting the entropy at
298K within 0.8%.

Trade-off by temperature (`tradeoff` in `scripts/plots.py`): the kept
curve scaled to the entropy at each temperature as an estimate of the
phonons there, and the Bragg cross sections of the two curves at 1, 2 and
4 Aa against it:

| T [K] | 50 | 80 | 150 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| energies from the entropy | x1.004 | x1.003 | x0.987 | x0.972 | x0.955 | x0.937 |
| msd, kept / x0.937 / from entropy [Aa^2] | 0.0169 / 0.0188 / 0.0168 | 0.0240 / 0.0271 / 0.0239 | 0.0422 / 0.0479 / 0.0433 | 0.0556 / 0.0632 / 0.0588 | 0.0691 / 0.0787 / 0.0757 | 0.0822 / 0.0936 / 0.0936 |
| Bragg at 1 Aa, kept | -0.6% | -0.5% | +2.7% | +6.3% | +10.7% | +16.1% |
| Bragg at 1 Aa, x0.937 | -9.2% | -11.3% | -10.3% | -7.6% | -4.2% | 0.0% |
| Bragg at 2 Aa, kept | -0.2% | -0.2% | +1.8% | +4.8% | +9.0% | +14.4% |
| Bragg at 2 Aa, x0.937 | -3.9% | -5.6% | -7.1% | -6.1% | -3.7% | 0.0% |
| msd, 296K force constants [Aa^2] | 0.0209 | 0.0305 | 0.0543 | 0.0717 | 0.0893 | 0.1062 |
| Bragg at 1 Aa, 296K force constants | -17.4% | -21.1% | -21.6% | -19.7% | -17.1% | -13.8% |
| Bragg at 2 Aa, 296K force constants | -7.6% | -11.1% | -15.6% | -16.3% | -15.3% | -12.9% |

The kept curve is better below about 210K, the scaled one above (and
NCrystal uses 293.15K by default). With the msd of Butt et al. instead of
the entropy, the kept curve would be worse still at 293K (energies
x0.898 lower its Bragg cross section at 1 Aa by 22%, `triage.json`). The
reference of this table is the scaled curve itself at 298.15K, so it
favours scaled curves: against the measured msd the curve of the 296K
force constants is right at 293K (its Bragg cross sections are 25.7%,
23.8% and 11.4% below those of the kept curve at 1, 2 and 4 Aa, those of
the curve matching the msd 22% at 1 Aa). Total cross sections at 293.15K:
the scaled curve changes them by -0.6 to +0.3% below the Bragg cut-off
(6.07 Aa) and +1.1 to +1.2% beyond it, the curve of the 296K force
constants by -1.3 to +0.8% and +1.5 to +1.7%.

Compared with K_sg229 and Rb_sg229: the same problem (curves of phonons
at 9K, 120K and 90K, too stiff at room temperature), presented the same
way (header numbers, one alternative shown by default, a question). The
differences: Na's curve fits the entropy up to 100K (K's from 20 to
100K, Rb's near 150K), Na has a precise measured msd (2.5%, K 17%, Rb
none) which the kept and the scaled curves miss, and the alternative for Na is scaled to the
entropy (K: to measured phonon shifts at 299K, Rb: force constants at
205K). The candidate room temperature VDOS for the full pass is built
from the force constants measured at 296K by Millington and Squires 1971 (first
and second neighbour constants also in Table 3 of Copley and Brockhouse
1973) and checked against the entropy and the msd of Butt et al. (above):
it fits both at room temperature. K, Rb and Na remain to be decided on
the same footing.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Joki et al. 1955 (mean ratio to the file 1.090
  at 0.01-0.1 eV, 1.076 at 0.1-1 eV, 1.073 at 1-12 eV, scatter 3%, a flat
  offset as for K (+9%) and Rb (-13%) of the same work) and of Hodgson et
  al. 1952 (0.991 at 1.27-12 eV, scatter 8%).
- Cp and entropy adopted by Alcock et al. 1994 (5 to 298.15K, an
  evaluation, shown as calculated), with gamma.
- B of Butt et al. 1988 at 293K.
- the VDOS (no measured spectrum).
- the curve of the 296K force constants as a data file shown by default,
  and the x0.937 curve as extra, with the trade-off in their reasons and
  in the comments.
- the phonons measured at 296K by Millington and Squires 1971 (digitised),
  with the branches of their force constants at 296K (4yy = -58, tied to
  the data file of those force constants) and, as extra, at 90K.

Missing: measured msd at other temperatures, the phonons measured at 90K
(Woods et al. 1962, not held), Bragg edge data.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too stiff at room temperature. Decided with the
  maintainer: keep it, and settle a room temperature VDOS for K, Rb and
  Na together in a later full pass. The candidate for Na is the VDOS of
  the force constants of Millington and Squires 1971 at 296K
  (`output/Na_sg229_bvk296.ncmat`), see the question in `open.json`.
- The phonons at 296K of Millington and Squires 1971 are printed only in
  figures: digitised by script (`input/millington1971_fig2-6.csv`). A
  table of them, if one was ever published, would replace the points.
