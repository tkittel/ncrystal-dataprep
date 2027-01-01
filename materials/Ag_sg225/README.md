# Ag_sg225

A quick fix (see `docs/process.md`) of the header of
`results/Ag_sg225.ncmat`, whose data lines are those of Ag_sg225.ncmat of
NCrystal 4.4.6 (`matutils.with_header`). Proposed for a decision of the
maintainer: `output/Ag_sg225.ncmat`, the same cell with the VDOS of the
Born-von Karman model of Kamitakahara and Brockhouse 1969 (see Force
constants). The validation page is written for that file.

## Summary

Changes of `results/Ag_sg225.ncmat` against Ag_sg225.ncmat of NCrystal
4.4.6:

- **Header**: title with formula, fcc, cubic and space group (was
  "Silver (Ag)"), phase range 0 to 1235K (melting at 1234.93K, the
  freezing point of silver of ITS-90), the structure reference in the
  "Structure converted from:" form with its COD address (AMCSD 0011135
  and the "additional reference" COD 9008459 are the same entry, so it is
  cited once), the Materials Project entry mp-124, the full author list
  of Hart et al. 2017 (was "Gus L.W. Hart, et. al.", 11 authors), a note
  that the VDOS is a 0K PBE calculation and too soft (numbers below),
  that the site is isotropic, and that the Ag-109 resonance is not
  modelled. Lines of at most 80 characters (two had 86 and 81).
- **Data**: unchanged (cell a=4.0862 Aa, density 10.5013 g/cm3, VDOS).
  Cross sections and Bragg edges are those of NCrystal 4.4.6, so no
  `nctest_reason`.

Not changed in `results/`: the VDOS curve, which is too soft by 7 to 9%
in energy (see Dynamics). Proposed in its place (`output/Ag_sg225.ncmat`,
`open.json`): the VDOS of the force constants of Kamitakahara and
Brockhouse 1969, although no candidate passes all checks:

- it fits the phonons of Drexel 1972 within 0.147 THz (rms) and the
  entropy within 0.2% at 298 K, 2.6% from 100 K and 4.9% from 50 K (the
  file of NCrystal 4.4.6: 4 to 19%),
- but its Cv is above the measured Cp by 1.8, 4.5, 8.0, 6.3 and 2.7% at
  5, 10, 20, 30 and 50 K (phonons of room temperature), and its msd at
  293 K, 0.00899 Aa^2, is 10.2% below Butt et al. 1988 (1.5 times the 7%
  typical error that Sears and Shelley 1991 give for such values) and
  2.9% below the model of Sears and Shelley.

## Review of the existing file

- Structure: COD 9008459 (Wyckoff 1963, the AMCSD 0011135 entry, as its
  CIF says) has a=4.0862 Aa, Ag at (0,0,0), as the file. Density 10.5013
  g/cm3. mp-124 (DFT) has a=4.1044 Aa (+0.45%), same pattern (Bragg cross
  sections 2.0% apart on average from 0.5 to 6 Aa, from the cell alone).
  Listed as compatible.
- Header: the title lacked formula and space group, there was no phase
  range, the AMCSD entry had no address and was cited twice, there was no
  Materials Project entry, and the VDOS reference had no full author list.
  The paper (checked against the PDF): G. L. W. Hart et al., Acta Mater.
  124 (2017) 325, 11 authors as on Crossref. Its section 7.1 (the triage
  says 8.1) describes the phonons: VASP, GGA-PBE, direct method in 64-atom
  cells, force constants up to the seventh neighbour shell, relaxed
  lattice parameter 0.41594 nm. Fig. 6 shows the normalised phonon DOS of
  fcc Ag and Pt.
- The VDOS was digitised by hand. Its low energy start is irregular (a
  bump of 0.005 at 0.6 meV, then 0.0001 to 0.0002 at 0.87 to 1.13 meV, as
  the triage says), which matters little next to its overall softness.

## Sources

