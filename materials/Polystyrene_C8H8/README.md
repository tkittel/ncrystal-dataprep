# Polystyrene_C8H8

A quick fix (see `docs/process.md`): the density, and the header.

## Summary

Changes of `results/Polystyrene_C8H8.ncmat` against Polystyrene_C8H8.ncmat
of NCrystal 4.4.6:

- **Density** 1.05 g/cm3 instead of 1.0 g/cm3: the middle of the 1.04 to
  1.065 g/cm3 reported for solid atactic polystyrene (Gaur and Wunderlich
  1982, p. 314), and within 0.6% of the RPI plates of Fritz et al. 2023
  (1.0460 and 1.0435 g/cm3). All macroscopic cross sections +5.0%. Cross
  sections per atom unchanged (no Bragg edges, amorphous).
- **Header** rewritten in the usual style: title with formula and state
  ("Polystyrene (PS)." before), the glass transition, the source of the
  density, the note on foams (its parenthesis was not closed), what the H
  VDOS is and that C has a Debye temperature of 400K with its
  consequences, the comparison with the measured cross sections, and full
  references (Romanelli et al. was cited as "G. Romanelli, et. al."
  without volume or article number).
- Data lines: unchanged (same numbers, reformatted by `NCMATComposer`,
  e.g. fraction 8/16 written as 1/2 and debye_temp 400.0 as 400).

## Review of the existing file

The file was made by `ncrystal_hfg2ncmat --spec=5xCHaro+1xCHali+1xCH2
--formula=C8H8 --density=1.0`, which is right for the styrene unit
-CH2-CH(C6H5)- (triage: NCrystal 4.4.6 reproduces its data to 5e-7). The
header says that the density varies and is much lower for foams, so the
file is meant for the solid. But 1.0 g/cm3 matches no solid polystyrene:

| Source | Density [g/cm3] |
| --- | --- |
| Gaur and Wunderlich 1982, p. 314: atactic, values reported | 1.04 to 1.065 |
| same, amorphous isotactic / crystalline isotactic (298K) | 1.054 / 1.127 |
| same, Table 1: atactic samples of heat capacity studies | 1.04, 1.047, 1.051 |
| Fritz et al. 2023 (EXFOR 14813006 to 14813009), RPI plates | 1.0460, 1.0435 |
| NCrystal 4.4.6 | 1.0 |
| proposed | 1.05 |

1.05 g/cm3 is the middle of the reported range, and its ends are 1.0%
below and 1.4% above it. 1.045 g/cm3 (the RPI plates) would do as well.
Choice in `open.json`.

## Sources

- U. Gaur and B. Wunderlich, J. Phys. Chem. Ref. Data 11 (1982) 313,
  https://doi.org/10.1063/1.555663: densities (p. 314 and Table 1), glass
  transition 373K for high molecular weight (Eq. 1), recommended Cp of
  amorphous polystyrene (Table 3, pp. 322 and 323: the 61 rows of the
  glass, 0 to 373.0K, per C8H8 unit, transcribed into `scripts/fetch.py`
  and checked twice against the page image). Checks: the increments of the
  enthalpy column agree with the integral of Cp within 0.7% from 0.3K up
  (0.8% over 5 to 15K, where the rows are too far apart to integrate them
  one by one), and the second differences of Cp are smooth to the rounding
  of the last digit, except between 220 and 230K, where the table changes
  from their eq. 4 to eq. 5 (p. 321). The rows of the liquid
  (373 to 600K) are not transcribed.
- D. Fritz et al., Ann. Nucl. Energy 183 (2023) 109651,
  https://doi.org/10.1016/j.anucene.2022.109651: transmissions of
  polystyrene plates at 293K, two thicknesses (0.01770 and 0.01084 CH units
  per barn) and two moderators, 0.4 meV to 19 eV, in EXFOR 14813006 to
  14813009 (with the sample densities and the composition CH1.04 in the
  sample texts).
