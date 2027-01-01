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
  Project phonons, with its known problem below 60K (heat capacity 10 to
  15% above the measured one, from the E^2 extension below 40.5 meV).
  Lines of at most 80 characters.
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

- R. J. Corruccini and J. J. Gniewek, "Specific heats and enthalpies of
  technical solids at low temperatures", NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21: Table 4 (printed p. 16), smoothed
  Cp of diamond from 10 to 300K from Burk and Friedberg 1958, Desnoyers and
  Morrison 1958 and DeSorbo 1953 (`input/corruccini1960_diamond.csv`,
  written by `scripts/fetch.py`, values checked against the page), and
  Table 3 (p. 6), the Debye temperature at 0K, 2200K (T^3 law up to 50K).
  Stated accuracy at best about 1% up to 20K and 0.2% above 40K. Only Cp is
  used: the printed H-H0 column (labelled J/g) is 2.87 times the integral
  of the printed Cp at every row from 40K (12.011/4.184: values in cal/mol),
  an error of the publication. The row at 10K is 18% above the T^3 law of
  Table 3, which the rows from 15 to 40K follow within 3%: it is left out
  of the validation page. The entropy is integrated from Cp (log-log
  interpolation, T^3 below 10K): 2.358 J/(K mol) at 298.16K, 0.8% below
  that of DeSorbo.
- R. J. Corruccini and J. J. Gniewek, "Thermal expansion of technical
  solids at low temperatures", NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29: Table 2.1 (p. 4), linear expansion
  coefficient of diamond from 100 to 300K (data of Thewlis and Davey
  1956, values below 120K Grueneisen estimates), for Cp - Cv.
- K. Tanigaki, H. Ogi, H. Sumiya et al., "Observation of higher stiffness
  in nanopolycrystal diamond than monocrystal diamond", Nat. Commun. 4
  (2013) 2343, https://doi.org/10.1038/ncomms3343 (open access): p. 3
  quotes the elastic constants of monocrystal diamond at room temperature
  of Migliori et al. 2008, C11=1078.6 and C12=126.6 GPa, bulk modulus
  (C11+2C12)/3=443.9 GPa, for Cp - Cv.
- COD 9008564 (Wyckoff 1963, used), 9012290, 9011997, 2300702 (CC0), mp-66
  structure and phonon DOS (pheasy, CC BY 4.0, Materials Project).
- W. DeSorbo, "Specific heat of diamond at low temperatures", J. Chem.
  Phys. 21 (1953) 876, https://doi.org/10.1063/1.1699050 (one of the
  sources of NBS Monograph 21): Table II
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
- J. L. Warren, J. L. Yarnell, G. Dolling and R. A. Cowley, "Lattice
  dynamics of diamond", Phys. Rev. 158 (1967) 805,
  https://doi.org/10.1103/PhysRev.158.805: phonon frequencies of a type I
  single crystal (the Oppenheimer diamond) at 296 K by inelastic neutron
  scattering, along Sigma (Table I, p. 807) and Z (Table II), in 1e14
  rad/s with errors (`input/warren1967_table1.csv` and `..._table2.csv`,
  written by `scripts/fetch.py`, rows checked against the page). At the
  zone boundary point X: 1.52(6), 2.02(5) and 2.23(4) (100.0, 133.0 and
  146.8 meV). In Table I the value 2.23 at X is printed between the
  Sigma3(O) and Sigma2 columns. The Delta and Lambda data and the sound
  velocities are not in this paper.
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
| Debye temperature at 0K | 2110K | 2429K | 2200K (NBS Monograph 21, Table 3) |
| Cv/Cp - 1 at 300K | -2.4% | +1.1% | Cp 6.222 J/(K mol) (NBS Monograph 21) |
| S at 300K | -1.5% | +1.9% | 2.396 J/(K mol) (from Cp of NBS Monograph 21) |
| S at 300K | -2.3% | +1.1% | 2.416 J/(K mol) (DeSorbo 1953, Table II) |

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

Cp - Cv = T V beta^2 K_T of diamond (expansion of NBS Monograph 29, bulk
modulus 443.9 GPa from the elastic constants of Migliori et al. 2008) is
0.02% of Cp at 200K and 0.08% at 300K, so a harmonic Cv above the
measured Cp is wrong. Cv/Cp - 1 against all of Table 4 of NBS Monograph
21, by temperature range:

| T [K] | 10 | 15 to 40 | 50 to 60 | 70 | 80 to 100 | 120 to 140 | 160 to 300 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| kept (Xie et al. 1999) | -4.3% | +9.7 to +15.1% | +11.1 to +11.4% | +4.7% | +1.5 to +3.1% | -0.7 to -0.1% | -2.4 to -1.6% |
| Materials Project mp-66 | -37.2% | -27.1 to -9.5% | -5.4 to -0.4% | -2.5% | -1.0 to +1.6% | +2.1 to +2.6% | +1.1 to +2.5% |

The 10K row is doubtful (see Sources).

