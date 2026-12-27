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
  (Straumanis and Aka 1951, 3.56672 Aa at 293.15K), 9011997 (Hom et al.
  1975, 3.566986 Aa at 298.15K) and 2300702 (Houben et al. 2023, 3.566636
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
  Phys. 21 (1953) 876, https://doi.org/10.1063/1.1699050: Cp at 298.16K
  (1.4615 cal/(g-atom K), Table II) and the entropy at 298.16K (0.568(5)
  cal/(g-atom K), abstract and Table III), typed into `scripts/plots.py`
  and checked against the page.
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
| S at 298.16K | 2.323 (-2.3%) | 2.404 (+1.2%) | 2.377(21) J/(K mol) |

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

Cp - Cv of diamond at 298K is about 0.07% of Cp (T V beta^2 K_T, with
alpha about 1.0e-6/K and K_T about 443 GPa), so a harmonic Cv above the
measured Cp is wrong: the Materials Project curve is slightly too soft at
room temperature, the kept curve slightly too stiff. The entropy differences
correspond to mean phonon energies 0.2% too high (kept) and 0.1% too low
(Materials Project): both are close. Spot checks against Table II of
DeSorbo (smoothed): the kept curve is +0.7% at 100K (Cp 0.2469 J/(K mol))
and -1.3% at 200K (2.336 J/(K mol)). DeSorbo gives his data as 5% uncertain
at 70K and 30% at 40K.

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
- heat capacity and entropy: DeSorbo 1953 at 298.16K.
- the Materials Project VDOS as an extra data file, with its reason.
- the VDOS (no measured spectrum in numbers).

![EXFOR](results/plots/xs_exfor.svg)

Missing: the heat capacity of DeSorbo from 25 to 300K (Table I or II of the
paper, to be transcribed), thermal total cross sections of bulk diamond
(none in EXFOR), and measured displacements at other temperatures.
`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- The tables of DeSorbo 1953 (Table I, measured Cp from 20 to 300K, or
  Table II, smoothed, 25 to 300K) are wanted for the heat capacity plot.
