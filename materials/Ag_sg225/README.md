# Ag_sg225

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Ag_sg225.ncmat of NCrystal 4.4.6 (`matutils.with_header`).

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

Not changed: the VDOS curve, which is too soft by 7 to 8% in energy (see
Dynamics). Re-evaluating it is outside a quick fix (see Open issues).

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
  factor fitted to a phonon DOS from measured dispersion (Table 1).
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
  those of Ag come from). In `input/dutton1972_table5.csv`.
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
| phonon energies from entropy | +0.0% | +0.1% | +0.7% | +2.0% | +4.5% | +7.2% | +7.6% | +6.8% |

A harmonic Cv above the measured Cp is wrong, and it is so up to 150K.
The entropy implies energies 7 to 8% higher from 100 to 298K.

msd at 293K: file 0.01089 Aa^2, Butt et al. 0.0100(3) Aa^2 (file 9%
above, 3.5 standard deviations), Sears and Shelley 0.00926 Aa^2:

![msd](results/plots/msd.svg)

Effect of the softness (`effect` in `scripts/plots.py`), with the
energies of the curve scaled to the entropy at:

| entropy at | 50K | 100K | 200K | 298.15K |
| --- | --- | --- | --- | --- |
| energy scale | 1.046 | 1.075 | 1.079 | 1.070 |
| msd at 293.15K [Aa^2] | 0.00997 | 0.00945 | 0.00937 | 0.00953 |
| Bragg at 0.5 / 0.8 / 1 / 2 Aa, 293.15K | +9.4 / +7.5 / +5.6 / +1.8% | +15.6 / +12.1 / +8.9 / +2.8% | +16.6 / +12.9 / +9.5 / +2.9% | +14.6 / +11.4 / +8.4 / +2.6% |

Total cross sections change by at most 0.03% (absorption dominates). The
scaled curve at 50K matches the measured msd (0.0100 Aa^2), those at 100
to 298K are 5 to 6% below it: a single scale does not fit both the low
temperature heat capacity and the room temperature msd, so a new curve
(e.g. from the measured dispersion of Kamitakahara and Brockhouse 1969)
needs a full pass.

### Force constants fitted to the measured dispersion

The models of Drexel 1972 (Table 2), of Table 5 of Dutton et al. 1972
and of Kamitakahara and Brockhouse 1969 are computed with
`ncdataprep.bvk` (64^3 mesh), the last also as the data file
`output/Ag_sg225_bvk_kamitakahara1969.ncmat` (192^3 mesh, not adopted).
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
| Debye temperature at 0 K [K] | 145.9 | 204.6 | 198.4 | 138.2 | 252.2 | 225.6 | 225.0 |
| msd at 293.15 K [Aa^2] | 0.01089 | 0.01072 | 0.01103 | 0.01303 | 0.00817 | 0.00894 | 0.00897 |

The model of Kamitakahara and Brockhouse is a fit to their own 68
phonons at 296 K, while the paper of Dutton et al. does not say where
its constants of Ag come from. The two agree within 0.7% in Cv from 10
to 298 K, 0.4% in entropy and 0.3% in msd, so the documented one is the
candidate in `output/`. With 3YZ = +0.005 instead of -0.005 the rms is
the same and Cv is unchanged from 20 K, but it rises below 10 K (+5.1%
at 5 K, Debye temperature 222.6 K against 225.0 K and the measured 226.6
K): the negative sign, as read, agrees better.

The models of Drexel, with the constants rounded to 0.1 N/m as printed,
are poor at low energies: with 1 to 3 shells the transverse branches are
too soft near q = 0 (the third shell model is nearly unstable), with 4
shells too stiff. The models of Dutton et al. and of Kamitakahara and
Brockhouse fit the phonons best, and are far closer to the calorimetry
than the file: their entropy agrees within 0 to 2.6% from 100 to 298 K,
but their harmonic Cv is 4 to 8% above the measured Cp from 10 to 30 K,
as expected of phonons measured at room temperature (softer than at low
temperature). Their msd at 293 K is 10 to 11% below Butt et al. (about 4
standard deviations), and 3% below the model of Sears and Shelley. No candidate agrees with all measurements, so none is
proposed: the question is in `open.json`.

![Dispersion](results/plots/dispersion.svg)

### Low temperatures and the elastic limit

The Cp of Martin 1966 (Smith and Fickett, Table 7) agrees with the
evaluation of Furukawa et al. within 0.8% from 5 to 30 K. Less gamma T,
Cv/(Cp-gamma T)-1:

| T [K] | 3 | 5 | 10 | 15 | 20 | 25 | 30 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| file | +54% | +30% | +31% | +34% | +31% | +27% | +22% |
| Dutton et al., Table 5 | +1.5% | +2.0% | +4.4% | +7.5% | +7.2% | +6.5% | +5.6% |
| Kamitakahara and Brockhouse | +2.0% | +2.6% | +4.3% | +7.4% | +7.6% | +7.1% | +6.4% |
| the same, 3YZ = +0.005 | +5.8% | +6.2% | +6.7% | +8.6% | +8.1% | +7.4% | +6.5% |

Debye temperatures at 0 K: calorimetric 226.6 K (Martin), 227.0 K from
the elastic constants at 0 K (215.2 K at 300 K, sound velocities averaged
over 20000 directions, density of the file's cell), file 145.9 K, model
of Table 5 225.6 K (225.9 K from its slopes at q = 0.005), model of
Kamitakahara and Brockhouse 225.0 K (225.7 K from its slopes). Sound
velocities along [001], transverse and longitudinal, in m/s:

| | T [001] | L [001] | T1 [110] | L [110] | T [111] | L [111] |
| --- | --- | --- | --- | --- | --- | --- |
| elastic constants, 0 K | 2206 | 3539 | 1275 | 3970 | 1645 | 4104 |
| elastic constants, 300 K | 2096 | 3436 | 1202 | 3841 | 1558 | 3967 |
| Dutton et al., Table 5 | 2224 | 3352 | 1258 | 3821 | 1645 | 3965 |
| Kamitakahara and Brockhouse | 2218 | 3447 | 1253 | 3903 | 1639 | 4044 |

So the models have the transverse sound waves of silver at low
temperature, 4 to 6% above those at 300 K, and their excess of 4 to 8%
from 10 to 30 K comes from softer phonons away from the zone centre. The file is 36% low in Debye temperature: its excess of Cv
starts in the elastic limit.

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

Missing: measured msd at other temperatures, inelastic neutron spectra,
and a tabulated dispersion at low temperature.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too soft (above). The Born-von Karman model of
  Kamitakahara and Brockhouse 1969, fitted to the measured dispersion, is
  much closer to the calorimetry but gives an msd 10% below the measured
  one (`open.json`). Until a decision the header says so with numbers.
- The Ag-109 resonance (5.19 eV) is not modelled by NCrystal (as for Lu,
  see STATUS.md).