- G. P. A. Nobre et al., ENDF/B-VIII.1 (Nucl. Data Sheets, 2025,
  arXiv:2511.03564), section on polystyrene, and C. W. Chapman et al.,
  ORNL/TM-2023/3116 (https://doi.org/10.2172/2217715): the ORNL
  evaluation of H and C in polystyrene. Phonons from CASTEP (PBE) on the
  isotactic crystal structure of Natta et al. (96 atoms), with the weights
  of the peaks of the spectra fitted to VISION spectra of two samples and
  to these RPI total cross sections. The texts call the agreement with the
  RPI data excellent (paper) or very good, with a small deviation from 2 to
  10 meV (report), but give it only in figures. Its cross sections are not
  compared here: that needs the ENDF file processed by NJOY, not done.
- G. Romanelli et al., J. Phys.: Condens. Matter 33 (2021) 285901,
  https://doi.org/10.1088/1361-648X/abfc13: the functional group VDOS of
  `ncrystal_hfg2ncmat`.

Not used: Lasinger and Rauch 1967 (EXFOR 20028002 to 20028004), cross
sections averaged over broad spectra (reactor, Be and Bi filtered) at
nominal energies, unit not stated: not trustworthy as points.

## Dynamics

Kept as they are (quick fix). The H VDOS is the sum of the functional
groups of the styrene unit, C has a Debye temperature of 400K. Harmonic
Cv of the file per C8H8 unit: 106.9, 180.6 and 215.4 J/(K mol) at 100,
200 and 298.15K, 2.26, 2.15 and 1.70 times the measured Cp (1.7 to 2.4
from 100 to 298K, highest at 130K, and 1.45 at 373K): almost all of the
excess is from C. Below 50K the file has too little heat capacity: 0.06, 0.11, 0.23 and 0.45 of the measured one at 5,
10, 20 and 30K (1.09 at 50K). So it has too few modes below a few meV
(the torsions of the chains and the motions of the phenyl rings of a
glass), which may be why the RPI cross sections are 4 to 5% above the
file below 2 meV. A Debye temperature of 800K for C changes the total
cross section at 293.15K by -1.66% at 0.1 meV, -0.78% at 1 meV, -0.29% at
5 meV, +0.38% at 25.3 meV and less than 0.05% from 0.1 eV up. The Debye
model of C is shared by the polymer files made with `ncrystal_hfg2ncmat`
(STATUS.md). ENDF/B-VIII.1 has an evaluation of H and C in polystyrene
(ORNL, see Sources), the candidate for a full pass (question in
`open.json`). As it was fitted to the RPI data, these would no longer test
it.

## Validation

The RPI transmissions T give the total cross section per CH unit as
-ln(T)/n, with n of EXFOR (from the mass and area of the plates and the
molar mass of CH). The plates are CH1.04, so n per CH1.04 unit is 0.31%
lower, and the cross section per unit has 4% more H. Measured over the file
with the same composition (per CH1.04 unit, `scripts/produce.py`):

| EXFOR | sample, moderator | 10 meV to 19 eV | 2 to 10 meV | below 2 meV |
| --- | --- | --- | --- | --- |
| 14813006 | thick, ETT | 1.004 | 0.985 | 1.044 |
| 14813007 | thin, ETT | 0.996 | 0.975 | 1.036 |
| 14813008 | thick, cold | 1.005 | 0.994 | 1.054 |
| 14813009 | thin, cold | 0.994 | 0.981 | 1.037 |

![RPI total cross sections](results/plots/xs_rpi.svg)

On the validation page (`results/datalib/`):

- total cross section: the four RPI sets as literature data (-ln(T)/n
  per CH unit, as ncrystal-datalib takes only EXFOR subentries of cross
  sections, not transmissions), shown per atom of CH1.04 (`divide_by`
  2.0337, that is 2.04 times the ratio of the molar masses of CH and
  CH1.04). With them a `[[datafile]]`, `Polystyrene_C8H8_RPI.ncmat`
  (written by `scripts/produce.py` to `output/`): the file with the
  composition of the plates, against which the numbers of the table above
  hold. Per atom it is 1.3% above the file at 1 eV, and the data lie 1 to
  2% above the curve of the file from 10 meV up. That curve also appears
  in the heat capacity plot, where it differs little.
- heat capacity: Table 3 of Gaur and Wunderlich from 2 to 373K.

No measured H msd or tabulated inelastic spectrum of polystyrene was found
(triage).

## Open issues

- Density 1.05 or 1.045 g/cm3 (`open.json`).
- Dynamics: the Debye model of C, the lack of low energy modes and the 4
  to 5% deficit of the file below 2 meV (`open.json`).
- The CH1.04 data file on the validation page: a curve for another
  composition than that of the material.
