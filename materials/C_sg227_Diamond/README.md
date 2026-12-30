# C_sg227_Diamond

A header update with the Materials Project reference (see "Quick fixes" in
`docs/process.md`): the data lines of NCrystal 4.4.6 are kept as they are
(`matutils.with_header`).

## Summary

Changes of `results/C_sg227_Diamond.ncmat` against C_sg227_Diamond.ncmat
of NCrystal 4.4.6:

- **Header** rewritten in the usual style: title with formula and space
  group (was "Diamond."), a note that diamond is metastable, the Wyckoff
  reference with its COD address (COD 9008564 is the copy of AMCSD 0011242,
  so it is the source, not an additional reference), the precision cells it
  agrees with, mp-66 as compatible, the full author list of the VDOS paper
  (was "Jianjun Xie, et. al."), and the VDOS against the measured
  displacement, heat capacity and entropy, and against the Materials
  Project phonons. Lines of at most 80 characters.
- **Data lines unchanged**: cell a=3.56679 Aa, density 3.5163 g/cm3, VDOS.
  No cross section or Bragg edge changes. Hence no `nctest_reason`.

## Review of the existing file

The triage of 2026-12-17 found no physics problem and only header gaps. Its
claims were checked:

- Cell: 3.56679 Aa agrees with the precision cells of COD 9012290
  (M. E. Straumanis and E. Z. Aka, J. Am. Chem. Soc. 73 (1951) 5643,
  https://doi.org/10.1021/ja01156a043, 3.56672 Aa at 293.15K), 9011997
  (T. Hom, W. Kiszenik and B. Post, J. Appl. Cryst. 8 (1975) 457,
  https://doi.org/10.1107/S0021889875010965, 3.566986 Aa at 298.15K) and
  2300702 (Houben et al. 2023, 3.566636
  Aa at 293K) within 0.01%. mp-66 (DFT) has a=3.5607 Aa (-0.17%). Bragg
  cross sections differ by 0.00 to 0.01% (COD) and 0.79% (mp-66) on average
  (`results/plots/structures.svg`).
- Density 3.5163 g/cm3, one site (8a, -43m): isotropic by symmetry, no uij.
- VDOS (digitised by T. Kittelmann from Fig. 9 of Xie et al. 1999, 0 GPa):
  40.5 to 168.3 meV, mean energy 123.2 meV, msd 0.001807 Aa^2 at 293.15K.
  All confirmed (see Dynamics).
- Author list of the VDOS paper checked on Crossref: J. Xie, S. P. Chen,
  J. S. Tse, S. de Gironcoli and S. Baroni.
- Phase: diamond is metastable at ambient conditions (graphite is the
  stable form of carbon), so the header gives no phase range, only that it
  persists from 0K to far above room temperature.

## Sources

- COD 9008564 (Wyckoff 1963, used), 9012290, 9011997, 2300702 (CC0), mp-66
  structure and phonon DOS (pheasy, CC BY 4.0, Materials Project).
- W. DeSorbo, "Specific heat of diamond at low temperatures", J. Chem.
  Phys. 21 (1953) 876, https://doi.org/10.1063/1.1699050: Table II
  (smoothed Cp from 40 to 300K, S from 50 to 300K, cal/(g-atom K)),
  transcribed and checked against the page, typed into `scripts/plots.py`
  and converted with 1 cal = 4.184 J. The rows at 25 and 30K are left
  out: the paper calls its data below about 30K of heuristic value only
  (p. 876) and prints them in parentheses. It states an inaccuracy of
  perhaps 5% at 70K and about 30% at 40K, and the entropy at 298.16K as
  0.568(5) cal/(g-atom K) (abstract).
- A. Houben, Y. Meinerzhagen, N. Nachtigall, P. Jacobs and R. Dronskowski,
  "POWTEX visits POWGEN", J. Appl. Cryst. 56 (2023) 633,
  https://doi.org/10.1107/S1600576723002819: Uiso 0.001710(4) Aa^2 of
  diamond powder at 293K (neutron time of flight, Rietveld), from COD
  2300702. COD 2300703 (other data of the same sample) has Uiso 0.00050(3)
  Aa^2 and a=3.571622 Aa, 0.14% above all other measurements: left out.
- EXFOR (`ncdataprep exfor`, EXFOR of 2026-09-08): `'DIAMOND' --process ''
  --emax 0` (10 subentries: the diamond dust of Rayburn and Wollan 1965 at
  1.44 eV, a fast neutron polarisation measurement, the nanodiamond powder
  of Teshigawara et al. 2019, and Ge entries matching the text) and
  `'6-C-0\(' --emax 20` (38 subentries of carbon). Bulk diamond has no
  thermal total cross sections in EXFOR. The nanodiamond powder (5.1 nm,
  23532002 and 23532003) is dominated by small angle scattering and
  hydrogen below 1 eV: not usable for bulk diamond.

## Structure

Unchanged: Wyckoff (1963), a=3.56679 Aa, C at (0,0,0) (origin choice 1).

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curve is kept. Against the Materials Project phonons (mp-66,
pheasy, at a=3.5551 Aa) and the measurements:

![VDOS](results/plots/vdos.svg)

| | NCrystal 4.4.6 (Xie et al. 1999) | Materials Project mp-66 | measured |
| --- | --- | --- | --- |
| mean energy | 123.2 meV | 120.9 meV | |
| msd at 293.15K | 0.001807 Aa^2 | 0.001812 Aa^2 | 0.001710(4) Aa^2 (Houben et al. 2023) |
| msd at 20K | 0.001596 Aa^2 | 0.001618 Aa^2 | |
| Cv/Cp - 1 at 298.16K | -1.95% | +1.59% | Cp 6.1149 J/(K mol) (DeSorbo 1953) |
| S at 298.16K | 2.323 (-2.3%) | 2.404 (+1.1%) | 2.378 J/(K mol) (Table II) |

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

Cp - Cv of diamond at 298K is about 0.07% of Cp (T V beta^2 K_T, with
alpha about 1.0e-6/K and K_T about 443 GPa), so a harmonic Cv above the
measured Cp is wrong: the Materials Project curve is slightly too soft at
room temperature, the kept curve slightly too stiff. The entropy differences
correspond to mean phonon energies 0.2% too high (kept) and 0.1% too low
(Materials Project): both are close.

Against all of Table II of DeSorbo (smoothed, from 40K), Cv/Cp - 1:

| T [K] | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 150 | 200 | 250 | 298.16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kept (Xie et al. 1999) | -0.069 | +0.151 | +0.225 | +0.156 | +0.055 | -0.013 | +0.008 | -0.020 | -0.013 | -0.015 | -0.019 |
| Materials Project mp-66 | -0.252 | -0.019 | +0.096 | +0.076 | +0.013 | -0.029 | +0.008 | +0.016 | +0.028 | +0.025 | +0.016 |

From 140 to 300K the kept curve is 1.2 to 2.4% below the measured Cp and
the Materials Project 1.4 to 2.8% above (from 110K), as at 298K. At 50 to
70K the kept curve is 15 to 23% above, more than the stated inaccuracy (5%
at 70K): Cv there comes from the modes below about 40 meV, where NCrystal
extends the curve as E^2 (1.1% of the modes, against 0.92% for a Debye
model with the Debye temperature of 2242K that DeSorbo gives at 60K). The
Materials Project curve, 8 to 10% above at 60 and 70K, does better there.
The 40K row (30% inaccuracy) decides nothing. This low energy part carries
little of the msd (within 1.4% of the Materials Project at all
temperatures), so cross sections hardly depend on it.

The curve starts at 40.5 meV, below which NCrystal uses E^2. This part
(1.1% of the modes, 1.07% for the Materials Project) is softer than the
Materials Project phonons: Cv is 46%, 34% and 17% above theirs at 20, 30 and
50K, equal at 100K and 4% below at 200K. The msd differs by at most 1.4% at
any temperature, so neutron cross sections hardly change.

The measured Uiso of Houben et al. is from an instrument test (a second
refinement of the same sample differs by a factor of 3.4), so it is weak
evidence. No other measured displacement of diamond was found among the
sources held.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of carbon above 1 eV, where phonons no longer
  matter: the diamond dust of Rayburn and Wollan 1965 (EXFOR 11026005,
  1.0036 of the file at 1.44 eV), Havens 1952 (11361002, +0.2% on average
  from 1 to 9 eV, scatter 0.6%) and Simpson et al. 1964 (11020003, -0.6%
  from 5 to 100 eV, scatter 0.5%). Egelstaff 1952 (21144002) is 3.4% below
  with a scatter of 4%: in the README plot only. Neutron-electron
  scattering, which NCrystal leaves out, adds about 0.2% at these energies
  (2 Z |b_ne| / b, `docs/sources.md`).
- msd: Houben et al. 2023 at 293K.
- heat capacity and entropy: DeSorbo 1953, Table II (Cp from 40 to 300K,
  S from 50 to 300K).
- the Materials Project VDOS as an extra data file, with its reason.
- the VDOS (no measured spectrum in numbers).

![EXFOR](results/plots/xs_exfor.svg)

Missing: heat capacities below 40K (those of DeSorbo are of heuristic
value only there), thermal total cross sections of bulk diamond (none in
EXFOR), and measured displacements at other temperatures.
`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- The heat capacity at 50 to 70K (15 to 23% above DeSorbo 1953) points to
  too many modes in the E^2 extension below 40.5 meV. Not changed in a
  header-only pass: the effect on cross sections is small.