- COD 9008459 (CC0), mp-124 (CC BY 4.0).
- G. T. Furukawa, W. G. Saba and M. L. Reilly, NSRDS-NBS 18 (1968),
  https://doi.org/10.6028/NBS.NSRDS.18: selected Cp and S of silver from 1
  to 300K (Table 4, 18 rows typed into `scripts/plots.py`, checked against
  the page), selected electronic coefficient gamma=0.650(5) mJ/(K^2 mol)
  (Fig. 3). An evaluation of the calorimetry in the literature.
- D. R. Smith and F. R. Fickett, J. Res. Natl. Inst. Stand. Technol. 100
  (1995) 119, https://doi.org/10.6028/jres.100.012: a compilation. Table 7
  (p. 125): Cp of 99.999% silver from 3 to 30 K measured by D. L. Martin,
  Phys. Rev. 141 (1966) 576, https://doi.org/10.1103/PhysRev.141.576,
  with the calorimetric Debye temperature (226.6 K at 3 to 5 K). Table 9 (p. 128): adiabatic elastic constants
  from 0 to 300 K of Neighbours and Alers 1958. In
  `input/smith1995_table7.csv` and `input/smith1995_table9.csv` (two
  independent transcriptions, Table 9 checked against the page). Its
  Table 8 is Furukawa et al. 1968, already used.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: recommended
  B=0.79(2) Aa^2 at 293K (Table 1).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model of the Debye-Waller
  factor fitted to a phonon DOS from measured dispersion (Table 1). On
  p. 441 they put the average error of the values compiled by Butt et al.
  at 7% (many above 10%), against the 2.5% bracket of Ag.
- EXFOR 11762003 (Allen 1954), 11139004 (Havens 1946), 31550002 (Kim
  2004), 11947002 (Wood 1956), 30852002 (Shin 2018): total cross sections,
  as on the validation page of NCrystal 4.4.6 (EXFOR search of the triage).
- W. Drexel, Z. Physik 255 (1972) 281, https://doi.org/10.1007/BF01392533:
  phonons of silver at room temperature by time of flight (Table 1, 54
  phonons along [001], [011] and [111]) and the force constants of
  Born-von Karman models with 1 to 4 neighbour shells fitted to them
  (Table 2, units printed as "10^3 dyn cm", meant 10^3 dyn/cm). In
  `input/drexel1972_table1.csv` and `input/drexel1972_table2.csv`. Three
  printed values of Table 1 can not be right (checked on the page) and
  are left out: [011] T2 0.123 at q = 0.950 1/Aa (neighbours 1.16 and
  1.73), [111] T 10.8 at q = 0.860 (neighbours 1.08 and 1.36), and [111]
  T q = 1.117 after 1.180.
- D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50
  (1972) 2915, https://doi.org/10.1139/p72-385: force constants of an
  eighth neighbour Born-von Karman model of silver, Table 5, compared
  there with those of Pt, Pd, Cu and Ni (the paper does not say where
  those of Ag come from). In `input/dutton1972_table5.csv`. Probable
  misprint (checked on the page): 7YZ of Ag is printed 0, while
  constraint [3] under Table 4, 3(7YZ) = 7XY, gives 44/3 with 7XY = 44
  (Pt, Pd and Cu meet it within 1 dyn/cm, and the other constraints hold
  for Ag). With 44/3 the rms is 0.147 THz as printed, Cv rises from +1.1%
  to +2.8% at 5 K (Debye temperature 223.4 K against 225.7 K) and the
  msd by 0.3%. Used as printed.
- W. A. Kamitakahara and B. N. Brockhouse, Phys. Lett. A 29 (1969) 639,
  https://doi.org/10.1016/0375-9601(69)91142-6: phonons at 296 K (figure
  only, 68 points) and fourth neighbour force constants fitted to them,
  Table 1 (p. 639), in `input/kamitakahara1969_table1.csv` (two
  independent transcriptions, checked against the page). The sign of 3YZ,
  -0.005(12) 10^4 dyn/cm, is printed as a dot. The errors are not defined.
  The authors disagree with the time of flight results of Drexel at high
  frequencies.
