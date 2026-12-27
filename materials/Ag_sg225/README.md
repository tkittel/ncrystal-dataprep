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
  g/cm3. mp-124 (PBE) has a=4.1044 Aa (+0.45%), same pattern (Bragg cross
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
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: recommended
  B=0.79(2) Aa^2 at 293K (Table 1).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model of the Debye-Waller
  factor fitted to a phonon DOS from measured dispersion (Table 1).
- EXFOR 11762003 (Allen 1954), 11139004 (Havens 1946), 31550002 (Kim
  2004), 11947002 (Wood 1956), 30852002 (Shin 2018): total cross sections,
  as on the validation page of NCrystal 4.4.6 (EXFOR search of the triage).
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
| Bragg at 0.5 / 0.8 / 1 / 2 Aa, 293.15K | +9.4 / +7.5 / +5.6 / +1.7% | +15.6 / +12.1 / +8.9 / +2.8% | +16.6 / +12.9 / +9.4 / +2.9% | +14.6 / +11.4 / +8.4 / +2.6% |

Total cross sections change by at most 0.03% (absorption dominates). The
scaled curve at 50K matches the measured msd (0.0100 Aa^2), those at 100
to 298K are 5 to 6% below it: a single scale does not fit both the low
temperature heat capacity and the room temperature msd, so a new curve
(e.g. from the measured dispersion of Kamitakahara and Brockhouse 1969)
needs a full pass.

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
  calculated), with gamma.
- B of Butt et al. 1988 at 293K.

Missing: measured msd at other temperatures, inelastic neutron spectra,
and the measured dispersion (Kamitakahara and Brockhouse 1969, Drexel
1972, not held).

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too soft (above). A full pass would replace it, e.g. by
  the phonons of force constants fitted to the measured dispersion, or
  a calculation judged against the heat capacity and the msd. Until then
  the header says so with numbers.
- The Ag-109 resonance (5.19 eV) is not modelled by NCrystal (as for Lu,
  see STATUS.md).