Neither curve agrees everywhere. From 160 to 300K the kept curve is 1.6
to 2.4% below the measured Cp (slightly too stiff) and the Materials
Project 1.1 to 2.6% above from 120K (too soft, which a harmonic Cv can not
be). The entropy at 300K points the same way, but only by 0.4 to 0.9% in
phonon energy: 0.59% too high (kept) and 0.74% too low (Materials
Project) against NBS Monograph 21, 0.92% too high and 0.42% too low
against DeSorbo. Below 100K the entropy of DeSorbo contradicts the heat
capacity: at 50K it implies energies 13.5% below those of the kept curve
(too stiff), while the Cv of the curve is 15.1% above his Cp there (too
soft).

Below 70K the kept curve is 10 to 15% above the measured Cp at 15 to 60K,
which a harmonic Cv can not be. Cv there comes from the modes below about
40 meV, where NCrystal extends the curve as E^2 (1.1% of the modes): its
Debye temperature at 0K is 2110K against 2200K measured, and
(2200/2110)^3 = 1.13 is the excess seen. The Materials Project curve is 10
to 27% below at 15 to 40K (Debye temperature at 0K 2429K, so too stiff
there), but within 2.5% from 60 to 100K. The low energy part carries little
of the msd (within 1.4% of the Materials Project at all temperatures), so
cross sections hardly depend on it. The header states the problem.

Against the smoothed values of DeSorbo 1953 alone, the kept curve is 15
to 23% above at 50 to 70K and the Materials Project 8 to 10% above at 60
and 70K. NBS Monograph 21 adds the later measurements of Burk and
Friedberg 1958 and Desnoyers and Morrison 1958: it is 17% below DeSorbo at
40K and 10% above at 60 and 70K (beyond the 5% inaccuracy DeSorbo states
at 70K), and within 0.7% from 100 to 300K. Against it the excess of the
kept curve at 50 to 70K is 5 to 11%, and the Materials Project is within
2.5% from 60 to 100K. DeSorbo stays on the validation page on request.

The curve starts at 40.5 meV (the Materials Project file at 10 meV), below
which NCrystal uses E^2. Cv of the kept curve is 46%, 34% and 17% above
that of the Materials Project at 20, 30 and 50K, equal at 100K and 4%
below at 200K.

**Measured dispersion.** Neither curve comes with force constants (the
VDOS of Xie et al. is digitised from a figure, and only the DOS of mp-66
is held: its force constants need a Materials Project API key, and
phonondb has no mp-66), so the branches of Warren et al. 1967 can not be
compared one by one. What a VDOS does show is the critical points, where
branches are flat: the peaks nearest to the three measured energies at X,
and the upper end of the curve against the highest measured energy
(optic branches at q/qmax = 0.2 along Sigma, below the top at Gamma).
From `scripts/plots.py`:

| | measured (296 K) | Xie et al. 1999 (kept) | Materials Project mp-66 |
| --- | --- | --- | --- |
| at X, Table I column Sigma4 | 100.0(3.9) meV | 96.7 (-3.3%) | 96.0 (-4.0%) |
| at X, column Sigma1(A) | 133.0(3.3) meV | 127.8 or 138.2 (-3.9% or +3.9%) | 135.5 (+1.9%) |
| at X, column Sigma3(O) | 146.8(2.6) meV | 147.6 (+0.5%) | 144.5 (-1.6%) |
| highest measured, upper end | 161.9(5.3) meV | 168.3 | 165.0 |

Both curves match the energies at X within 1.6 times the errors (2 to 4%),
and both end above the highest measured energy. The measured dispersion
thus confirms both, and does not tell them apart. This test is weak: it
rests on peak positions, not on whole branches.

![Measured energies at X](results/plots/dispersion.svg)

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
- heat capacity: NBS Monograph 21, Table 4 (Cp from 15 to 300K, the 10K
  row left out), and DeSorbo 1953, Table II (Cp from 40 to 300K) on
  request.
- entropy: DeSorbo 1953, Table II (50 to 300K), and that integrated from
  the Cp of NBS Monograph 21 (50 to 300K, shown as calculated).
- the Materials Project VDOS as an extra data file, with its reason.
- the VDOS (no measured spectrum in numbers).

![EXFOR](results/plots/xs_exfor.svg)

Missing: heat capacities below 15K (the 10K row of NBS Monograph 21 is
doubtful), thermal total cross sections of bulk diamond (none in EXFOR),
and measured displacements at other temperatures. The measured dispersion
of Warren et al. 1967 is not on the page: a dispersion plot needs
candidates with force constants, which neither curve has (README plot
only).

## Open issues

- The heat capacity at 15 to 60K (10 to 15% above NBS Monograph 21) shows
  too many modes in the E^2 extension below 40.5 meV (Debye temperature at
  0K 2110K against 2200K). Stated in the header, not changed in a
  header-only pass: the effect on cross sections is small, and the only
  other candidate (Materials Project mp-66) is 10 to 27% below at 15 to
  40K and 1.1 to 2.6% above from 120 to 300K. Question in `open.json`.
- The measured dispersion (Warren et al. 1967) tests only the critical
  points of the curves (energies at X within 4% for both). A branch by
  branch test would need the force constants of mp-66 (Materials Project
  API key).
- Upstream: the H-H0 column of diamond in Table 4 of NBS Monograph 21 is
  in cal/mol, not J/g as printed (2.87 times the integral of Cp).
