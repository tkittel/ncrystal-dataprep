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
  VDOS is and that C is a 400K Debye solid with its consequences, the
  comparison with the measured cross sections, and full references
  (Romanelli et al. was cited as "G. Romanelli, et. al." without volume
  or article number).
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
  amorphous polystyrene (Table 3: 47.37, 83.97 and 126.5 J/(K mol) per
  C8H8 unit at 100, 200 and 298.15K, typed into `scripts/produce.py` and
  checked against the page).
- D. Fritz et al., Ann. Nucl. Energy 183 (2023) 109651,
  https://doi.org/10.1016/j.anucene.2022.109651: transmissions of
  polystyrene plates at 293K, two thicknesses (0.01770 and 0.01084 CH units
  per barn) and two moderators, 0.4 meV to 19 eV, in EXFOR 14813006 to
  14813009 (with the sample densities and the composition CH1.04 in the
  sample texts).
- G. Romanelli et al., J. Phys.: Condens. Matter 33 (2021) 285901,
  https://doi.org/10.1088/1361-648X/abfc13: the functional group VDOS of
  `ncrystal_hfg2ncmat`.

Not used: Lasinger and Rauch 1967 (EXFOR 20028002 to 20028004), cross
sections averaged over broad spectra (reactor, Be and Bi filtered) at
nominal energies, unit not stated: not trustworthy as points.

## Dynamics

Kept as they are (quick fix). The H VDOS is the sum of the functional
groups of the styrene unit, C a Debye solid at 400K. Harmonic Cv of the
file per C8H8 unit: 106.9, 180.6 and 215.4 J/(K mol) at 100, 200 and
298.15K, 2.26, 2.15 and 1.70 times the measured Cp: almost all of the
excess is from C. A Debye temperature of 800K for C changes the total
cross section at 293.15K by -1.66% at 0.1 meV, -0.78% at 1 meV, -0.29% at
5 meV, +0.38% at 25.3 meV and less than 0.05% from 0.1 eV up. The Debye
model of C is shared by the polymer files made with `ncrystal_hfg2ncmat`
(STATUS.md). ENDF/B-VIII.1 has an evaluation of H and C in polystyrene
(ORNL), the candidate for a full pass (question in `open.json`).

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

On the validation page (`results/datalib/`): a total cross section plot
with the four RPI sets as literature data (-ln(T)/n per CH unit, shown per
atom), as ncrystal-datalib takes only EXFOR subentries of cross sections,
not transmissions. Its comment gives the composition effect: per CH unit,
CH1.04 is 3.4% above pure polystyrene at 25 meV and 3.0% at 1 eV.

Missing: the heat capacity of Gaur and Wunderlich (Table 3, 0.1 to 600K),
which shows the problem of the Debye model of C. It needs the table
transcribed (not done in this quick fix). No measured H msd or tabulated
inelastic spectrum of polystyrene was found (triage).

## Open issues

- Density 1.05 or 1.045 g/cm3 (`open.json`).
- Dynamics: the Debye model of C and the 4 to 5% deficit of the file below
  2 meV (`open.json`).