- Phonons: phonondb has no elemental metals, and the Materials Project
  has no phonons for mp-124 (triage). No own calculation (quick fix).

## Structure

fcc (Fm-3m), Ag at (0,0,0), a=4.0862 Aa (room temperature, Wyckoff 1963).
The site is cubic (m-3m): displacements are isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curve (mean energy 12.77 meV, 0.52 to 20.30 meV) is a harmonic
calculation at 0K at a cell 1.8% too large, so its phonons are too soft.
Against Furukawa et al. (electronic part removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 5 | 10 | 20 | 30 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | +29.1% | +31.0% | +31.4% | +22.4% | +10.8% | +3.0% | -1.2% | -3.0% |
| phonon energies from entropy | +17.5% | +9.6% | +9.4% | +9.7% | +9.6% | +9.3% | +8.4% | +7.2% |

A harmonic Cv above the measured Cp is wrong, and it is so up to 150K.
The entropy implies energies 7 to 9% higher from 100 to 298K.

msd at 293K: file 0.01089 Aa^2, Butt et al. 0.0100(3) Aa^2 (file 8.8%
above, 1.3 times the 7% typical error of such values given by Sears and
Shelley, 3.5 times the bracket), Sears and Shelley 0.00926 Aa^2 (file
17.6% above), proposed file 0.00899 Aa^2:

![msd](results/plots/msd.svg)

Effect of the softness (`effect` in `scripts/plots.py`), with the
energies of the curve scaled to the entropy at:

| entropy at | 50K | 100K | 200K | 298.15K |
| --- | --- | --- | --- | --- |
| energy scale | 1.096 | 1.093 | 1.084 | 1.072 |
| msd at 293.15K [Aa^2] | 0.00910 | 0.00915 | 0.00929 | 0.00950 |
| Bragg at 0.5 / 0.8 / 1 / 2 Aa, 293.15K | +20.1 / +15.5 / +11.3 / +3.4% | +19.4 / +15.0 / +10.9 / +3.3% | +17.6 / +13.6 / +10.0 / +3.1% | +15.0 / +11.7 / +8.6 / +2.7% |

Total cross sections change by at most 0.04% (absorption dominates). The
scaled curves are 5 to 9% below the measured msd (0.0100 Aa^2): a single
scale does not fit both the low temperature heat capacity and the room
temperature msd, so a curve from the measured dispersion is compared
below.

### Force constants fitted to the measured dispersion

The models of Drexel 1972 (Table 2), of Table 5 of Dutton et al. 1972
and of Kamitakahara and Brockhouse 1969 are computed with
`ncdataprep.bvk` (64^3 mesh), the last also as the proposed data file
`output/Ag_sg225.ncmat` (192^3 mesh). Debye temperatures at 0 K are
those of the E^2 law below the first point of the curve, of the data
files and of curves of the models on a 128^3 mesh (192^3 gives the same
within 0.1 K for the models of Dutton et al. and of Kamitakahara and
Brockhouse).
Against the 51 phonons of Drexel (nearest branch), Furukawa et al. less
gamma T, and Butt et al. (msd 0.0100(3) Aa^2 at 293 K):

| | file | Drexel, 1 shell | 2 | 3 | 4 | Dutton et al., 8 | Kamitakahara, 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rms, phonons [THz] | | 0.178 | 0.175 | 0.186 | 0.170 | 0.147 | 0.147 |
| Cv/(Cp-gamma T)-1, 5 K | +29.1% | +38% | +51% | +189% | -25% | +1.1% | +1.6% |
| 10 K | +31.0% | +45% | +57% | +108% | -19% | +4.5% | +4.5% |
| 20 K | +31.4% | +40% | +45% | +44% | -4.3% | +7.6% | +8.0% |
| 30 K | +22.4% | +26% | +27% | +23% | 0.0% | +5.6% | +6.3% |
| 50 K | +10.8% | +12% | +12% | +9.0% | +0.5% | +2.2% | +2.7% |
| 100 K | +3.0% | +3.1% | +3.0% | +2.2% | 0.0% | +0.3% | +0.5% |
| 298.15 K | -3.0% | -3.0% | -3.0% | -3.1% | -3.4% | -3.4% | -3.3% |
| S/S-1, 20 K | +33% | +44% | +52% | +72% | -10% | +6.7% | +6.8% |
| 100 K | +10.5% | +12% | +12% | +11% | -0.1% | +2.2% | +2.6% |
| 298.15 K | +4.0% | +4.6% | +4.7% | +3.9% | -1.0% | 0.0% | +0.2% |
| Debye temperature at 0 K [K] | 143.8 | 204.9 | 198.6 | 135.0 | 251.9 | 225.7 | 225.7 |
| msd at 293.15 K [Aa^2] | 0.01089 | 0.01073 | 0.01104 | 0.01304 | 0.00818 | 0.00895 | 0.00898 |

The model of Kamitakahara and Brockhouse is a fit to their own 68
phonons at 296 K, while the paper of Dutton et al. does not say where
its constants of Ag come from. The two agree within 0.7% in Cv from 10
to 298 K, 0.4% in entropy and 0.3% in msd, so the documented one is the
candidate in `output/`. With 3YZ = +0.005 instead of -0.005 the rms is
the same and Cv changes little from 20 K (+8.5% against +8.0% at 20 K,
+6.4% against +6.3% at 30 K, the same from 50 K), but it rises at 10 K
and below (+6.8% against +4.5% at 10 K, +5.2% against +1.6% at 5 K,
Debye temperature 222.9 K against 225.7 K and the measured 226.6 K): the
negative sign, as read, agrees better.

The models of Drexel, with the constants rounded to 0.1 N/m as printed,
are poor at low energies: with 1 to 3 shells the transverse branches are
too soft near q = 0 (the third shell model is nearly unstable), with 4
shells too stiff. The models of Dutton et al. and of Kamitakahara and
Brockhouse fit the phonons best, and are far closer to the calorimetry
than the file: their entropy agrees within 0 to 2.6% from 100 to 298 K,
but their harmonic Cv is 4 to 8% above the measured Cp from 10 to 30 K,
as expected of phonons measured at room temperature (softer than at low
temperature). Their msd at 293 K is 10 to 11% below Butt et al. (4.0
times the 2.5% bracket, a spread of five studies, but 1.5 times the 7%
typical error that Sears and Shelley give for such values), and 3% below
the model of Sears and Shelley. Their entropy at 298 K is within 0.2%.
No candidate passes all checks. The model of Kamitakahara and
Brockhouse is proposed as the best (`output/Ag_sg225.ncmat`, 192^3 mesh:
Cv +1.8, +4.5, +8.0, +6.3, +2.7% at 5, 10, 20, 30, 50 K, entropy +0.2%
at 298 K, msd 0.00899 Aa^2), with the trade-off in `open.json`.

![Dispersion](results/plots/dispersion.svg)

### Low temperatures and the elastic limit

The Cp of Martin 1966 (Smith and Fickett, Table 7) agrees with the
evaluation of Furukawa et al. within 0.8% from 5 to 30 K. Less gamma T,
Cv/(Cp-gamma T)-1:

| T [K] | 3 | 5 | 10 | 15 | 20 | 25 | 30 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| file | +54% | +30% | +31% | +34% | +31% | +27% | +22% |
| Dutton et al., Table 5 | +1.4% | +2.1% | +4.4% | +7.5% | +7.2% | +6.5% | +5.6% |
| Kamitakahara and Brockhouse | +2.0% | +2.6% | +4.3% | +7.4% | +7.6% | +7.1% | +6.4% |
| the same, 3YZ = +0.005 | +5.8% | +6.2% | +6.7% | +8.6% | +8.1% | +7.4% | +6.5% |

Debye temperatures at 0 K: calorimetric 226.6 K (Martin), 227.0 K from
the elastic constants at 0 K (215.2 K at 300 K, sound velocities averaged
over 20000 directions, density of the file's cell), file 143.8 K, model
of Table 5 225.7 K (225.9 K from its slopes at q = 0.005), model of
Kamitakahara and Brockhouse 225.7 K (225.7 K from its slopes). Sound
velocities along [001], transverse and longitudinal, in m/s:

| | T [001] | L [001] | T1 [110] | L [110] | T [111] | L [111] |
| --- | --- | --- | --- | --- | --- | --- |
| elastic constants, 0 K | 2206 | 3539 | 1275 | 3970 | 1645 | 4104 |
| elastic constants, 300 K | 2096 | 3436 | 1202 | 3841 | 1558 | 3967 |
| Dutton et al., Table 5 | 2224 | 3352 | 1258 | 3821 | 1645 | 3965 |
| Kamitakahara and Brockhouse | 2218 | 3447 | 1253 | 3903 | 1639 | 4044 |

The transverse sound velocities of the models are those of silver at 0
K, 4 to 6% above those at 300 K, although the models were fitted to
phonons measured at room temperature. In elastic
constants (slopes at q = 0.005), the model of Kamitakahara and
Brockhouse has C11 124.8, C12 91.8, C44 51.7 GPa and (C11-C12)/2 16.49
GPa, against 123.99, 93.67, 46.12 and 15.16 GPa at 300 K and 131.49,
97.33, 51.09 and 17.08 GPa at 0 K: its shear constants are 12% (C44) and
9% above those at 300 K, and its C11 5% below that at 0 K. This is a
weakness of the fit near q = 0, and the agreement of its Debye
temperature (225.7 K for `output/Ag_sg225.ncmat`, E^2 law below its
first point) with the calorimetric 226.6 K is in part by chance. Modes
below 6 meV give 27.6% of its msd at 293.15 K: with their energies 5%
lower (about the 4 to 6% of the transverse sound velocities) the msd
would be 3.0% higher. The excess of Cv of 4 to 8% from 10 to 30 K comes
from softer phonons away from the zone centre. The file is 37% low in
Debye temperature: its excess of Cv starts in the elastic limit.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of five EXFOR sets (those shown for NCrystal
  4.4.6), with a comment: below 0.1 eV absorption dominates and Allen
  1954 and Shin 2018 agree within 1 to 2% (Havens 1946 is 4 to 7% low).
  Above 0.1 eV the Ag-109 resonance at 5.19 eV, absent in NCrystal's 1/v
  absorption, raises the data (medians of data/file: Shin 2018 1.05,
  1.12, 1.21, 1.42 at 0.1-0.3, 0.3-0.6, 0.6-1, 1-2 eV, Kim 2004 1.03,
  1.13, 1.15, 1.32).
- Cp and S of Furukawa et al. 1968 (5 to 298.15K, an evaluation, shown as
  calculated), with gamma, and the Cp of Martin 1966 (3 to 30 K, as
  compiled by Smith and Fickett 1995).
- B of Butt et al. 1988 at 293K.

The comments describe `output/Ag_sg225.ncmat` as the data file (as
`docs/process.md` asks for a proposed VDOS). The comparison with the
phonons of Drexel 1972 is in the README only (`results/plots/dispersion.svg`).

Missing: measured msd at other temperatures, inelastic neutron spectra,
and a tabulated dispersion at low temperature.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too soft (above). The Born-von Karman model of
  Kamitakahara and Brockhouse 1969, fitted to the measured dispersion, is
  much closer to the calorimetry but gives an msd 10% below the measured
  one. It is proposed (`output/Ag_sg225.ncmat`), the decision is in
  `open.json`. The header of `results/Ag_sg225.ncmat` states the
  softness of the curve of NCrystal 4.4.6 with numbers.
- The Ag-109 resonance (5.19 eV) is not modelled by NCrystal (as for Lu,
  see STATUS.md).
